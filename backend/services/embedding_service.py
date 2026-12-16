"""Embedding providers.

ScholarshipSaathi uses exactly ONE AI model: BharatGen Param 2 Embedding.

* ``Param2EmbeddingProvider`` – the real provider. It follows the official sources only:
  - the event API example from BharatGen (``POST {PARAM2_API_URL}`` = ``.../v1/embeddings``,
    ``Authorization: Bearer <key>``, JSON body ``{"model": "param2-embedding", "input": ...}``);
  - the official model card (huggingface.co/bharatgenai/Param2-Embedding-1.4B): an OpenAI-style
    ``/v1/embeddings`` endpoint that also accepts ``instruction``; queries get the task instruction
    "Retrieve text based on user query.", documents/passages get NO instruction; embeddings are
    L2-normalised and similarity is their dot product (= cosine similarity).
  If URL or key is missing the provider reports itself as not configured and search returns 503.

* ``MockEmbeddingProvider`` – DEVELOPMENT ONLY. A deterministic character n-gram hashing
  function (not a model, not semantic, not multilingual). It exists purely so the UI and
  pipeline can be exercised before API access. It is refused when APP_MODE=competition, its
  vectors are never written to the database, and every response produced with it is
  labelled ``is_mock: true``.

There is no fallback from Param 2 to anything else.
"""
from __future__ import annotations

import hashlib
import logging
import time
from abc import ABC, abstractmethod
from collections.abc import Sequence

import httpx
import numpy as np

from backend.config import Settings, settings
from backend.utils.similarity import VectorError, validate_vector

log = logging.getLogger("scholarshipsaathi.embeddings")


# ----------------------------------------------------------------------------- errors
class EmbeddingError(RuntimeError):
    """Base class for embedding failures."""


class EmbeddingNotConfigured(EmbeddingError):
    pass


class EmbeddingAuthError(EmbeddingError):
    pass


class EmbeddingRateLimited(EmbeddingError):
    pass


class EmbeddingTimeout(EmbeddingError):
    pass


class EmbeddingInvalidResponse(EmbeddingError):
    pass


# ----------------------------------------------------------------------------- interface
class EmbeddingProvider(ABC):
    #: Stored next to every vector so vectors from different models are never mixed.
    model_id: str
    #: True only for the development mock.
    is_mock: bool = False
    #: Mock vectors are never persisted.
    persist_vectors: bool = True

    @abstractmethod
    def is_configured(self) -> bool: ...

    @abstractmethod
    def embed_texts(self, texts: Sequence[str]) -> list[np.ndarray]:
        """Return one validated vector per input text, in order."""

    def embed_text(self, text: str) -> np.ndarray:
        return self.embed_texts([text])[0]

    def embed_query(self, text: str) -> np.ndarray:
        """Embed a user's search query. Providers that use a query instruction override this."""
        return self.embed_text(text)

    @staticmethod
    def _validate_batch(vectors: Sequence[Sequence[float]], expected_count: int) -> list[np.ndarray]:
        if len(vectors) != expected_count:
            raise EmbeddingInvalidResponse(f"Expected {expected_count} vectors, received {len(vectors)}.")
        out: list[np.ndarray] = []
        dim: int | None = None
        for i, vec in enumerate(vectors):
            try:
                arr = validate_vector(vec, expected_dim=dim)
            except VectorError as exc:
                raise EmbeddingInvalidResponse(f"Vector #{i} invalid: {exc}") from exc
            dim = arr.size  # dimensions are discovered from the response, never hard-coded
            out.append(arr)
        return out


