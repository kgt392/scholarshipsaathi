"""Search history endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas import USER_ID_PATTERN, HistoryOut, MessageOut
from backend.services import history_service

router = APIRouter(prefix="/api/v1/history", tags=["history"])


@router.get("", response_model=list[HistoryOut])
def list_history(user_id: str = Query(..., pattern=USER_ID_PATTERN), db: Session = Depends(get_db)):
    return history_service.list_history(db, user_id)


@router.delete("", response_model=MessageOut)
def clear_history(user_id: str = Query(..., pattern=USER_ID_PATTERN), db: Session = Depends(get_db)):
    n = history_service.clear_history(db, user_id)
    return MessageOut(message="Search history cleared.", deleted=n)


@router.delete("/{history_id}", response_model=MessageOut)
def delete_history_entry(history_id: int, user_id: str = Query(..., pattern=USER_ID_PATTERN), db: Session = Depends(get_db)):
    if history_service.delete_entry(db, user_id, history_id) == 0:
        raise HTTPException(status_code=404, detail="History entry not found.")
    return MessageOut(message="Search removed from history.", deleted=1)
