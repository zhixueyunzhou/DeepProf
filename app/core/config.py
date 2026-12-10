from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str = "DeepProf API"
    app_version: str = "0.3.0"
    database_path: Path = field(
        default_factory=lambda: Path(
            os.getenv(
                "DEEPPROF_DB_PATH",
                str(PROJECT_ROOT / "data" / "deepprof.sqlite3"),
            )
        ).expanduser().resolve()
    )
    cors_origins: tuple[str, ...] = field(
        default_factory=lambda: tuple(
            item.strip()
            for item in os.getenv(
                "DEEPPROF_CORS_ORIGINS",
                "http://localhost:5173,http://127.0.0.1:5173",
            ).split(",")
            if item.strip()
        )
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


def reset_settings() -> None:
    get_settings.cache_clear()
