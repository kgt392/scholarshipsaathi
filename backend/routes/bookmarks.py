"""Bookmark endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas import USER_ID_PATTERN, BookmarkCreate, BookmarkOut, MessageOut
from backend.services import bookmark_service

router = APIRouter(prefix="/api/v1/bookmarks", tags=["bookmarks"])


@router.get("", response_model=list[BookmarkOut])
def list_bookmarks(user_id: str = Query(..., pattern=USER_ID_PATTERN), db: Session = Depends(get_db)):
    return bookmark_service.list_bookmarks(db, user_id)


@router.post("", response_model=BookmarkOut, status_code=201)
def add_bookmark(body: BookmarkCreate, response: Response, db: Session = Depends(get_db)):
    try:
        bm, created = bookmark_service.add_bookmark(db, body.user_id, body.scholarship_id)
    except bookmark_service.NotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    if not created:
        response.status_code = 200
    return bm


@router.delete("/{scholarship_id}", response_model=MessageOut)
def remove_bookmark(scholarship_id: str, user_id: str = Query(..., pattern=USER_ID_PATTERN), db: Session = Depends(get_db)):
    n = bookmark_service.remove_bookmark(db, user_id, scholarship_id)
    if n == 0:
        raise HTTPException(status_code=404, detail="Bookmark not found.")
    return MessageOut(message="Removed from saved scholarships.", deleted=n)
