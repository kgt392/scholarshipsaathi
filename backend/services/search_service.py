"""Semantic search: query embedding -> cosine similarity -> filters -> group by scholarship.

No reranker, no LLM, no translation. The only model call is the query embedding made through
the configured EmbeddingProvider (Param 2 in competition mode).
"""
from __future__ import annotations

import json
import logging
import threading
from dataclasses import dataclass

from collections import OrderedDict

import numpy as np
from sqlalchemy.orm import Session

from backend.config import settings
from backend.repositories.scholarship_repository import ScholarshipRepository, matches_filters
from backend.schemas import MatchedPassage, SearchRequest, SearchResponse, SearchResult, SearchStatus
from backend.services.embedding_service import EmbeddingProvider, get_embedding_provider
from backend.services.history_service import record_search
from backend.services.scholarship_service import to_summary
from backend.utils.language import detect_language
from backend.utils.similarity import VectorError, cosine_scores, l2_normalize, validate_vector

log = logging.getLogger("scholarshipsaathi.search")


class SearchUnavailable(RuntimeError):
    pass


@dataclass
class _Index:
    signature: tuple
    chunk_ids: list[int]
    scholarship_ids: list[str]
    sections: list[str]
    texts: list[str]
    matrix: np.ndarray  # rows L2-normalised


_cache: dict[str, _Index] = {}
_lock = threading.Lock()


def clear_index_cache() -> None:
    with _lock:
        _cache.clear()


def _build_index(db: Session, provider: EmbeddingProvider) -> _Index:
    repo = ScholarshipRepository(db)
    if provider.persist_vectors:
        # Cheap check first: only reload all vectors when they actually changed.
        signature = (provider.model_id, *repo.embedding_signature(provider.model_id))
        with _lock:
            if provider.model_id in _cache and _cache[provider.model_id].signature == signature:
                return _cache[provider.model_id]
        pairs = repo.chunks_with_embeddings(provider.model_id)
        rows, dims = [], set()
        for chunk, emb in pairs:
            try:
                vec = validate_vector(json.loads(emb.vector_json), expected_dim=emb.dimensions)
            except (VectorError, ValueError) as exc:  # zero, NaN/inf, wrong dims or corrupt JSON
                log.warning("Skipping stored embedding %s: %s", emb.id, exc)
                continue
            rows.append((chunk, vec))
            dims.add(vec.size)
        if len(dims) > 1:
            raise SearchUnavailable(f"Stored vectors for {provider.model_id} have mixed dimensions {sorted(dims)}; re-run embedding generation.")
        chunks = [c for c, _ in rows]
        matrix = l2_normalize(np.vstack([v for _, v in rows])) if rows else np.zeros((0, 0), dtype=np.float32)
    else:
        # Development mock: vectors are computed in memory and never stored.
        chunks = repo.all_chunks()
        signature = (provider.model_id, tuple(c.text_hash for c in chunks))
        with _lock:
            if provider.model_id in _cache and _cache[provider.model_id].signature == signature:
                return _cache[provider.model_id]
        vecs = provider.embed_texts([c.text for c in chunks]) if chunks else []
        matrix = l2_normalize(np.vstack(vecs)) if vecs else np.zeros((0, 0), dtype=np.float32)

    idx = _Index(
        signature=signature,
        chunk_ids=[c.id for c in chunks],
        scholarship_ids=[c.scholarship_id for c in chunks],
        sections=[c.section for c in chunks],
        texts=[c.text for c in chunks],
        matrix=matrix,
    )
    with _lock:
        _cache[provider.model_id] = idx
    return idx


def warm_up(db: Session) -> int:
    """Load the vector index into memory at startup so the first search is fast. No model call."""
    provider = get_embedding_provider()
    if provider is None or not provider.persist_vectors:
        return 0
    return int(_build_index(db, provider).matrix.shape[0])


