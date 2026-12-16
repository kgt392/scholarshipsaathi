"""Database access for scholarships, chunks and embeddings."""
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models import ChunkEmbedding, Scholarship, ScholarshipChunk
from backend.schemas import SearchFilters

ALL_INDIA = "All India"


def matches_filters(s: Scholarship, f: SearchFilters | None) -> bool:
    if f is None:
        return True
    if f.state:
        states = s.states
        if f.state == ALL_INDIA:
            if ALL_INDIA not in states:
                return False
        elif f.state not in states and ALL_INDIA not in states:
            return False
    if f.education_level and f.education_level not in s.education_levels:
        return False
    if f.category and (s.category or "").lower() != f.category.lower():
        return False
    # Income: exclude only when the scheme states a numeric ceiling below the student's income.
    if f.max_family_income_inr is not None and s.income_limit_inr is not None:
        if f.max_family_income_inr > s.income_limit_inr:
            return False
    if f.verified_only and s.verification_status != "verified":
        return False
    if f.open_only and s.application_status != "open":
        return False
    return True


class ScholarshipRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, scholarship_id: str) -> Scholarship | None:
        return self.db.get(Scholarship, scholarship_id)

    def get_many(self, ids: list[str]) -> list[Scholarship]:
        rows = {s.id: s for s in self.db.scalars(select(Scholarship).where(Scholarship.id.in_(ids)))}
        return [rows[i] for i in ids if i in rows]

    def all(self, include_mock: bool = True) -> list[Scholarship]:
        stmt = select(Scholarship).order_by(Scholarship.name)
        if not include_mock:
            stmt = stmt.where(Scholarship.is_mock.is_(False))
        return list(self.db.scalars(stmt))

    def filtered(self, filters: SearchFilters | None, keyword: str | None = None, include_mock: bool = True) -> list[Scholarship]:
        rows = [s for s in self.all(include_mock) if matches_filters(s, filters)]
        if keyword:
            kw = keyword.lower()
            rows = [
                s for s in rows
                if kw in s.name.lower()
                or kw in (s.description or "").lower()
                or kw in (s.sponsoring_authority or "").lower()
                or kw in (s.eligibility or "").lower()
            ]
        return rows

    def count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(Scholarship)) or 0

    # --- chunks & embeddings ----------------------------------------------------------
    def chunk_count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(ScholarshipChunk)) or 0

    def embedded_chunk_count(self, model_id: str) -> int:
        stmt = (
            select(func.count())
            .select_from(ChunkEmbedding)
            .join(ScholarshipChunk, ChunkEmbedding.chunk_id == ScholarshipChunk.id)
            .where(ChunkEmbedding.model_id == model_id)
            .where(ChunkEmbedding.source_text_hash == ScholarshipChunk.text_hash)
        )
        return self.db.scalar(stmt) or 0

    def chunks_with_embeddings(self, model_id: str) -> list[tuple[ScholarshipChunk, ChunkEmbedding]]:
        """Only vectors from *this* model whose source text is unchanged (stale vectors are skipped)."""
        stmt = (
            select(ScholarshipChunk, ChunkEmbedding)
            .join(ChunkEmbedding, ChunkEmbedding.chunk_id == ScholarshipChunk.id)
            .where(ChunkEmbedding.model_id == model_id)
            .where(ChunkEmbedding.source_text_hash == ScholarshipChunk.text_hash)
        )
        return [(c, e) for c, e in self.db.execute(stmt).all()]

    def embedding_signature(self, model_id: str) -> tuple[int, int]:
        """Cheap (count, newest id) of fresh vectors for *model_id*; changes whenever vectors are added,
        replaced (re-embedding inserts new rows) or go stale. Used to validate the in-memory index."""
        stmt = (
            select(func.count(ChunkEmbedding.id), func.coalesce(func.max(ChunkEmbedding.id), 0))
            .join(ScholarshipChunk, ChunkEmbedding.chunk_id == ScholarshipChunk.id)
            .where(ChunkEmbedding.model_id == model_id)
            .where(ChunkEmbedding.source_text_hash == ScholarshipChunk.text_hash)
        )
        count, newest = self.db.execute(stmt).one()
        return int(count), int(newest)

    def all_chunks(self) -> list[ScholarshipChunk]:
        return list(self.db.scalars(select(ScholarshipChunk).order_by(ScholarshipChunk.scholarship_id, ScholarshipChunk.chunk_index)))

    def chunks_missing_embeddings(self, model_id: str) -> list[ScholarshipChunk]:
        fresh = (
            select(ChunkEmbedding.chunk_id)
            .join(ScholarshipChunk, ChunkEmbedding.chunk_id == ScholarshipChunk.id)
            .where(ChunkEmbedding.model_id == model_id)
            .where(ChunkEmbedding.source_text_hash == ScholarshipChunk.text_hash)
        )
        return list(self.db.scalars(select(ScholarshipChunk).where(ScholarshipChunk.id.not_in(fresh))))
