from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    cors_origins: str = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    aviationstack_access_key: str = os.getenv("AVIATIONSTACK_ACCESS_KEY", "")
    flightlabs_access_key: str = os.getenv("FLIGHTLABS_ACCESS_KEY", "")
    rapidapi_key: str = os.getenv("RAPIDAPI_KEY", "")


settings = Settings()
