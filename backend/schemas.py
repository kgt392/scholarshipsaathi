"""Pydantic request/response schemas."""
from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

EDUCATION_LEVELS = ("School", "Undergraduate", "Postgraduate", "PhD", "Diploma", "Other")
# Param 2 Embedding covers all 22 scheduled Indian languages plus English.
LANGUAGES = ("auto", 'english', 'hindi', 'marathi', 'bengali', 'tamil', 'telugu', 'gujarati', 'kannada', 'malayalam', 'punjabi', 'odia', 'urdu', 'assamese', 'bodo', 'dogri', 'kashmiri', 'konkani', 'maithili', 'manipuri', 'nepali', 'sanskrit', 'santali', 'sindhi')
USER_ID_PATTERN = r"^[A-Za-z0-9_-]{8,64}$"


# ---------------------------------------------------------------- scholarships
class ScholarshipSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    sponsoring_authority: str | None = None
    description: str | None = None
    education_levels: list[str] = []
    category: str | None = None
    states: list[str] = []
    benefits: str | None = None
    eligibility: str | None = None
    income_criteria: str | None = None
    application_deadline: date | None = None
    deadline_note: str | None = None
    application_url: str | None = None
    source_url: str
    verified_on: date | None = None
    verification_status: str
    application_status: str
    is_mock: bool = False
    # Derived by rules from the stored official text (never translated by a model):
    name_en: str | None = None
    name_local: str | None = None
    summaries: dict[str, str] = {}  # e.g. {"english": ..., "marathi": ...}


class ScholarshipDetail(ScholarshipSummary):
    income_limit_inr: int | None = None
    required_documents: str | None = None
    application_process: str | None = None
    source_title: str | None = None
    source_excerpt: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ScholarshipPage(BaseModel):
    items: list[ScholarshipSummary]
    total: int
    page: int
    page_size: int


class FacetsOut(BaseModel):
    states: list[str]
    education_levels: list[str]
    categories: list[str]
    total_scholarships: int
    verified_scholarships: int
    states_covered: int
    with_deadline: int


# ---------------------------------------------------------------- search
class SearchFilters(BaseModel):
    state: str | None = Field(default=None, max_length=60)
    education_level: str | None = Field(default=None, max_length=30)
    category: str | None = Field(default=None, max_length=80)
    max_family_income_inr: int | None = Field(default=None, ge=0, le=100_000_000)
    verified_only: bool = False
    open_only: bool = False

    @field_validator("state", "education_level", "category")
    @classmethod
    def _blank_to_none(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        return None if not v or v.lower() in {"all", "any"} else v


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=500)
    language: str = Field(default="auto")
    filters: SearchFilters = Field(default_factory=SearchFilters)
    top_k: int = Field(default=10, ge=1, le=50)
    user_id: str | None = Field(default=None, pattern=USER_ID_PATTERN)

    @field_validator("query")
    @classmethod
    def _strip_query(cls, v: str) -> str:
        v = " ".join(v.split())
        if len(v) < 2:
            raise ValueError("Query must contain at least 2 non-space characters.")
        return v

    @field_validator("language")
    @classmethod
    def _check_lang(cls, v: str) -> str:
        v = (v or "auto").strip().lower()
        if v not in LANGUAGES:
            raise ValueError(f"Unsupported language '{v}'. Choose one of: {', '.join(LANGUAGES)}")
        return v


class MatchedPassage(BaseModel):
    section: str
    text: str
    score: float
    language: str = "english"  # language the passage is written in (from the dataset, not a model)


class SearchResult(BaseModel):
    scholarship: ScholarshipSummary
    score: float
    passages: list[MatchedPassage]


class SearchResponse(BaseModel):
    query: str
    language: str
    detected_language: str = "english"  # rule-based script check of the query (no model)
    mode: Literal["param2", "mock"]
    model_id: str
    is_mock: bool
    results: list[SearchResult]
    total_candidates: int
    min_score: float
    notice: str | None = None


class SearchStatus(BaseModel):
    mode: Literal["param2", "mock", "unavailable"]
    app_mode: str
    provider_configured: bool
    model_id: str | None
    embedded_chunks: int
    total_chunks: int
    message: str


# ---------------------------------------------------------------- bookmarks
class BookmarkCreate(BaseModel):
    user_id: str = Field(..., pattern=USER_ID_PATTERN)
    scholarship_id: str = Field(..., min_length=1, max_length=80)


class BookmarkOut(BaseModel):
    id: int
    scholarship_id: str
    created_at: datetime
    scholarship: ScholarshipSummary


# ---------------------------------------------------------------- compare
class CompareRequest(BaseModel):
    scholarship_ids: list[str] = Field(..., min_length=2, max_length=3)

    @field_validator("scholarship_ids")
    @classmethod
    def _unique(cls, v: list[str]) -> list[str]:
        if len(set(v)) != len(v):
            raise ValueError("Scholarship IDs must be unique.")
        return v


class CompareRow(BaseModel):
    field: str
    label: str
    values: list[str | None]
    differs: bool


class CompareResponse(BaseModel):
    scholarships: list[ScholarshipDetail]
    rows: list[CompareRow]


# ---------------------------------------------------------------- reminders
class ReminderCreate(BaseModel):
    user_id: str = Field(..., pattern=USER_ID_PATTERN)
    scholarship_id: str = Field(..., min_length=1, max_length=80)
    days_before: Literal[1, 3, 7] | None = None
    custom_date: date | None = None
    note: str | None = Field(default=None, max_length=300)


class ReminderOut(BaseModel):
    id: int
    scholarship_id: str
    scholarship_name: str
    application_url: str | None
    reminder_date: date
    deadline_date: date | None
    note: str | None
    status: str
    state: Literal["upcoming", "due_today", "overdue", "deadline_passed"]
    days_until_reminder: int
    days_until_deadline: int | None
    created_at: datetime


# ---------------------------------------------------------------- history
class HistoryOut(BaseModel):
    id: int
    query: str
    language: str
    filters: dict
    result_count: int
    search_mode: str
    created_at: datetime


class MessageOut(BaseModel):
    message: str
    deleted: int | None = None