# ----------------------------------------------------------------------------- Param 2
class Param2EmbeddingProvider(EmbeddingProvider):
    """BharatGen Param 2 Embedding over HTTP.

    Setup: put PARAM2_API_URL and PARAM2_API_KEY in .env, then run
    ``python -m scripts.generate_embeddings`` and ``python -m evaluation.run_evaluation``.
    """

    SCHEMA_IMPLEMENTED = True  # request/response format follows the official example and model card

    def __init__(self, cfg: Settings = settings, client: httpx.Client | None = None):
        self.cfg = cfg
        self.model_id = f"param2:{cfg.param2_model or 'param2-embedding'}" + (
            f"@{cfg.param2_dimensions}" if cfg.param2_dimensions else "")
        self._client = client

    # -- official request / response format ---------------------------------------------
    def _auth_headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.cfg.param2_api_key}", "Content-Type": "application/json"}

    def _build_payload(self, texts: Sequence[str], instruction: str | None = None) -> dict:
        body: dict = {"model": self.cfg.param2_model or "param2-embedding", "input": list(texts)}
        if instruction:
            body["instruction"] = instruction
        if self.cfg.param2_dimensions:
            body["dimensions"] = self.cfg.param2_dimensions
        return body

    def _parse_vectors(self, body: dict) -> list[list[float]]:
        """OpenAI-style response: {"data": [{"index": i, "embedding": [...]}, ...]}."""
        data = body["data"]
        if not isinstance(data, list):
            raise TypeError("'data' is not a list")
        if all(isinstance(d, dict) and "index" in d for d in data):
            data = sorted(data, key=lambda d: d["index"])
        return [d["embedding"] for d in data]

    def embed_query(self, text: str) -> np.ndarray:
        return self.embed_texts([text], instruction=self.cfg.param2_query_instruction or None)[0]

    # -- generic, documented-independent plumbing ----------------------------------------
    def is_configured(self) -> bool:
        return bool(self.SCHEMA_IMPLEMENTED and self.cfg.param2_api_url and self.cfg.param2_api_key)

    @property
    def client(self) -> httpx.Client:
        if self._client is None:
            self._client = httpx.Client(timeout=self.cfg.param2_timeout_seconds)
        return self._client

    def embed_texts(self, texts: Sequence[str], instruction: str | None = None) -> list[np.ndarray]:
        if not self.is_configured():
            raise EmbeddingNotConfigured(
                "Param 2 Embedding is not configured yet. Add the official API details to .env "
                "and implement the documented request format in backend/services/embedding_service.py."
            )
        texts = [t for t in texts]
        if not texts or any(not isinstance(t, str) or not t.strip() for t in texts):
            raise EmbeddingError("All texts must be non-empty strings.")

        results: list[np.ndarray] = []
        size = max(1, self.cfg.param2_batch_size)
        for start in range(0, len(texts), size):
            batch = texts[start : start + size]
            raw = self._post_with_retries(batch, instruction)
            results.extend(self._validate_batch(raw, len(batch)))
        dims = {v.size for v in results}
        if len(dims) != 1:
            raise EmbeddingInvalidResponse(f"Inconsistent vector dimensions across batches: {sorted(dims)}")
        return results

    def _post_with_retries(self, batch: Sequence[str], instruction: str | None = None) -> list[list[float]]:
        attempts = max(1, self.cfg.param2_max_retries)
        for attempt in range(1, attempts + 1):
            try:
                resp = self.client.post(
                    self.cfg.param2_api_url, json=self._build_payload(batch, instruction), headers=self._auth_headers()
                )
            except httpx.TimeoutException as exc:
                if attempt == attempts:
                    raise EmbeddingTimeout(f"Param 2 request timed out after {attempts} attempts.") from exc
                self._sleep(attempt)
                continue
            except httpx.HTTPError as exc:
                if attempt == attempts:
                    raise EmbeddingError(f"Could not reach Param 2: {exc}") from exc
                self._sleep(attempt)
                continue

            if resp.status_code in (401, 403):
                raise EmbeddingAuthError("Param 2 rejected the credentials (HTTP %d)." % resp.status_code)
            if resp.status_code == 429:
                if attempt == attempts:
                    raise EmbeddingRateLimited("Param 2 rate limit reached; try again shortly.")
                retry_after = resp.headers.get("Retry-After")
                self._sleep(attempt, float(retry_after) if retry_after and retry_after.isdigit() else None)
                continue
            if resp.status_code >= 500:
                if attempt == attempts:
                    raise EmbeddingError(f"Param 2 server error (HTTP {resp.status_code}).")
                self._sleep(attempt)
                continue
            if resp.status_code >= 400:
                raise EmbeddingError(f"Param 2 request failed (HTTP {resp.status_code}): {resp.text[:300]}")
            try:
                return self._parse_vectors(resp.json())
            except (ValueError, KeyError, TypeError, IndexError) as exc:
                raise EmbeddingInvalidResponse(f"Unexpected Param 2 response format: {exc}") from exc
        raise EmbeddingError("Param 2 request failed.")  # pragma: no cover

    @staticmethod
    def _sleep(attempt: int, seconds: float | None = None) -> None:
        time.sleep(min(seconds if seconds is not None else 0.5 * (2 ** (attempt - 1)), 10.0))


# ----------------------------------------------------------------------------- dev-only mock
class MockEmbeddingProvider(EmbeddingProvider):
    """DEVELOPMENT ONLY — NOT AN AI MODEL, NOT SEMANTIC SEARCH.

    Hashes character trigrams into a fixed-size vector so that the UI and the pipeline can be
    exercised end-to-end. Similarity here only reflects shared spelling, so it cannot match
    Hindi queries to English text. Never used in competition mode; vectors never persisted.
    """

    model_id = "MOCK-DEV-ONLY-char-trigram-hash"
    is_mock = True
    persist_vectors = False
    _DIM = 256

    def __init__(self, cfg: Settings = settings):
        if cfg.is_competition:
            raise EmbeddingNotConfigured("The mock provider is disabled in competition mode.")

    def is_configured(self) -> bool:
        return True

    def embed_texts(self, texts: Sequence[str]) -> list[np.ndarray]:
        out = []
        for text in texts:
            vec = np.zeros(self._DIM, dtype=np.float32)
            t = f"  {text.lower()}  "
            for i in range(len(t) - 2):
                h = int.from_bytes(hashlib.md5(t[i : i + 3].encode("utf-8")).digest()[:4], "little")
                vec[h % self._DIM] += 1.0
            if not vec.any():
                vec[0] = 1.0
            out.append(vec)
        return self._validate_batch(out, len(texts))


# ----------------------------------------------------------------------------- factory
def get_embedding_provider(cfg: Settings = settings) -> EmbeddingProvider | None:
    """Return the configured provider, or None if semantic search is unavailable.

    Never substitutes one provider for another.
    """
    choice = cfg.embedding_provider
    if choice == "param2":
        provider = Param2EmbeddingProvider(cfg)
        return provider if provider.is_configured() else None
    if choice == "mock":
        if cfg.is_competition:
            log.error("EMBEDDING_PROVIDER=mock is not allowed when APP_MODE=competition.")
            return None
        return MockEmbeddingProvider(cfg)
    return None
