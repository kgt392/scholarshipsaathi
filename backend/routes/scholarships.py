"""Scholarship listing / detail endpoints (plain database browsing — no model calls)."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.repositories.scholarship_repository import ScholarshipRepository
from backend.schemas import FacetsOut, ScholarshipDetail, ScholarshipPage, SearchFilters
from backend.services import scholarship_service

router = APIRouter(prefix="/api/v1/scholarships", tags=["scholarships"])


@router.get("", response_model=ScholarshipPage)
def list_scholarships(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    state: str | None = Query(None, max_length=60),
    education_level: str | None = Query(None, max_length=30),
    category: str | None = Query(None, max_length=80),
    max_family_income_inr: int | None = Query(None, ge=0, le=100_000_000),
    verified_only: bool = False,
    open_only: bool = False,
    q: str | None = Query(None, max_length=100, description="Simple keyword filter on name/description (not AI)"),
    db: Session = Depends(get_db),
):
    filters = SearchFilters(state=state, education_level=education_level, category=category,
                            max_family_income_inr=max_family_income_inr, verified_only=verified_only, open_only=open_only)
    return scholarship_service.list_scholarships(db, filters, (q or "").strip() or None, page, page_size)


@router.get("/facets", response_model=FacetsOut)
def get_facets(db: Session = Depends(get_db)):
    return scholarship_service.facets(db)


@router.get("/{scholarship_id}", response_model=ScholarshipDetail)
def get_scholarship(scholarship_id: str, db: Session = Depends(get_db)):
    s = ScholarshipRepository(db).get(scholarship_id)
    if s is None:
        raise HTTPException(status_code=404, detail=f"Scholarship '{scholarship_id}' not found.")
    return scholarship_service.to_detail(s)
