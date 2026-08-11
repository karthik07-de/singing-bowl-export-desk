"""SERPAPI integration.

Architecture:
    React frontend -> FastAPI -> SERPAPI

The API key lives ONLY in the backend `.env` file (SERPAPI_KEY) and is
never exposed to the frontend. If the key is missing or invalid the
backend returns a clear error instead of pretending the search worked.
"""
import httpx

from .. import config
from ..errors import APIError, ConfigurationError
from ..utils.helpers import country_to_iso


async def search_google(
    keywords: str,
    countries: list[str] | None = None,
    limit: int = 5,
) -> list[dict]:
    """Run a Google search via SERPAPI and return the organic results.

    Raises:
        ConfigurationError: SERPAPI_KEY is not configured.
        APIError:          invalid key, timeout, rate limit, or upstream failure.
    """
    if not config.SERPAPI_KEY:
        raise ConfigurationError(
            "SERPAPI is not configured. Set SERPAPI_KEY in the backend .env file.",
            "SERPAPI_KEY missing",
        )

    params = {
        "engine": "google",
        "q": keywords,
        "api_key": config.SERPAPI_KEY,
        "num": min(max(int(limit or 5), 1), 20),
    }

    # Respect the requested countries via SERPAPI's `gl` (country) parameter.
    for country in countries or []:
        iso = country_to_iso(country)
        if iso:
            params["gl"] = iso
            break

    try:
        async with httpx.AsyncClient(timeout=config.SERPAPI_TIMEOUT_SECONDS) as client:
            response = await client.get(config.SERPAPI_URL, params=params)
    except httpx.TimeoutException:
        raise APIError(502, "Unable to search for leads", "SERPAPI request timed out")
    except httpx.RequestError as exc:
        raise APIError(
            502,
            "Unable to search for leads",
            f"SERPAPI connection failed ({exc.__class__.__name__})",
        )

    # Distinct error mapping for common failure modes.
    if response.status_code == 401:
        raise APIError(502, "Unable to search for leads", "Invalid SERPAPI key")
    if response.status_code == 403:
        raise APIError(502, "Unable to search for leads", "SERPAPI access forbidden")
    if response.status_code == 429:
        raise APIError(
            429,
            "Unable to search for leads",
            "SERPAPI rate limit exceeded. Try again later.",
        )

    try:
        data = response.json()
    except ValueError:
        raise APIError(502, "Unable to search for leads", "SERPAPI returned an invalid response")

    if not response.is_success:
        raise APIError(
            502,
            "Unable to search for leads",
            f"SERPAPI request failed with status {response.status_code}",
        )

    # SERPAPI reports API-level errors inside a 200 JSON body too.
    if isinstance(data, dict) and data.get("error"):
        raise APIError(502, "Unable to search for leads", str(data["error"]))

    organic = data.get("organic_results") if isinstance(data, dict) else None
    return organic or []
