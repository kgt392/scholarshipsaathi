"""Semantic search endpoint (the only route that triggers a model call)."""
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas import SearchRequest, SearchResponse, SearchStatus
from backend.services import search_service
from backend.services.embedding_service import (
    EmbeddingAuthError,
    EmbeddingError,
    EmbeddingNotConfigured,
    EmbeddingRateLimited,
    EmbeddingTimeout,
)

router = APIRouter(prefix="/api/v1/search", tags=["search"])
log = logging.getLogger("scholarshipsaathi.search")


@router.get("/status", response_model=SearchStatus)
def search_status(db: Session = Depends(get_db)):
    return search_service.status(db)


@router.post("", response_model=SearchResponse)
def search(req: SearchRequest, db: Session = Depends(get_db)):
    try:
        return search_service.search(db, req)
    except (search_service.SearchUnavailable, EmbeddingNotConfigured) as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except EmbeddingRateLimited as exc:
        raise HTTPException(status_code=429, detail=str(exc))
    except EmbeddingTimeout as exc:
        raise HTTPException(status_code=504, detail=str(exc))
    except EmbeddingAuthError as exc:
        log.error("Param 2 auth failure: %s", exc)
        raise HTTPException(status_code=502, detail="The search service could not authenticate with Param 2.")
    except EmbeddingError as exc:
        log.exception("Embedding failure")
        raise HTTPException(status_code=502, detail=f"Search service error: {exc}")
