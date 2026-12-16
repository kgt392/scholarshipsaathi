"""Side-by-side comparison of 2–3 scholarships."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas import CompareRequest, CompareResponse
from backend.services import scholarship_service

router = APIRouter(prefix="/api/v1/compare", tags=["compare"])


@router.post("", response_model=CompareResponse)
def compare(body: CompareRequest, db: Session = Depends(get_db)):
    result = scholarship_service.compare(db, body.scholarship_ids)
    if result is None:
        raise HTTPException(status_code=404, detail="One or more scholarships were not found.")
    return result
