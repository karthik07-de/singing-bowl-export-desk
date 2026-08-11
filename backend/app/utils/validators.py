"""Validation and extraction helpers for emails and phone numbers."""
import re

from email_validator import EmailNotValidError, validate_email

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"\+?[\d\s\-().]{7,18}")

# Domains that are clearly not real business contact addresses.
_BANNED_EMAIL_SUFFIXES = (
    "@example.com",
    "@example.org",
    "@example.net",
    "@sentry.io",
    "@wixpress.com",
    "@2x.png",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
)


def is_valid_email(value) -> bool:
    """Return True if the value is a syntactically valid email address."""
    if not value or not isinstance(value, str):
        return False
    value = value.strip()
    if len(value) > 254:
        return False
    if value.lower().endswith(_BANNED_EMAIL_SUFFIXES):
        return False
    try:
        validate_email(value, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False


def normalize_email(value) -> str | None:
    """Return a normalized (lowercased, trimmed) email or None if invalid."""
    if not value or not isinstance(value, str):
        return None
    candidate = value.strip().lower()
    return candidate if is_valid_email(candidate) else None


def extract_emails(text: str) -> list[str]:
    """Find candidate email addresses in free text (deduplicated, in order)."""
    if not text:
        return []
    seen: set[str] = set()
    found: list[str] = []
    for match in EMAIL_RE.findall(text):
        normalized = normalize_email(match)
        if normalized and normalized not in seen:
            seen.add(normalized)
            found.append(normalized)
    return found


def clean_phone(value) -> str | None:
    """Normalize a phone string: keep digits and a single leading '+'.

    Returns None when the result does not look like a phone number.
    """
    if not value or not isinstance(value, str):
        return None
    cleaned = value.strip()
    cleaned = re.sub(r"[^\d+]", "", cleaned)
    if cleaned.startswith("++"):
        cleaned = cleaned[1:]
    digits = re.sub(r"\D", "", cleaned)
    if not 7 <= len(digits) <= 15:
        return None
    return cleaned


def extract_phones(text: str) -> list[str]:
    """Find candidate phone numbers in free text (deduplicated, in order)."""
    if not text:
        return []
    seen: set[str] = set()
    found: list[str] = []
    for match in PHONE_RE.findall(text):
        cleaned = clean_phone(match)
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            found.append(cleaned)
    return found
