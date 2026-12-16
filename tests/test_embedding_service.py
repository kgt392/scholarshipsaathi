"""Embedding provider behaviour: configuration gates, mock isolation and Param 2 error handling.

The plumbing tests use httpx.MockTransport with a TEST-ONLY payload shape (retry/error handling);
``test_param2_official_format`` checks the real request/response format from the official example.
"""
import dataclasses

import httpx
import numpy as np
import pytest

from backend.config import Settings
from backend.services import embedding_service as es


def _cfg(**kw):
    base = dict(app_mode="development", embedding_provider="param2", param2_api_url="https://param2.test/embed",
                param2_api_key="test-key", param2_model="test-model", param2_max_retries=2, param2_batch_size=2)
    base.update(kw)
    return dataclasses.replace(Settings(), **base)


def test_param2_not_configured_returns_none():
    assert es.get_embedding_provider(_cfg(param2_api_url="", param2_api_key="")) is None
    assert es.get_embedding_provider(_cfg(param2_api_key="")) is None
    assert isinstance(es.get_embedding_provider(_cfg()), es.Param2EmbeddingProvider)


def test_param2_unconfigured_raises_on_use():
    with pytest.raises(es.EmbeddingNotConfigured):
        es.Param2EmbeddingProvider(_cfg(param2_api_key="")).embed_text("hello")


def test_param2_official_format():
    """Request/response shape from the official BharatGen example and model card."""
    import json
    seen = []

    def handler(req):
        seen.append((req.headers.get("authorization"), json.loads(req.content)))
        n = len(json.loads(req.content)["input"])
        # OpenAI-style response, deliberately out of order to check sorting by index
        data = [{"object": "embedding", "index": i, "embedding": [float(i + 1), 0.0]} for i in reversed(range(n))]
        return httpx.Response(200, json={"object": "list", "data": data, "model": "param2-embedding"})

    p = es.Param2EmbeddingProvider(_cfg(param2_model="param2-embedding"),
                                   client=httpx.Client(transport=httpx.MockTransport(handler)))
    docs = p.embed_texts(["doc a", "doc b"])
    assert [v[0] for v in docs] == [1.0, 2.0]
    auth, body = seen[0]
    assert auth == "Bearer test-key"
    assert body == {"model": "param2-embedding", "input": ["doc a", "doc b"]}  # documents: no instruction
    p.embed_query("मुझे छात्रवृत्ति चाहिए")
    assert seen[1][1]["instruction"] == "Retrieve text based on user query."
    assert p.model_id == "param2:param2-embedding"


def test_none_provider():
    assert es.get_embedding_provider(_cfg(embedding_provider="none")) is None


def test_mock_refused_in_competition_mode():
    assert es.get_embedding_provider(_cfg(app_mode="competition", embedding_provider="mock")) is None
    with pytest.raises(es.EmbeddingNotConfigured):
        es.MockEmbeddingProvider(_cfg(app_mode="competition"))


def test_mock_allowed_in_development_but_labelled():
    p = es.get_embedding_provider(_cfg(embedding_provider="mock"))
    assert isinstance(p, es.MockEmbeddingProvider)
    assert p.is_mock is True and p.persist_vectors is False
    assert "MOCK" in p.model_id
    v = p.embed_text("scholarship")
    assert v.ndim == 1 and np.linalg.norm(v) > 0


# ----------------------------------------------------------------------------- Param 2 plumbing
class _TestParam2(es.Param2EmbeddingProvider):
    """TEST-ONLY subclass with an invented payload shape to exercise error handling."""

    SCHEMA_IMPLEMENTED = True

    def _auth_headers(self):
        return {"X-Test-Key": self.cfg.param2_api_key}

    def _build_payload(self, texts, instruction=None):
        return {"inputs": list(texts)}

    def _parse_vectors(self, body):
        return body["vectors"]


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    monkeypatch.setattr(es.Param2EmbeddingProvider, "_sleep", staticmethod(lambda *a, **k: None))


def _provider(handler, **cfg):
    return _TestParam2(_cfg(**cfg), client=httpx.Client(transport=httpx.MockTransport(handler)))


def test_param2_success_batches_and_discovers_dimensions():
    seen = []

    def handler(req):
        import json
        texts = json.loads(req.content)["inputs"]
        seen.append(len(texts))
        return httpx.Response(200, json={"vectors": [[1.0, float(i), 0.5] for i in range(len(texts))]})

    p = _provider(handler)
    assert p.is_configured()
    vecs = p.embed_texts(["a", "b", "c"])
    assert seen == [2, 1]  # batch size 2
    assert len(vecs) == 3 and all(v.size == 3 for v in vecs)
    assert p.model_id == "param2:test-model"


@pytest.mark.parametrize("code", [401, 403])
def test_param2_auth_error(code):
    with pytest.raises(es.EmbeddingAuthError):
        _provider(lambda r: httpx.Response(code)).embed_text("x")


def test_param2_rate_limit_after_retries():
    calls = []

    def handler(req):
        calls.append(1)
        return httpx.Response(429, headers={"Retry-After": "1"})

    with pytest.raises(es.EmbeddingRateLimited):
        _provider(handler).embed_text("x")
    assert len(calls) == 2


def test_param2_rate_limit_then_success():
    state = {"n": 0}

    def handler(req):
        state["n"] += 1
        if state["n"] == 1:
            return httpx.Response(429)
        return httpx.Response(200, json={"vectors": [[0.1, 0.2]]})

    assert _provider(handler).embed_text("x").size == 2


def test_param2_timeout():
    def handler(req):
        raise httpx.ReadTimeout("slow", request=req)

    with pytest.raises(es.EmbeddingTimeout):
        _provider(handler).embed_text("x")


def test_param2_server_error():
    with pytest.raises(es.EmbeddingError):
        _provider(lambda r: httpx.Response(500)).embed_text("x")


@pytest.mark.parametrize(
    "body",
    [
        {"vectors": [[0.0, 0.0]]},            # zero vector
        {"vectors": []},                       # wrong count
        {"vectors": [["a", "b"]]},             # non-numeric
        {"unexpected": True},                  # missing key
    ],
)
def test_param2_invalid_response(body):
    with pytest.raises(es.EmbeddingInvalidResponse):
        _provider(lambda r: httpx.Response(200, json=body)).embed_text("x")


def test_param2_nan_in_response():
    raw = b'{"vectors": [[1.0, NaN]]}'  # Python's json accepts NaN; we must still reject it
    with pytest.raises(es.EmbeddingInvalidResponse):
        _provider(lambda r: httpx.Response(200, content=raw, headers={"content-type": "application/json"})).embed_text("x")


def test_param2_inconsistent_dimensions_across_batch():
    with pytest.raises(es.EmbeddingInvalidResponse):
        _provider(lambda r: httpx.Response(200, json={"vectors": [[1.0, 2.0], [1.0, 2.0, 3.0]]})).embed_texts(["a", "b"])


def test_param2_rejects_empty_text():
    with pytest.raises(es.EmbeddingError):
        _provider(lambda r: httpx.Response(200, json={"vectors": [[1.0]]})).embed_texts(["  "])
