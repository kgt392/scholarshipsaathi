"""ScholarshipSaathi FastAPI application."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.database import init_db
from backend.routes import bookmarks, comparison, history, reminders, scholarships, search
from backend.services.embedding_service import get_embedding_provider

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("scholarshipsaathi")

@asynccontextmanager
async def lifespan(_app: FastAPI):
    _startup()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="ScholarshipSaathi API",
    version="1.0.0",
    description="Multilingual scholarship discovery. The only AI model used is BharatGen Param 2 Embedding.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)

for r in (scholarships, search, bookmarks, comparison, reminders, history):
    app.include_router(r.router)


def _startup() -> None:
    init_db()
    provider = get_embedding_provider()
    if provider is None:
        log.warning("Semantic search UNAVAILABLE: Param 2 not configured (EMBEDDING_PROVIDER=%s, APP_MODE=%s).",
                    settings.embedding_provider, settings.app_mode)
    elif provider.is_mock:
        log.warning("DEVELOPMENT MOCK embedding provider active — NOT real semantic search.")
    else:
        log.info("Semantic search active with %s", provider.model_id)
        from backend.database import SessionLocal
        from backend.services.search_service import warm_up
        with SessionLocal() as db:
            log.info("Search index warmed up: %d passages in memory.", warm_up(db))


@app.get("/health", tags=["health"])
def health():
    provider = get_embedding_provider()
    return {
        "status": "ok",
        "app_mode": settings.app_mode,
        "search_mode": "unavailable" if provider is None else ("mock" if provider.is_mock else "param2"),
    }
