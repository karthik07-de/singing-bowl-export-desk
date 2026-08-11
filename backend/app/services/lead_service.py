"""Lead extraction and persistence.

Takes raw SERPAPI organic results, extracts business information, enriches
with a quick website fetch when needed, deduplicates, scores, validates,
and saves valid leads to SQLite.
"""
import asyncio

import httpx
from sqlalchemy.orm import Session

from ..models import Lead
from ..utils import validators
from ..utils.helpers import clean_business_name, extract_domain

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}


async def _fetch_website_email(url: str, timeout: float = 6.0) -> str | None:
    """Fetch a page and return the first plausible business email in its HTML."""
    for target in (url, f"{url.rstrip('/')}/contact"):
        try:
            async with httpx.AsyncClient(
                timeout=timeout, follow_redirects=True, headers=_HEADERS
            ) as client:
                response = await client.get(target)
            if response.status_code == 200:
                email = _first_email(response.text)
                if email:
                    return email
        except (httpx.RequestError, ValueError):
            continue
    return None


def _first_email(text: str) -> str | None:
    for candidate in validators.extract_emails(text):
        if candidate and not candidate.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg")):
            return candidate
    return None


def calculate_score(email: str | None, phone: str | None, website: str | None, business_name: str | None) -> int:
    """Score a lead 0-100 based on how complete its contact data is."""
    score = 0
    if email:
        score += 40
    if phone:
        score += 20
    if website:
        score += 20
    if business_name:
        score += 20
    return min(score, 100)


async def _extract_lead(result: dict, fallback_country: str | None, seed_urls: list[str]) -> dict | None:
    """Convert one SERPAPI organic result into a lead candidate dict."""
    title = (result.get("title") or "").strip()
    link = (result.get("link") or "").strip()
    snippet = result.get("snippet") or ""

    if not title and not link:
        return None

    business_name = clean_business_name(title)
    website = link or (f"https://{extract_domain(title)}" if extract_domain(title) else None)
    domain = extract_domain(link)

    # Emails/phones straight from the search snippet first.
    email = _first_email(f"{snippet} {title}")
    phones = validators.extract_phones(snippet)
    phone = phones[0] if phones else None

    # Try to enrich from the business website when the snippet had no email.
    source = "search_result"
    if email is None and link:
        website_email = await _fetch_website_email(link)
        if website_email:
            email = website_email
            source = "business_website"

    if seed_urls and any(s in link or link in s for s in seed_urls):
        source = "seed_url"

    country = fallback_country or None

    return {
        "business_name": business_name or domain or "Unknown Business",
        "owner_name": None,
        "email": email,
        "phone": phone,
        "country": country,
        "website": website,
        "source": source,
        "score": calculate_score(email, phone, website, business_name),
    }


def deduplicate(leads: list[dict]) -> list[dict]:
    """Remove duplicate leads, keeping the most complete record per business.

    Deduplication keys: email address, then website domain. A lead with no
    email and no phone is dropped — it carries no useful outreach data.
    """
    # Prefer the most complete record when two results match one business.
    ordered = sorted(leads, key=lambda lead: lead.get("score") or 0, reverse=True)
    seen_emails: set[str] = set()
    seen_domains: set[str] = set()
    unique: list[dict] = []

    for lead in ordered:
        email = lead.get("email")
        phone = lead.get("phone")
        domain = extract_domain(lead.get("website") or "")

        # Not useful for outreach: no email and no phone.
        if not email and not phone:
            continue
        if email and email in seen_emails:
            continue
        if domain and domain in seen_domains:
            continue

        if email:
            seen_emails.add(email)
        if domain:
            seen_domains.add(domain)
        unique.append(lead)
    return unique


async def process_search_results(
    organic_results: list[dict],
    countries: list[str],
    seed_urls: list[str],
) -> list[dict]:
    """Enrich + clean raw SERPAPI results into deduplicated lead dicts."""
    fallback_country = countries[0].strip() if countries and countries[0].strip() else None
    tasks = [_extract_lead(result, fallback_country, seed_urls or []) for result in organic_results]
    candidates = [lead for lead in await asyncio.gather(*tasks) if lead is not None]
    return deduplicate(candidates)


def save_new_leads(db: Session, lead_dicts: list[dict]) -> list[Lead]:
    """Persist leads, skipping any whose email already exists in the DB."""
    existing_emails = {
        row[0] for row in db.query(Lead.email).filter(Lead.email.isnot(None)).all() if row[0]
    }
    saved: list[Lead] = []
    for data in lead_dicts:
        email = data.get("email")
        if email and email in existing_emails:
            continue
        lead = Lead(**data)
        db.add(lead)
        if email:
            existing_emails.add(email)
        saved.append(lead)
    db.commit()
    for lead in saved:
        db.refresh(lead)
    return saved
