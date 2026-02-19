from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class AppConfig:
    env: str = "development"
    log_level: str = "INFO"
    db_path: str = "data/governance.db"
    require_boundary: bool = True
    allowed_boundaries: tuple[str, ...] = ("read-only", "safe-write")


def _parse_bool(value: Optional[str], default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def load_config() -> AppConfig:
    allowed = os.getenv("APP_ALLOWED_BOUNDARIES", "read-only,safe-write")
    allowed_boundaries = tuple(p.strip() for p in allowed.split(",") if p.strip())
    return AppConfig(
        env=os.getenv("APP_ENV", "development"),
        log_level=os.getenv("APP_LOG_LEVEL", "INFO"),
        db_path=os.getenv("APP_DB_PATH", "data/governance.db"),
        require_boundary=_parse_bool(os.getenv("APP_REQUIRE_BOUNDARY"), True),
        allowed_boundaries=allowed_boundaries or ("read-only",),
    )
