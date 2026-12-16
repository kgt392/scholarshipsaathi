"""Deadline reminder endpoints (in-app reminders only)."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas import USER_ID_PATTERN, MessageOut, ReminderCreate, ReminderOut
from backend.services import reminder_service

router = APIRouter(prefix="/api/v1/reminders", tags=["reminders"])


@router.get("", response_model=list[ReminderOut])
def list_reminders(user_id: str = Query(..., pattern=USER_ID_PATTERN), db: Session = Depends(get_db)):
    return reminder_service.list_reminders(db, user_id)


@router.post("", response_model=ReminderOut, status_code=201)
def create_reminder(body: ReminderCreate, db: Session = Depends(get_db)):
    try:
        return reminder_service.create_reminder(db, body)
    except reminder_service.NotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except reminder_service.ReminderError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.delete("/{reminder_id}", response_model=MessageOut)
def delete_reminder(reminder_id: int, user_id: str = Query(..., pattern=USER_ID_PATTERN), db: Session = Depends(get_db)):
    if reminder_service.delete_reminder(db, user_id, reminder_id) == 0:
        raise HTTPException(status_code=404, detail="Reminder not found.")
    return MessageOut(message="Reminder removed.", deleted=1)
