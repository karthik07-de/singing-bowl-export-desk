"""Settings / connection status.

Only booleans and provider names are returned — never API keys, OAuth
client secrets, access tokens, or refresh tokens.
"""
from fastapi import APIRouter

from .. import config, schemas

router = APIRouter()


@router.get(
    "/status",
    response_model=schemas.SettingsStatusResponse,
    summary="Get integration connection status",
    description=(
        "Report whether SERPAPI and Gmail are configured. No secrets are "
        "ever included in the response."
    ),
)
def get_status():
    serpapi_connected = bool(
        config.SERPAPI_KEY and config.SERPAPI_KEY not in ("your_serpapi_key_here",)
    )
    gmail_connected = bool(
        config.GMAIL_SENDER_EMAIL
        and config.GMAIL_CREDENTIALS_FILE.exists()
        and config.GMAIL_TOKEN_FILE.exists()
    )

    return {
        "search_api": {"provider": "SERPAPI", "connected": serpapi_connected},
        "email": {"provider": "Gmail", "connected": gmail_connected},
    }
