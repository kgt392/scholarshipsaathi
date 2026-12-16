"""Scholarship business logic: serialisation, listing, facets, comparison and upserts."""
from __future__ import annotations

import json
from datetime import date

from sqlalchemy.orm import Session

from backend.config import settings
from backend.models import Scholarship, ScholarshipChunk
from backend.repositories.scholarship_repository import ScholarshipRepository
from backend.schemas import (
    EDUCATION_LEVELS,
    CompareResponse,
    CompareRow,
    FacetsOut,
    ScholarshipDetail,
    ScholarshipPage,
    ScholarshipSummary,
    SearchFilters,
)
from backend.utils.language import split_description, split_name
from backend.utils.text_processing import build_chunks, normalize_text, text_hash

NOT_STATED = "Not stated"

_SUMMARY_FIELDS = list(ScholarshipSummary.model_fields)
_DETAIL_FIELDS = list(ScholarshipDetail.model_fields)


_DERIVED = {"name_en", "name_local", "summaries"}


def _language_fields(s: Scholarship) -> dict:
    name_en, name_local = split_name(s.name)
    return {"name_en": name_en, "name_local": name_local, "summaries": split_description(s.description)}


def to_summary(s: Scholarship) -> ScholarshipSummary:
    return ScholarshipSummary(**{f: getattr(s, f) for f in _SUMMARY_FIELDS if f not in _DERIVED}, **_language_fields(s))


def to_detail(s: Scholarship) -> ScholarshipDetail:
    return ScholarshipDetail(**{f: getattr(s, f) for f in _DETAIL_FIELDS if f not in _DERIVED}, **_language_fields(s))


def list_scholarships(db: Session, filters: SearchFilters, keyword: str | None, page: int, page_size: int) -> ScholarshipPage:
    rows = ScholarshipRepository(db).filtered(filters, keyword)
    start = (page - 1) * page_size
    return ScholarshipPage(
        items=[to_summary(s) for s in rows[start : start + page_size]], total=len(rows), page=page, page_size=page_size
    )


def facets(db: Session) -> FacetsOut:
    rows = ScholarshipRepository(db).all()
    states = sorted({st for s in rows for st in s.states if st != "All India"})
    cats = sorted({s.category for s in rows if s.category})
    levels = [lvl for lvl in EDUCATION_LEVELS if any(lvl in s.education_levels for s in rows)]
    return FacetsOut(
        states=["All India", *states],
        education_levels=levels,
        categories=cats,
        total_scholarships=len(rows),
        verified_scholarships=sum(1 for s in rows if s.verification_status == "verified"),
        states_covered=len(states),
        with_deadline=sum(1 for s in rows if s.application_deadline),
    )


# ------------------------------------------------------------------ comparison
_COMPARE_FIELDS: list[tuple[str, str]] = [
    ("name", "Scholarship"),
    ("sponsoring_authority", "Sponsoring authority"),
    ("eligibility", "Eligibility"),
    ("education_levels", "Education level"),
    ("states", "Where it applies"),
    ("benefits", "Financial benefits"),
    ("income_criteria", "Family income criteria"),
    ("application_deadline", "Application deadline"),
    ("application_status", "Application status"),
    ("verification_status", "Information status"),
    ("application_url", "Apply at"),
]


def _display(value) -> str | None:
    if value is None or value == "" or value == []:
        return None
    if isinstance(value, list):
        return ", ".join(value)
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def compare(db: Session, ids: list[str]) -> CompareResponse | None:
    rows = ScholarshipRepository(db).get_many(ids)
    if len(rows) != len(ids):
        return None
    out_rows = []
    for field, label in _COMPARE_FIELDS:
        values = [_display(getattr(s, field)) for s in rows]
        known = [v for v in values if v is not None]
        differs = len(set(known)) > 1 or (0 < len(known) < len(values))
        out_rows.append(CompareRow(field=field, label=label, values=values, differs=differs))
    return CompareResponse(scholarships=[to_detail(s) for s in rows], rows=out_rows)


# ------------------------------------------------------------------ upsert (used by import script)
_TEXT_FIELDS = (
    "name", "sponsoring_authority", "description", "eligibility", "category", "benefits", "income_criteria",
    "required_documents", "application_process", "deadline_note", "application_url", "source_url",
    "source_title", "source_excerpt",
)


def _clean(value):
    if value is None:
        return None
    v = normalize_text(value)
    return v or None


def _parse_date(value) -> date | None:
    if not value:
        return None
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


# Bump when build_chunks changes, so existing records get their passages rebuilt on import.
CHUNKER_VERSION = 2


def record_hash(record: dict) -> str:
    payload = json.dumps(record, sort_keys=True, ensure_ascii=False, default=str)
    return text_hash(f"chunker-v{CHUNKER_VERSION}|{payload}")


def upsert_scholarship(db: Session, record: dict, is_mock: bool = False) -> tuple[Scholarship, str]:
    """Insert or update one record and rebuild its chunks if the text changed.

    Returns (scholarship, action) where action is 'created', 'updated' or 'unchanged'.
    Changed chunks get a new text_hash, so their old embeddings become stale automatically.
    """
    h = record_hash(record)
    existing = db.get(Scholarship, record["id"])
    if existing is not None and existing.content_hash == h and existing.chunks:
        return existing, "unchanged"

    s = existing or Scholarship(id=record["id"])
    for f in _TEXT_FIELDS:
        setattr(s, f, _clean(record.get(f)))
    s.education_levels = record.get("education_levels") or []
    s.states = record.get("states") or ["All India"]
    s.income_limit_inr = record.get("income_limit_inr")
    s.application_deadline = _parse_date(record.get("application_deadline"))
    s.verified_on = _parse_date(record.get("verified_on"))
    s.verification_status = record.get("verification_status") or "unverified"
    s.application_status = record.get("application_status") or "unknown"
    s.is_mock = is_mock
    s.content_hash = h
    if existing is None:
        db.add(s)
    db.flush()

    new_chunks = build_chunks(record, settings.chunk_max_chars)
    old = {c.chunk_index: c for c in s.chunks}
    for idx, ch in enumerate(new_chunks):
        h_text = text_hash(ch.text)
        if idx in old:
            c = old.pop(idx)
            if c.text_hash != h_text:
                c.text, c.section, c.text_hash = ch.text, ch.section, h_text
        else:
            s.chunks.append(ScholarshipChunk(chunk_index=idx, section=ch.section, text=ch.text, text_hash=h_text))
    for c in old.values():
        s.chunks.remove(c)
    db.commit()
    return s, "created" if existing is None else "updated"