def status(db: Session) -> SearchStatus:
    repo = ScholarshipRepository(db)
    total = repo.chunk_count()
    provider = get_embedding_provider()
    if provider is None:
        return SearchStatus(
            mode="unavailable", app_mode=settings.app_mode, provider_configured=False, model_id=None,
            embedded_chunks=0, total_chunks=total,
            message="Smart search is waiting for the Param 2 Embedding API to be configured. You can still browse all scholarships.",
        )
    if provider.is_mock:
        return SearchStatus(
            mode="mock", app_mode=settings.app_mode, provider_configured=True, model_id=provider.model_id,
            embedded_chunks=total, total_chunks=total,
            message="DEVELOPMENT MOCK MODE: results come from a spelling-based test function, not Param 2. Not real semantic search.",
        )
    embedded = repo.embedded_chunk_count(provider.model_id)
    msg = "Multilingual search powered by BharatGen Param 2 Embedding."
    if embedded == 0:
        msg = "Param 2 is configured but no scholarship has been embedded yet. Run: python -m scripts.generate_embeddings"
    elif embedded < total:
        msg += f" ({embedded}/{total} passages indexed — run generate_embeddings to finish.)"
    return SearchStatus(
        mode="param2", app_mode=settings.app_mode, provider_configured=True, model_id=provider.model_id,
        embedded_chunks=embedded, total_chunks=total, message=msg,
    )


_QUERY_CACHE: "OrderedDict[tuple[str, str, str], np.ndarray]" = OrderedDict()
_QUERY_CACHE_MAX = 256


def _query_vector(provider: EmbeddingProvider, query: str) -> np.ndarray:
    """Param 2 query embedding, reused for an identical repeated query (same model, same text)."""
    key = (type(provider).__name__, provider.model_id, query)
    with _lock:
        if key in _QUERY_CACHE:
            _QUERY_CACHE.move_to_end(key)
            return _QUERY_CACHE[key]
    vec = provider.embed_query(query)
    with _lock:
        _QUERY_CACHE[key] = vec
        while len(_QUERY_CACHE) > _QUERY_CACHE_MAX:
            _QUERY_CACHE.popitem(last=False)
    return vec


def _passage_language(section: str) -> str:
    return section.removeprefix("summary_") if section.startswith("summary_") else "english"


def search(db: Session, req: SearchRequest, provider: EmbeddingProvider | None = None) -> SearchResponse:
    provider = provider or get_embedding_provider()
    if provider is None:
        raise SearchUnavailable("Param 2 Embedding is not configured, so smart search is unavailable.")

    index = _build_index(db, provider)
    if index.matrix.size == 0:
        raise SearchUnavailable("No scholarship passages have been embedded with the active model yet.")

    query_vec = _query_vector(provider, req.query)  # <-- the single model call per (new) search
    scores = cosine_scores(query_vec, index.matrix)

    repo = ScholarshipRepository(db)
    allowed = {s.id: s for s in repo.filtered(req.filters)}
    min_score = settings.search_min_score

    # Group chunks by scholarship: score = best chunk; keep top passages for explanation.
    grouped: dict[str, list[tuple[float, int]]] = {}
    for i in np.argsort(-scores):
        sid = index.scholarship_ids[i]
        if sid not in allowed:
            continue
        sc = float(scores[i])
        if sc < min_score:
            break
        grouped.setdefault(sid, []).append((sc, int(i)))

    ranked = sorted(grouped.items(), key=lambda kv: kv[1][0][0], reverse=True)[: req.top_k]
    results = [
        SearchResult(
            scholarship=to_summary(allowed[sid]),
            score=round(hits[0][0], 4),
            passages=[
                MatchedPassage(section=index.sections[i], text=index.texts[i], score=round(sc, 4),
                               language=_passage_language(index.sections[i]))
                for sc, i in hits[:3]
            ],
        )
        for sid, hits in ranked
    ]

    notice = None
    if provider.is_mock:
        notice = "DEVELOPMENT MOCK MODE — results are from a spelling-based test function, not Param 2 semantic search."
    elif not results:
        notice = "No sufficiently relevant scholarships found. Try different words or remove some filters."

    detected = req.language if req.language != "auto" else detect_language(req.query)
    if req.user_id:
        record_search(db, req.user_id, req.query, req.language, req.filters.model_dump(exclude_defaults=True),
                      len(results), "mock" if provider.is_mock else "param2")

    return SearchResponse(
        query=req.query, language=req.language, detected_language=detected, mode="mock" if provider.is_mock else "param2",
        model_id=provider.model_id, is_mock=provider.is_mock, results=results,
        total_candidates=len(allowed), min_score=min_score, notice=notice,
    )
