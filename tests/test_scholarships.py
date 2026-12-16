"""Scholarship CRUD, listing, filters, facets and DB relationships."""
import json

import pytest
from sqlalchemy.exc import IntegrityError

from backend.models import Bookmark, ChunkEmbedding, Scholarship, ScholarshipChunk
from backend.services.scholarship_service import upsert_scholarship


def test_upsert_creates_record_and_chunks(db, sample_records):
    s, action = upsert_scholarship(db, sample_records[0])
    assert action == "created"
    assert s.education_levels == ["Postgraduate"]
    assert s.states == ["All India"]
    assert s.income_limit_inr == 450000
    assert len(s.chunks) >= 3
    assert {c.section for c in s.chunks} >= {"overview", "eligibility", "benefits"}
    assert all(c.text.startswith("Test Postgraduate Merit Scholarship") for c in s.chunks)


def test_upsert_unchanged_and_updated(db, sample_records):
    upsert_scholarship(db, sample_records[0])
    _, action = upsert_scholarship(db, sample_records[0])
    assert action == "unchanged"
    changed = dict(sample_records[0], benefits="Rs 2,000 per month (test value).")
    s, action = upsert_scholarship(db, changed)
    assert action == "updated"
    assert any("2,000" in c.text for c in s.chunks)


def test_not_stated_benefits_produce_no_benefit_chunk(seeded_db):
    s = seeded_db.get(Scholarship, "test-school-girls")
    assert "benefits" not in {c.section for c in s.chunks}


def test_cascade_delete_removes_chunks_embeddings_bookmarks(seeded_db):
    s = seeded_db.get(Scholarship, "test-pg-merit")
    chunk = s.chunks[0]
    seeded_db.add(ChunkEmbedding(chunk_id=chunk.id, model_id="test-fake", dimensions=2,
                                 vector_json=json.dumps([1.0, 0.0]), source_text_hash=chunk.text_hash))
    seeded_db.add(Bookmark(user_id="test-user-0001", scholarship_id=s.id))
    seeded_db.commit()
    seeded_db.delete(s)
    seeded_db.commit()
    assert seeded_db.query(ScholarshipChunk).filter_by(scholarship_id="test-pg-merit").count() == 0
    assert seeded_db.query(ChunkEmbedding).count() == 0
    assert seeded_db.query(Bookmark).count() == 0


def test_unique_scholarship_name(seeded_db):
    seeded_db.add(Scholarship(id="test-dup", name="Test PhD Research Fellowship", source_url="https://x.gov.in"))
    with pytest.raises(IntegrityError):
        seeded_db.commit()
    seeded_db.rollback()


def test_unique_bookmark_constraint(seeded_db):
    seeded_db.add(Bookmark(user_id="test-user-0001", scholarship_id="test-pg-merit"))
    seeded_db.commit()
    seeded_db.add(Bookmark(user_id="test-user-0001", scholarship_id="test-pg-merit"))
    with pytest.raises(IntegrityError):
        seeded_db.commit()
    seeded_db.rollback()


def test_unique_embedding_per_chunk_and_model(seeded_db):
    chunk = seeded_db.query(ScholarshipChunk).first()
    for _ in range(2):
        seeded_db.add(ChunkEmbedding(chunk_id=chunk.id, model_id="m", dimensions=1, vector_json="[1]",
                                     source_text_hash=chunk.text_hash))
    with pytest.raises(IntegrityError):
        seeded_db.commit()
    seeded_db.rollback()


def test_foreign_key_enforced(db):
    db.add(Bookmark(user_id="test-user-0001", scholarship_id="does-not-exist"))
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


# ----------------------------------------------------------------------------- API
def test_get_scholarship_detail(client, seeded_db):
    r = client.get("/api/v1/scholarships/test-pg-merit")
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "Test Postgraduate Merit Scholarship"
    assert body["source_url"].startswith("https://")
    assert body["income_limit_inr"] == 450000


def test_get_scholarship_404(client, seeded_db):
    assert client.get("/api/v1/scholarships/nope").status_code == 404


def test_list_and_pagination(client, seeded_db):
    r = client.get("/api/v1/scholarships", params={"page": 1, "page_size": 2})
    body = r.json()
    assert r.status_code == 200
    assert body["total"] == 3 and len(body["items"]) == 2
    body2 = client.get("/api/v1/scholarships", params={"page": 2, "page_size": 2}).json()
    assert len(body2["items"]) == 1
    ids = {i["id"] for i in body["items"]} | {i["id"] for i in body2["items"]}
    assert len(ids) == 3


def test_list_validation(client, seeded_db):
    assert client.get("/api/v1/scholarships", params={"page": 0}).status_code == 422
    assert client.get("/api/v1/scholarships", params={"page_size": 1000}).status_code == 422


@pytest.mark.parametrize(
    "params,expected",
    [
        ({"state": "Maharashtra"}, {"test-pg-merit", "test-school-girls"}),  # All India schemes included
        ({"state": "All India"}, {"test-pg-merit"}),
        ({"education_level": "PhD"}, {"test-phd-fellowship"}),
        ({"category": "girls"}, {"test-school-girls"}),
        ({"max_family_income_inr": 200000}, {"test-pg-merit", "test-school-girls", "test-phd-fellowship"}),
        ({"max_family_income_inr": 400000}, {"test-pg-merit", "test-phd-fellowship"}),  # no limit stated -> kept
        ({"verified_only": True}, {"test-pg-merit", "test-phd-fellowship"}),
        ({"open_only": True}, {"test-pg-merit"}),
        ({"q": "fellowship"}, {"test-phd-fellowship"}),
        ({"state": "All"}, {"test-pg-merit", "test-school-girls", "test-phd-fellowship"}),
    ],
)
def test_list_filters(client, seeded_db, params, expected):
    body = client.get("/api/v1/scholarships", params=params).json()
    assert {i["id"] for i in body["items"]} == expected


def test_facets(client, seeded_db):
    body = client.get("/api/v1/scholarships/facets").json()
    assert body["states"][0] == "All India"
    assert set(body["states"]) == {"All India", "Maharashtra", "Tamil Nadu"}
    assert body["total_scholarships"] == 3
    assert body["verified_scholarships"] == 2
    assert body["with_deadline"] == 2
    assert body["education_levels"] == ["School", "Postgraduate", "PhD"]


def test_health(client):
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["search_mode"] == "unavailable"
