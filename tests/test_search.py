"""Search behaviour: 503 when unconfigured, ranking, grouping, filters, thresholds, stale vectors."""
import json

import pytest

from backend.models import ChunkEmbedding, Scholarship, SearchHistory
from backend.services import search_service
from backend.services.scholarship_service import upsert_scholarship
from tests.conftest import TEST_USER, FakeProvider, store_embeddings


def test_search_503_when_param2_not_configured(client, seeded_db):
    r = client.post("/api/v1/search", json={"query": "postgraduate scholarship"})
    assert r.status_code == 503
    assert "Param 2" in r.json()["detail"]
    st = client.get("/api/v1/search/status").json()
    assert st["mode"] == "unavailable" and st["provider_configured"] is False


def test_search_503_when_nothing_embedded(client, seeded_db, fake_provider):
    r = client.post("/api/v1/search", json={"query": "postgraduate"})
    assert r.status_code == 503
    st = client.get("/api/v1/search/status").json()
    assert st["mode"] == "param2" and st["embedded_chunks"] == 0 and st["total_chunks"] > 0


@pytest.mark.parametrize(
    "payload",
    [
        {"query": ""},
        {"query": " "},
        {"query": "a"},
        {"query": "x" * 501},
        {"query": "scholarship", "language": "klingon"},
        {"query": "scholarship", "top_k": 0},
        {"query": "scholarship", "top_k": 51},
        {"query": "scholarship", "user_id": "bad id"},
        {"query": "scholarship", "filters": {"max_family_income_inr": -5}},
    ],
)
def test_invalid_search_requests(client, payload):
    assert client.post("/api/v1/search", json=payload).status_code == 422


def test_ranking_groups_by_scholarship(client, seeded_db, fake_provider, low_threshold):
    store_embeddings(seeded_db, fake_provider)
    r = client.post("/api/v1/search", json={"query": "phd research fellowship", "top_k": 10})
    assert r.status_code == 200
    body = r.json()
    ids = [x["scholarship"]["id"] for x in body["results"]]
    assert ids[0] == "test-phd-fellowship"
    assert len(ids) == len(set(ids))  # one entry per scholarship
    top = body["results"][0]
    assert 1 <= len(top["passages"]) <= 3
    assert top["score"] == top["passages"][0]["score"]
    assert body["mode"] == "param2" and body["is_mock"] is False and body["model_id"] == "test-fake"
    scores = [x["score"] for x in body["results"]]
    assert scores == sorted(scores, reverse=True)


def test_search_respects_filters(client, seeded_db, fake_provider, low_threshold):
    store_embeddings(seeded_db, fake_provider)
    body = client.post("/api/v1/search", json={
        "query": "phd research fellowship", "filters": {"education_level": "Postgraduate"}}).json()
    assert {x["scholarship"]["id"] for x in body["results"]} <= {"test-pg-merit"}
    body = client.post("/api/v1/search", json={
        "query": "school girls maharashtra", "filters": {"state": "Tamil Nadu"}}).json()
    assert "test-school-girls" not in {x["scholarship"]["id"] for x in body["results"]}


def test_min_score_hides_weak_matches(client, seeded_db, fake_provider, low_threshold):
    store_embeddings(seeded_db, fake_provider)
    low_threshold(0.99)
    body = client.post("/api/v1/search", json={"query": "cricket score today"}).json()
    assert body["results"] == []
    assert body["notice"] and "No sufficiently relevant" in body["notice"]


def test_top_k_limit(client, seeded_db, fake_provider, low_threshold):
    store_embeddings(seeded_db, fake_provider)
    body = client.post("/api/v1/search", json={"query": "scholarship merit", "top_k": 1}).json()
    assert len(body["results"]) == 1


def test_stale_embeddings_are_ignored(seeded_db, fake_provider, low_threshold, sample_records):
    store_embeddings(seeded_db, fake_provider)
    before = search_service.status(seeded_db)
    assert before.embedded_chunks == before.total_chunks
    # Change the text of one record -> its changed chunks get new hashes -> old vectors are stale.
    upsert_scholarship(seeded_db, dict(sample_records[2], description="FAKE TEST RECORD. Completely new wording."))
    after = search_service.status(seeded_db)
    assert after.embedded_chunks < after.total_chunks
    from backend.repositories.scholarship_repository import ScholarshipRepository
    missing = ScholarshipRepository(seeded_db).chunks_missing_embeddings("test-fake")
    assert missing and all(c.scholarship_id == "test-phd-fellowship" for c in missing)


def test_other_model_vectors_are_ignored(seeded_db, fake_provider, low_threshold):
    # Vectors stored under a different model id must never be used.
    chunk = seeded_db.get(Scholarship, "test-pg-merit").chunks[0]
    seeded_db.add(ChunkEmbedding(chunk_id=chunk.id, model_id="some-other-model", dimensions=3,
                                 vector_json=json.dumps([1, 2, 3]), source_text_hash=chunk.text_hash))
    seeded_db.commit()
    assert search_service._build_index(seeded_db, fake_provider).matrix.size == 0
    from backend.schemas import SearchRequest
    with pytest.raises(search_service.SearchUnavailable):
        search_service.search(seeded_db, SearchRequest(query="postgraduate"), provider=fake_provider)


def test_search_records_history(client, seeded_db, fake_provider, low_threshold):
    store_embeddings(seeded_db, fake_provider)
    client.post("/api/v1/search", json={"query": "postgraduate merit", "language": "english",
                                        "user_id": TEST_USER, "filters": {"state": "Maharashtra"}})
    client.post("/api/v1/search", json={"query": "no user id given"})
    rows = seeded_db.query(SearchHistory).all()
    assert len(rows) == 1
    assert rows[0].query == "postgraduate merit" and rows[0].language == "english"
    assert json.loads(rows[0].filters_json) == {"state": "Maharashtra"}
    assert rows[0].search_mode == "param2"


def test_one_query_embedding_per_search(client, seeded_db, fake_provider, low_threshold):
    store_embeddings(seeded_db, fake_provider)
    fake_provider.calls.clear()
    client.post("/api/v1/search", json={"query": "postgraduate"})
    assert fake_provider.calls == [["postgraduate"]]


def test_index_cache_reused(seeded_db, fake_provider):
    store_embeddings(seeded_db, fake_provider)
    a = search_service._build_index(seeded_db, fake_provider)
    b = search_service._build_index(seeded_db, fake_provider)
    assert a is b


def test_mock_mode_is_labelled(client, seeded_db, monkeypatch, low_threshold):
    from backend.services.embedding_service import MockEmbeddingProvider
    mock = MockEmbeddingProvider()
    monkeypatch.setattr(search_service, "get_embedding_provider", lambda *a, **k: mock)
    body = client.post("/api/v1/search", json={"query": "postgraduate merit scholarship"}).json()
    assert body["is_mock"] is True and body["mode"] == "mock"
    assert "MOCK" in body["notice"]
    assert seeded_db.query(ChunkEmbedding).count() == 0  # mock vectors are never persisted
    assert client.get("/api/v1/search/status").json()["mode"] == "mock"


def test_dimension_mismatch_between_query_and_index(seeded_db, fake_provider, low_threshold):
    store_embeddings(seeded_db, fake_provider)

    class Wrong(FakeProvider):
        def embed_texts(self, texts):
            import numpy as np
            return [np.ones(3, dtype="float32") for _ in texts]

    from backend.schemas import SearchRequest
    from backend.utils.similarity import VectorError
    w = Wrong()
    with pytest.raises(VectorError):
        search_service.search(seeded_db, SearchRequest(query="postgraduate"), provider=w)
