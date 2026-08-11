"""Application configuration loaded from environment variables.

All secrets are read from the backend `.env` file (or the process
environment) — nothing is hardcoded. The file is loaded once at import
time; `load_dotenv` never overrides variables that are already set in the
process environment, so tests can inject their own values.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")


def _get(name: str, default: str = "") -> str:
    value = os.getenv(name)
    return value.strip() if value else default


# ---------------------------------------------------------------------------
# Secrets & integrations
# ---------------------------------------------------------------------------
SERPAPI_KEY = _get("SERPAPI_KEY")
GMAIL_SENDER_EMAIL = _get("GMAIL_SENDER_EMAIL")

# Values injected into email templates.
WHATSAPP_NUMBER = _get("WHATSAPP_NUMBER")
UNSUBSCRIBE_URL = _get("UNSUBSCRIBE_URL")

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
DATABASE_URL = _get("DATABASE_URL", "sqlite:///./singing_bowl.db")

# ---------------------------------------------------------------------------
# Frontend (CORS) — comma-separated list of allowed origins.
# Never "*" for production: only explicit frontend URLs are allowed.
# ---------------------------------------------------------------------------
FRONTEND_URL = _get("FRONTEND_URL", "http://localhost:5173,http://localhost:3000")
CORS_ORIGINS = [origin.strip() for origin in FRONTEND_URL.split(",") if origin.strip()]

# ---------------------------------------------------------------------------
# Paths & upload limits
# ---------------------------------------------------------------------------
# Overridable so tests (or deployments) can point uploads elsewhere.
UPLOADS_DIR = Path(_get("UPLOADS_DIR", str(BACKEND_DIR / "uploads")))
CREDENTIALS_DIR = BACKEND_DIR / "credentials"
GMAIL_CREDENTIALS_FILE = CREDENTIALS_DIR / "credentials.json"
GMAIL_TOKEN_FILE = CREDENTIALS_DIR / "token.json"

SERPAPI_URL = "https://serpapi.com/search.json"
SERPAPI_TIMEOUT_SECONDS = 15
MAX_UPLOAD_MB = 20
