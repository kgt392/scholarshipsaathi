"""Search history (stored in the backend database, keyed by an anonymous session id)."""
from __future__ import annotations

import json

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.models import SearchHistory
from backend.schemas import HistoryOut

MAX_HISTORY_RETURNED = 100


def record_search(db: Session, user_id: str, query: str, language: str, filters: dict, result_count: int, mode: str) -> None:
    db.add(SearchHistory(
        user_id=user_id, query=query, language=language,
        filters_json=json.dumps(filters, ensure_ascii=False, default=str),
        result_count=result_count, search_mode=mode,
    ))
    db.commit()


def list_history(db: Session, user_id: str) -> list[HistoryOut]:
    rows = db.scalars(
        select(SearchHistory).where(SearchHistory.user_id == user_id)
        .order_by(SearchHistory.created_at.desc(), SearchHistory.id.desc()).limit(MAX_HISTORY_RETURNED)
    )
    return [
        HistoryOut(id=r.id, query=r.query, language=r.language, filters=json.loads(r.filters_json or "{}"),
                   result_count=r.result_count, search_mode=r.search_mode, created_at=r.created_at)
        for r in rows
    ]


def clear_history(db: Session, user_id: str) -> int:
    res = db.execute(delete(SearchHistory).where(SearchHistory.user_id == user_id))
    db.commit()
    return res.rowcount or 0


def delete_entry(db: Session, user_id: str, history_id: int) -> int:
    res = db.execute(delete(SearchHistory).where(SearchHistory.user_id == user_id, SearchHistory.id == history_id))
    db.commit()
    return res.rowcount or 0
