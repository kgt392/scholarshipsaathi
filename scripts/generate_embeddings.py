"""Generate and store Param 2 embeddings for every scholarship passage that lacks a fresh one.

Usage:
    python -m scripts.generate_embeddings            # only missing / stale passages
    python -m scripts.generate_embeddings --rebuild  # re-embed everything for the current model

MODEL CALLS: this script sends scholarship passage text to BharatGen Param 2 Embedding
(batched, PARAM2_BATCH_SIZE per request). It never uses any other model and refuses to run
with the development mock provider.
"""
from __future__ import annotations

import argparse
import json
import sys

from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.database import SessionLocal, init_db
from backend.models import ChunkEmbedding
from backend.repositories.scholarship_repository import ScholarshipRepository
from backend.services.embedding_service import EmbeddingError, EmbeddingProvider, get_embedding_provider
from backend.services.search_service import clear_index_cache


def generate_embeddings(db: Session, provider: EmbeddingProvider, rebuild: bool = False, batch_size: int = 32) -> dict:
    if provider is None or provider.is_mock or not provider.persist_vectors:
        raise ValueError("Refusing to store embeddings from a mock/placeholder provider. Configure Param 2.")
    repo = ScholarshipRepository(db)
    if rebuild:
        db.execute(delete(ChunkEmbedding).where(ChunkEmbedding.model_id == provider.model_id))
        db.commit()
    pending = repo.chunks_missing_embeddings(provider.model_id)
    total_chunks = repo.chunk_count()
    dims: int | None = None
    embedded = 0

    for start in range(0, len(pending), batch_size):
        batch = pending[start : start + batch_size]
        vectors = provider.embed_texts([c.text for c in batch])
        for chunk, vec in zip(batch, vectors):
            if dims is None:
                dims = int(vec.size)
            elif vec.size != dims:
                raise ValueError(f"Dimension changed mid-run ({dims} -> {vec.size}); aborting.")
            # replace any stale vector for this chunk+model
            db.execute(delete(ChunkEmbedding).where(
                ChunkEmbedding.chunk_id == chunk.id, ChunkEmbedding.model_id == provider.model_id))
            db.add(ChunkEmbedding(
                chunk_id=chunk.id, model_id=provider.model_id, dimensions=int(vec.size),
                vector_json=json.dumps([float(x) for x in vec.tolist()]), source_text_hash=chunk.text_hash,
            ))
        db.commit()
        embedded += len(batch)
        print(f"  embedded {embedded}/{len(pending)} passages", flush=True)

    clear_index_cache()
    return {"embedded": embedded, "skipped": total_chunks - len(pending), "model_id": provider.model_id, "dimensions": dims}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rebuild", action="store_true")
    args = ap.parse_args()
    init_db()
    provider = get_embedding_provider()
    if provider is None or provider.is_mock:
        print("Param 2 Embedding is not configured (or mock mode is set). Nothing was embedded.\n"
              "Fill PARAM2_* in .env, implement the documented request format in "
              "backend/services/embedding_service.py, set EMBEDDING_PROVIDER=param2, then retry.")
        return 1
    with SessionLocal() as db:
        try:
            result = generate_embeddings(db, provider, rebuild=args.rebuild)
        except EmbeddingError as exc:
            print(f"Embedding failed: {exc}")
            return 1
    print(f"Done: {result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
