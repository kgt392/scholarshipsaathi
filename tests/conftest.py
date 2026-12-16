"""Shared pytest fixtures.

All records here are clearly FAKE test fixtures (ids start with "test-"). The FakeProvider is a
test-only keyword-count function used solely to unit-test ranking/grouping/filter logic; it is
not an AI model and is never importable from the application.
"""
from __future__ import annotations

import os

# Tests never use the real .env (API key, competition mode): these values win over .env because
# python-dotenv does not override variables that are already set.
os.environ.update({"APP_MODE": "development", "EMBEDDING_PROVIDER": "none", "PARAM2_API_URL": "",
                   "PARAM2_API_KEY": "", "SEARCH_MIN_SCORE": "0.30", "DATABASE_URL": "sqlite://"})

import dataclasses
import json
from datetime import date, timedelta

import numpy as np
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend import database
from backend.database import init_db
from backend.models import ChunkEmbedding
from backend.services import search_service
from backend.services.embedding_service import EmbeddingProvider
from backend.services.scholarship_service import upsert_scholarship

TEST_USER = "test-user-0001"
OTHER_USER = "test-user-0002"


# ----------------------------------------------------------------------------- fake provider
class FakeProvider(EmbeddingProvider):
    """TEST ONLY. Vector = counts of a small keyword vocabulary (+ a tiny constant dim)."""

    VOCAB = ("postgraduate", "school", "girls", "phd", "research", "merit", "maharashtra", "fellowship")
    model_id = "test-fake"
    is_mock = False
    persist_vectors = True

    def __init__(self):
        self.calls: list[list[str]] = []

    def is_configured(self) -> bool:
        return True

    def embed_texts(self, texts):
        self.calls.append(list(texts))
        out = []
        for t in texts:
            low = t.lower()
            vec = [float(low.count(w)) for w in self.VOCAB] + [0.05]
            out.append(np.asarray(vec, dtype=np.float32))
        return out


def store_embeddings(db, provider: EmbeddingProvider) -> int:
    """Embed every chunk with *provider* and store rows (test helper, mirrors generate_embeddings)."""
    from backend.models import ScholarshipChunk

    chunks = list(db.query(ScholarshipChunk).all())
    vecs = provider.embed_texts([c.text for c in chunks])
    for c, v in zip(chunks, vecs):
        db.add(ChunkEmbedding(chunk_id=c.id, model_id=provider.model_id, dimensions=int(v.size),
                              vector_json=json.dumps(v.tolist()), source_text_hash=c.text_hash))
    db.commit()
    return len(chunks)


# ----------------------------------------------------------------------------- database
@pytest.fixture()
def engine():
    eng = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)

    @event.listens_for(eng, "connect")
    def _fk(dbapi_conn, _):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    init_db(bind=eng)
    yield eng
    eng.dispose()


@pytest.fixture()
def session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@pytest.fixture()
def db(session_factory):
    s = session_factory()
    try:
        yield s
    finally:
        s.close()


@pytest.fixture(autouse=True)
def _clear_index_cache():
    search_service.clear_index_cache()
    yield
    search_service.clear_index_cache()


@pytest.fixture(autouse=True)
def no_provider(monkeypatch):
    """Simulate 'Param 2 not configured' regardless of the developer's local .env."""
    monkeypatch.setattr(search_service, "get_embedding_provider", lambda *a, **k: None)
    import backend.main as main_mod
    monkeypatch.setattr(main_mod, "get_embedding_provider", lambda *a, **k: None)


@pytest.fixture()
def client(session_factory, monkeypatch):
    import backend.main as main_mod

    monkeypatch.setattr(main_mod, "init_db", lambda *a, **k: None)  # never touch the real DB file

    def _get_db():
        s = session_factory()
        try:
            yield s
        finally:
            s.close()

    main_mod.app.dependency_overrides[database.get_db] = _get_db
    with TestClient(main_mod.app) as c:
        yield c
    main_mod.app.dependency_overrides.clear()


# ----------------------------------------------------------------------------- records
@pytest.fixture()
def sample_records() -> list[dict]:
    today = date.today()
    return [
        {
            "id": "test-pg-merit",
            "name": "Test Postgraduate Merit Scholarship",
            "sponsoring_authority": "Test Department of Higher Education",
            "description": "FAKE TEST RECORD. Merit scholarship for postgraduate students.",
            "eligibility": "Postgraduate students with merit in the qualifying examination.",
            "education_levels": ["Postgraduate"],
            "category": "Merit",
            "states": ["All India"],
            "benefits": "Rs 1,000 per month (test value).",
            "income_criteria": "Family income up to Rs 4.5 lakh per annum (test value).",
            "income_limit_inr": 450000,
            "application_deadline": (today + timedelta(days=30)).isoformat(),
            "application_url": "https://scholarships.gov.in/test",
            "source_url": "https://scholarships.gov.in/test",
            "verified_on": today.isoformat(),
            "verification_status": "verified",
            "application_status": "open",
        },
        {
            "id": "test-school-girls",
            "name": "Test School Girls Scholarship",
            "sponsoring_authority": "Test State Department",
            "description": "FAKE TEST RECORD. Support for girls in school in Maharashtra.",
            "eligibility": "Girls studying in school classes 9 and 10.",
            "education_levels": ["School"],
            "category": "Girls",
            "states": ["Maharashtra"],
            "benefits": "Not stated",
            "income_criteria": "Family income up to Rs 2.5 lakh (test value).",
            "income_limit_inr": 250000,
            "application_deadline": None,
            "application_url": "https://mahadbt.maharashtra.gov.in/test",
            "source_url": "https://mahadbt.maharashtra.gov.in/test",
            "verified_on": None,
            "verification_status": "unverified",
            "application_status": "unknown",
        },
        {
            "id": "test-phd-fellowship",
            "name": "Test PhD Research Fellowship",
            "sponsoring_authority": "Test Research Council",
            "description": "FAKE TEST RECORD. Fellowship for PhD research scholars.",
            "eligibility": "Full-time PhD research scholars.",
            "education_levels": ["PhD"],
            "category": "Research",
            "states": ["Tamil Nadu"],
            "benefits": "Monthly research fellowship (test value).",
            "income_criteria": None,
            "income_limit_inr": None,
            "application_deadline": (today + timedelta(days=60)).isoformat(),
            "application_url": "https://www.ugc.gov.in/test",
            "source_url": "https://www.ugc.gov.in/test",
            "verified_on": today.isoformat(),
            "verification_status": "verified",
            "application_status": "closed",
        },
    ]


@pytest.fixture()
def seeded_db(db, sample_records):
    for r in sample_records:
        upsert_scholarship(db, r)
    return db


@pytest.fixture()
def fake_provider(monkeypatch):
    provider = FakeProvider()
    monkeypatch.setattr(search_service, "get_embedding_provider", lambda *a, **k: provider)
    return provider


@pytest.fixture()
def low_threshold(monkeypatch):
    """Make the min score configurable per test without touching the frozen global settings."""

    def _set(value: float):
        monkeypatch.setattr(search_service, "settings", dataclasses.replace(search_service.settings, search_min_score=value))

    _set(0.0)
    return _set
