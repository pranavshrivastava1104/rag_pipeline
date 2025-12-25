from __future__ import annotations

import os


class Config:
    """Flask configuration.

    Environment variables:
      - FLASK_SECRET_KEY
      - BACKEND_BASE_URL (e.g. http://localhost:8000)
      - BACKEND_TIMEOUT (seconds)
    """

    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-me")

    # FastAPI backend base URL (no trailing slash)
    BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://localhost:8000").rstrip("/")

    # HTTP request timeout to backend (seconds)
    BACKEND_TIMEOUT = float(os.getenv("BACKEND_TIMEOUT", "30"))
