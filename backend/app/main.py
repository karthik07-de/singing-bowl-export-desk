"""Singing Bowl Export Desk — FastAPI application entry point.

Run from the backend/ directory:

    uvicorn app.main:app --reload --port 8000

Interactive docs: http://localhost:8000/docs
"""
import logging
import traceback
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import config
from .database import init_db
from .errors import APIError
from .routers import campaign, catalog, database_admin, leads, settings, stats
from .schemas import HealthResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("singing-bowl-api")


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Startup: create directories and initialize the database.

    Tables are created if they do not exist; existing data is never
    deleted on startup, and nothing is sent automatically.
    """
    config.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    config.CREDENTIALS_DIR.mkdir(parents=True, exist_ok=True)
    init_db()
    logger.info("Singing Bowl Export Desk API started (database ready)")
    yield


app = FastAPI(
    title="Singing Bowl Export Desk API",
    description=(
        "Backend API for B2B lead generation and email outreach.\n\n"
        "Workflow: React frontend → FastAPI → SERPAPI (lead search) → SQLite "
        "→ email campaigns → Gmail API.\n\n"
        "Configure integrations through the backend `.env` file and the "
        "`credentials/` directory. See the README for the Gmail OAuth setup."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# CORS — only explicit frontend origins are allowed (never "*").
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(leads.router, prefix="/api/leads", tags=["Leads"])
app.include_router(campaign.router, prefix="/api/campaign", tags=["Campaign"])
app.include_router(catalog.router, prefix="/api/catalog", tags=["Catalog"])
app.include_router(stats.router, prefix="/api/stats", tags=["Statistics"])
app.include_router(settings.router, prefix="/api/settings", tags=["Settings"])
app.include_router(database_admin.router, prefix="/api/database", tags=["Database Admin"])


@app.get(
    "/api/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Confirm the API is running.",
)
def health():
    return {"status": "ok", "service": "Singing Bowl Export Desk API"}


# ---------------------------------------------------------------------------
# Error handling — never leak stack traces or secrets to the frontend.
# ---------------------------------------------------------------------------
@app.exception_handler(APIError)
async def api_error_handler(_: Request, exc: APIError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "message": exc.message, "error": exc.error},
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError):
    first = None
    if exc.errors():
        first = exc.errors()[0]
    error = f"{first.get('loc', [])} {first.get('msg', '')}".strip() if first else "Invalid request"
    return JSONResponse(
        status_code=422,
        content={"success": False, "message": "Validation error", "error": error},
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(_: Request, exc: Exception):
    logger.error("Unhandled exception:\n%s", traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "error": "An unexpected error occurred",
        },
    )
