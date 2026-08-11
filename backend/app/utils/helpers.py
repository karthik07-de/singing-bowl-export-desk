"""Small shared helpers used across the application."""
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path


def utcnow() -> datetime:
    """Naive UTC timestamp (safe for SQLite DateTime columns)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def safe_storage_filename(original: str) -> str:
    """Generate a random, safe filename for stored uploads.

    Never trusts the client-provided name for the on-disk path.
    """
    suffix = Path(original or "").suffix.lower()
    if suffix != ".pdf":
        suffix = ".pdf"
    return f"{uuid.uuid4().hex}{suffix}"


# Common country names -> ISO 3166-1 alpha-2 codes for SERPAPI's `gl` param.
_COUNTRY_ISO = {
    "usa": "us",
    "united states": "us",
    "america": "us",
    "uk": "gb",
    "united kingdom": "gb",
    "britain": "gb",
    "england": "gb",
    "india": "in",
    "nepal": "np",
    "spain": "es",
    "germany": "de",
    "france": "fr",
    "italy": "it",
    "canada": "ca",
    "australia": "au",
    "japan": "jp",
    "china": "cn",
    "netherlands": "nl",
    "switzerland": "ch",
    "austria": "at",
}


def country_to_iso(country: str) -> str | None:
    """Map a country name to a two-letter ISO code, or None if unknown."""
    code = (country or "").strip().lower()
    if not code:
        return None
    if code in _COUNTRY_ISO:
        return _COUNTRY_ISO[code]
    if re.fullmatch(r"[a-z]{2}", code):
        return code
    return None


def extract_domain(url: str) -> str:
    """Return the registrable-looking hostname from a URL, lowercased."""
    url = (url or "").strip()
    if not url:
        return ""
    if "://" not in url:
        url = f"http://{url}"
    try:
        from urllib.parse import urlparse

        host = urlparse(url).hostname or ""
    except Exception:
        host = url.split("/")[2] if url.startswith(("http://", "https://")) else url
    host = host.lower()
    host = host.removeprefix("www.")
    return host


def clean_business_name(title: str) -> str:
    """Strip common site suffixes from a search-result title."""
    name = title.strip()
    # "Business | Tagline" -> "Business"
    name = re.split(r"\s*\|\s*", name, maxsplit=1)[0].strip()

    # "Business - Home" / "Business · About Us" -> "Business"
    for separator in (r"\s*[-–—]\s*", r"\s*·\s*"):
        parts = re.split(separator, name)
        if len(parts) > 1:
            tail = parts[-1].strip().lower()
            if re.fullmatch(
                r"(home|contact|about|about us|official site|website|reviews?|google search|contact us)",
                tail,
            ):
                name = parts[0].strip()

    name = re.sub(r"\s+", " ", name).strip()
    return name[:255]
