"""Database access for bookmarks."""
from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, joinedload

from backend.models import Bookmark


class BookmarkRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_for_user(self, user_id: str) -> list[Bookmark]:
        stmt = (
            select(Bookmark)
            .options(joinedload(Bookmark.scholarship))
            .where(Bookmark.user_id == user_id)
            .order_by(Bookmark.created_at.desc())
        )
        return list(self.db.scalars(stmt))

    def find(self, user_id: str, scholarship_id: str) -> Bookmark | None:
        return self.db.scalar(
            select(Bookmark).where(Bookmark.user_id == user_id, Bookmark.scholarship_id == scholarship_id)
        )

    def add(self, user_id: str, scholarship_id: str) -> Bookmark:
        bm = Bookmark(user_id=user_id, scholarship_id=scholarship_id)
        self.db.add(bm)
        self.db.commit()
        self.db.refresh(bm)
        return bm

    def remove(self, user_id: str, scholarship_id: str) -> int:
        res = self.db.execute(
            delete(Bookmark).where(Bookmark.user_id == user_id, Bookmark.scholarship_id == scholarship_id)
        )
        self.db.commit()
        return res.rowcount or 0
