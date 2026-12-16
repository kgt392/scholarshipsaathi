"""Dataset validation, import idempotency and the embedding-generation guard rails."""
import json

import pytest

from backend.models import ChunkEmbedding, Scholarship
from backend.services.embedding_service import MockEmbeddingProvider
from scripts.generate_embeddings import generate_embeddings
from scripts.import_scholarships import import_records
from scripts.validate_dataset import load_dataset, validate_records
from tests.conftest import FakeProvider


def _errors(records):
    return [i for i in validate_records(records) if i.severity == "error"]


def test_sample_records_are_valid(sample_records):
    assert _errors(sample_records) == []


def test_duplicate_id_and_name(sample_records):
    dup_id = dict(sample_records[1], id="test-pg-merit")
    dup_name = dict(sample_records[2], id="test-other", name="TEST POSTGRADUATE MERIT SCHOLARSHIP")
    msgs = " ".join(i.message for i in _errors(sample_records + [dup_id, dup_name]))
    assert "Duplicate id" in msgs
    assert "Duplicate scheme name" in msgs


@pytest.mark.parametrize("url", ["not a url", "ftp://scholarships.gov.in/x", "https://", "scholarships.gov.in/x"])
def test_invalid_url(sample_records, url):
    rec = dict(sample_records[0], source_url=url)
    assert any("source_url" in i.message for i in _errors([rec]))


def test_unofficial_domain_is_warning(sample_records):
    rec = dict(sample_records[0], source_url="https://some-scholarship-blog.com/post")
    issues = validate_records([rec])
    assert not _errors([rec])
    assert any(i.severity == "warning" and "official" in i.message for i in issues)


@pytest.mark.parametrize("key", ["id", "name", "source_url", "verification_status", "application_status"])
def test_missing_required_field(sample_records, key):
    rec = {k: v for k, v in sample_records[0].items() if k != key}
    assert _errors([rec]), f"missing {key} should be an error"


@pytest.mark.parametrize(
    "patch",
    [
        {"education_levels": ["Kindergarten"]},
        {"application_status": "maybe"},
        {"verification_status": "trust-me"},
        {"application_deadline": "31/12/2026"},
        {"verified_on": "yesterday"},
    ],
)
def test_invalid_values(sample_records, patch):
    assert _errors([dict(sample_records[0], **patch)])


def test_load_dataset(tmp_path, sample_records):
    p = tmp_path / "d.json"
    p.write_text(json.dumps({"records": sample_records}), encoding="utf-8")
    assert len(load_dataset(p)) == 3


def test_import_idempotent(db, sample_records):
    first = import_records(db, sample_records)
    assert first["created"] == 3
    second = import_records(db, sample_records)
    assert second["unchanged"] == 3 and second.get("created", 0) == 0
    changed = [dict(sample_records[0], benefits="Rs 5 (test value)")] + sample_records[1:]
    third = import_records(db, changed)
    assert third["updated"] == 1 and third["unchanged"] == 2
    assert db.query(Scholarship).count() == 3


def test_import_refuses_invalid(db, sample_records):
    bad = sample_records + [dict(sample_records[0])]  # duplicate id
    with pytest.raises(ValueError):
        import_records(db, bad)
    assert db.query(Scholarship).count() == 0


def test_generate_embeddings_refuses_mock(seeded_db):
    with pytest.raises(ValueError):
        generate_embeddings(seeded_db, MockEmbeddingProvider())
    assert seeded_db.query(ChunkEmbedding).count() == 0


def test_generate_embeddings_stores_and_skips(seeded_db):
    p = FakeProvider()
    out = generate_embeddings(seeded_db, p)
    total = seeded_db.query(ChunkEmbedding).count()
    assert out["embedded"] == total > 0
    assert out["model_id"] == "test-fake" and out["dimensions"] == len(FakeProvider.VOCAB) + 1
    row = seeded_db.query(ChunkEmbedding).first()
    assert row.dimensions == len(json.loads(row.vector_json))
    again = generate_embeddings(seeded_db, p)
    assert again["embedded"] == 0 and again["skipped"] == total


def test_official_dataset_validates_if_present():
    from scripts.validate_dataset import DEFAULT_PATH
    if not DEFAULT_PATH.exists():
        pytest.skip("data/scholarships_official.json not created yet")
    records = load_dataset(DEFAULT_PATH)
    assert records, "dataset is empty"
    assert _errors(records) == []
    assert all(not r["id"].startswith("test-") for r in records)
