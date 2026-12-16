"""Deadline reminders (in-app only — no email/SMS is sent)."""
from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, joinedload

from backend.models import Reminder
from backend.repositories.scholarship_repository import ScholarshipRepository
from backend.schemas import ReminderCreate, ReminderOut


class ReminderError(ValueError):
    pass


class NotFound(LookupError):
    pass


def _state(reminder_date: date, deadline: date | None, today: date) -> str:
    if deadline and deadline < today:
        return "deadline_passed"
    if reminder_date < today:
        return "overdue"
    if reminder_date == today:
        return "due_today"
    return "upcoming"


def _out(r: Reminder, today: date) -> ReminderOut:
    return ReminderOut(
        id=r.id, scholarship_id=r.scholarship_id, scholarship_name=r.scholarship.name,
        application_url=r.scholarship.application_url, reminder_date=r.reminder_date,
        deadline_date=r.deadline_date, note=r.note, status=r.status,
        state=_state(r.reminder_date, r.deadline_date, today),
        days_until_reminder=(r.reminder_date - today).days,
        days_until_deadline=(r.deadline_date - today).days if r.deadline_date else None,
        created_at=r.created_at,
    )


def list_reminders(db: Session, user_id: str, today: date | None = None) -> list[ReminderOut]:
    today = today or date.today()
    rows = db.scalars(
        select(Reminder).options(joinedload(Reminder.scholarship))
        .where(Reminder.user_id == user_id).order_by(Reminder.reminder_date, Reminder.id)
    )
    return [_out(r, today) for r in rows]


def create_reminder(db: Session, data: ReminderCreate, today: date | None = None) -> ReminderOut:
    today = today or date.today()
    s = ScholarshipRepository(db).get(data.scholarship_id)
    if s is None:
        raise NotFound(f"Scholarship '{data.scholarship_id}' not found.")
    if (data.days_before is None) == (data.custom_date is None):
        raise ReminderError("Choose exactly one: days_before (1, 3 or 7) or custom_date.")

    deadline = s.application_deadline
    if data.days_before is not None:
        if deadline is None:
            raise ReminderError("This scholarship has no verified deadline, so please pick a custom reminder date.")
        reminder_date = deadline - timedelta(days=data.days_before)
    else:
        reminder_date = data.custom_date
    if reminder_date < today:
        raise ReminderError("The reminder date is in the past. Please choose a later date.")
    if deadline and reminder_date > deadline:
        raise ReminderError("The reminder date is after the application deadline.")

    exists = db.scalar(select(Reminder).where(
        Reminder.user_id == data.user_id, Reminder.scholarship_id == s.id, Reminder.reminder_date == reminder_date
    ))
    if exists:
        raise ReminderError("You already have a reminder for this scholarship on that date.")

    r = Reminder(user_id=data.user_id, scholarship_id=s.id, reminder_date=reminder_date,
                 deadline_date=deadline, note=data.note)
    db.add(r)
    db.commit()
    db.refresh(r)
    return _out(r, today)


def delete_reminder(db: Session, user_id: str, reminder_id: int) -> int:
    res = db.execute(delete(Reminder).where(Reminder.user_id == user_id, Reminder.id == reminder_id))
    db.commit()
    return res.rowcount or 0
