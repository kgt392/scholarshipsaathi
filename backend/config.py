"""Application configuration, read from environment variables (and an optional .env file).

Nothing secret is ever hard-coded here. See .env.example for every supported variable.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # python-dotenv is optional at runtime
    load_dotenv = None

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if load_dotenv is not None:
    load_dotenv(PROJECT_ROOT / ".env")


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _env_int(name: str, default: int) -> int:
    try:
        return int(_env(name, str(default)))
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(_env(name, str(default)))
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    # "development" allows the clearly-labelled mock provider; "competition" forbids it.
    app_mode: str = field(default_factory=lambda: _env("APP_MODE", "development").lower())

    # Which embedding provider to use: "param2" (the only real model), "mock" (dev only), or "none".
    embedding_provider: str = field(default_factory=lambda: _env("EMBEDDING_PROVIDER", "param2").lower())

    # --- BharatGen Param 2 Embedding (fill in from the OFFICIAL documentation only) ---
    param2_api_url: str = field(default_factory=lambda: _env("PARAM2_API_URL"))
    param2_api_key: str = field(default_factory=lambda: _env("PARAM2_API_KEY"))
    param2_model: str = field(default_factory=lambda: _env("PARAM2_MODEL"))
    param2_timeout_seconds: float = field(default_factory=lambda: _env_float("PARAM2_TIMEOUT_SECONDS", 30.0))
    param2_max_retries: int = field(default_factory=lambda: _env_int("PARAM2_MAX_RETRIES", 3))
    param2_batch_size: int = field(default_factory=lambda: _env_int("PARAM2_BATCH_SIZE", 16))
    # From the official model card: queries get this instruction, documents get none.
    param2_query_instruction: str = field(
        default_factory=lambda: _env("PARAM2_QUERY_INSTRUCTION", "Retrieve text based on user query."))
    # Optional Matryoshka truncation (1024 / 512 / 256). 0 = model default (2048).
    param2_dimensions: int = field(default_factory=lambda: _env_int("PARAM2_DIMENSIONS", 0))

    # --- Storage ---
    database_url: str = field(
        default_factory=lambda: _env("DATABASE_URL", f"sqlite:///{(PROJECT_ROOT / 'data' / 'scholarshipsaathi.db').as_posix()}")
    )

    # --- Search tuning ---
    # Results below this cosine similarity are hidden. Calibrate once real Param 2 vectors exist
    # (run evaluation/run_evaluation.py and pick the threshold that keeps no-result queries empty).
    search_min_score: float = field(default_factory=lambda: _env_float("SEARCH_MIN_SCORE", 0.55))
    search_default_top_k: int = field(default_factory=lambda: _env_int("SEARCH_DEFAULT_TOP_K", 10))
    search_max_top_k: int = 50
    max_query_length: int = 500
    chunk_max_chars: int = field(default_factory=lambda: _env_int("CHUNK_MAX_CHARS", 900))

    # --- Frontend / CORS ---
    cors_origins: tuple[str, ...] = field(
        default_factory=lambda: tuple(
            o.strip()
            for o in _env("CORS_ORIGINS", "http://localhost:8501,http://127.0.0.1:8501").split(",")
            if o.strip()
        )
    )

    @property
    def is_competition(self) -> bool:
        return self.app_mode == "competition"


settings = Settings()
