"""SQLAlchemy ORM models."""
from __future__ import annotations

import json
from datetime import date, datetime, timezone

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Scholarship(Base):
    __tablename__ = "scholarships"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)  # stable slug, e.g. "csss-college-university"
    name: Mapped[str] = mapped_column(String(300), nullable=False, unique=True)
    sponsoring_authority: Mapped[str | None] = mapped_column(String(300))
    description: Mapped[str | None] = mapped_column(Text)
    eligibility: Mapped[str | None] = mapped_column(Text)
    education_levels_json: Mapped[str] = mapped_column(Text, default="[]")  # ["Undergraduate", ...]
    category: Mapped[str | None] = mapped_column(String(80), index=True)
    states_json: Mapped[str] = mapped_column(Text, default='["All India"]')
    benefits: Mapped[str | None] = mapped_column(Text)
    income_criteria: Mapped[str | None] = mapped_column(Text)
    income_limit_inr: Mapped[int | None] = mapped_column(Integer)  # only when officially stated as a number
    required_documents: Mapped[str | None] = mapped_column(Text)
    application_process: Mapped[str | None] = mapped_column(Text)
    application_deadline: Mapped[date | None] = mapped_column(Date, index=True)
    deadline_note: Mapped[str | None] = mapped_column(Text)
    application_url: Mapped[str | None] = mapped_column(String(500))
    source_url: Mapped[str] = mapped_column(String(500), nullable=False)
    source_title: Mapped[str | None] = mapped_column(String(300))
    source_excerpt: Mapped[str | None] = mapped_column(Text)
    verified_on: Mapped[date | None] = mapped_column(Date)
    verification_status: Mapped[str] = mapped_column(String(20), default="unverified", index=True)
    application_status: Mapped[str] = mapped_column(String(20), default="unknown")  # open | closed | unknown
    is_mock: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    content_hash: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    chunks: Mapped[list["ScholarshipChunk"]] = relationship(
        back_populates="scholarship", cascade="all, delete-orphan", order_by="ScholarshipChunk.chunk_index"
    )

    @property
    def education_levels(self) -> list[str]:
        return json.loads(self.education_levels_json or "[]")

    @education_levels.setter
    def education_levels(self, value: list[str]) -> None:
        self.education_levels_json = json.dumps(list(value or []), ensure_ascii=False)

    @property
    def states(self) -> list[str]:
        return json.loads(self.states_json or "[]")

    @states.setter
    def states(self, value: list[str]) -> None:
        self.states_json = json.dumps(list(value or []), ensure_ascii=False)


class ScholarshipChunk(Base):
    __tablename__ = "scholarship_chunks"
    __table_args__ = (UniqueConstraint("scholarship_id", "chunk_index", name="uq_chunk_position"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scholarship_id: Mapped[str] = mapped_column(
        ForeignKey("scholarships.id", ondelete="CASCADE"), nullable=False, index=True
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    section: Mapped[str] = mapped_column(String(40), default="overview")  # overview | eligibility | benefits | process
    text: Mapped[str] = mapped_column(Text, nullable=False)
    text_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    scholarship: Mapped[Scholarship] = relationship(back_populates="chunks")
    embeddings: Mapped[list["ChunkEmbedding"]] = relationship(back_populates="chunk", cascade="all, delete-orphan")


class ChunkEmbedding(Base):
    """One vector for one chunk from one model. Dimensions are taken from the model's actual response."""

    __tablename__ = "chunk_embeddings"
    __table_args__ = (
        UniqueConstraint("chunk_id", "model_id", name="uq_chunk_model"),
        Index("ix_embedding_model", "model_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    chunk_id: Mapped[int] = mapped_column(ForeignKey("scholarship_chunks.id", ondelete="CASCADE"), nullable=False)
    model_id: Mapped[str] = mapped_column(String(120), nullable=False)
    dimensions: Mapped[int] = mapped_column(Integer, nullable=False)
    vector_json: Mapped[str] = mapped_column(Text, nullable=False)
    source_text_hash: Mapped[str] = mapped_column(String(64), nullable=False)  # detects stale vectors
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    chunk: Mapped[ScholarshipChunk] = relationship(back_populates="embeddings")


class Bookmark(Base):
    __tablename__ = "bookmarks"
    __table_args__ = (UniqueConstraint("user_id", "scholarship_id", name="uq_bookmark"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    scholarship_id: Mapped[str] = mapped_column(ForeignKey("scholarships.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    scholarship: Mapped[Scholarship] = relationship()


class SearchHistory(Base):
    __tablename__ = "search_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    query: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(20), default="auto")
    filters_json: Mapped[str] = mapped_column(Text, default="{}")
    result_count: Mapped[int] = mapped_column(Integer, default=0)
    search_mode: Mapped[str] = mapped_column(String(20), default="param2")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class Reminder(Base):
    __tablename__ = "reminders"
    __table_args__ = (UniqueConstraint("user_id", "scholarship_id", "reminder_date", name="uq_reminder"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    scholarship_id: Mapped[str] = mapped_column(ForeignKey("scholarships.id", ondelete="CASCADE"), nullable=False)
    reminder_date: Mapped[date] = mapped_column(Date, nullable=False)
    deadline_date: Mapped[date | None] = mapped_column(Date)
    note: Mapped[str | None] = mapped_column(String(300))
    status: Mapped[str] = mapped_column(String(20), default="scheduled")  # scheduled | dismissed
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    scholarship: Mapped[Scholarship] = relationship()
