"""Bookmark business logic."""
from __future__ import annotations

from sqlalchemy.orm import Session

from backend.repositories.bookmark_repository import BookmarkRepository
from backend.repositories.scholarship_repository import ScholarshipRepository
from backend.schemas import BookmarkOut
from backend.services.scholarship_service import to_summary


class NotFound(LookupError):
    pass


def _out(bm) -> BookmarkOut:
    return BookmarkOut(id=bm.id, scholarship_id=bm.scholarship_id, created_at=bm.created_at,
                       scholarship=to_summary(bm.scholarship))


def list_bookmarks(db: Session, user_id: str) -> list[BookmarkOut]:
    return [_out(b) for b in BookmarkRepository(db).list_for_user(user_id)]


def add_bookmark(db: Session, user_id: str, scholarship_id: str) -> tuple[BookmarkOut, bool]:
    """Idempotent. Returns (bookmark, created)."""
    if ScholarshipRepository(db).get(scholarship_id) is None:
        raise NotFound(f"Scholarship '{scholarship_id}' not found.")
    repo = BookmarkRepository(db)
    existing = repo.find(user_id, scholarship_id)
    if existing:
        return _out(existing), False
    return _out(repo.add(user_id, scholarship_id)), True


def remove_bookmark(db: Session, user_id: str, scholarship_id: str) -> int:
    return BookmarkRepository(db).remove(user_id, scholarship_id)
