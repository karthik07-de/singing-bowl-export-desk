"""End-to-end API tests for the Singing Bowl Export Desk backend.

Runs against an isolated SQLite database (test_singing_bowl.db) with all
external credentials intentionally unset, so integration calls are
verified to return clear configuration errors instead of fake success.

Run from the backend/ directory:

    python -m pytest tests -v
"""
import os
import shutil
from pathlib import Path

# Isolate the test database, uploads, and force "not configured" state
# BEFORE the app modules are imported (config.py reads these at import time).
TEST_DB = Path(__file__).resolve().parent / "test_singing_bowl.db"
TEST_UPLOADS = Path(__file__).resolve().parent / "test_uploads"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["UPLOADS_DIR"] = TEST_UPLOADS.as_posix()
os.environ["SERPAPI_KEY"] = ""
os.environ["GMAIL_SENDER_EMAIL"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import SessionLocal, init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Lead  # noqa: E402

# Create tables directly: the TestClient below is not used as a context
# manager, so the app lifespan (which calls init_db) is not triggered.
init_db()

client = TestClient(app)


@pytest.fixture(scope="session", autouse=True)
def cleanup_db():
    yield
    from app.database import engine

    engine.dispose()
    if TEST_DB.exists():
        TEST_DB.unlink()
    if TEST_UPLOADS.exists():
        shutil.rmtree(TEST_UPLOADS, ignore_errors=True)


@pytest.fixture(autouse=True)
def fresh_db():
    """Reset all tables between tests."""
    db = SessionLocal()
    try:
        from app.models import Campaign, Catalog, EmailLog

        db.query(EmailLog).delete()
        db.query(Lead).delete()
        db.query(Campaign).delete()
        db.query(Catalog).delete()
        db.commit()
    finally:
        db.close()


def make_lead(**overrides) -> Lead:
    db = SessionLocal()
    try:
        lead = Lead(
            business_name=overrides.get("business_name", "Soundtopia"),
            owner_name=overrides.get("owner_name"),
            email=overrides.get("email", "info@soundtopia.com"),
            phone=overrides.get("phone", "+1 560 195 8772"),
            country=overrides.get("country", "USA"),
            website=overrides.get("website", "https://soundtopia.com"),
            source=overrides.get("source", "business_website"),
            score=overrides.get("score", 100),
            contacted=overrides.get("contacted", False),
            email_sent=overrides.get("email_sent", False),
            email_failed=overrides.get("email_failed", False),
        )
        db.add(lead)
        db.commit()
        db.refresh(lead)
        return lead
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Health / basics
# ---------------------------------------------------------------------------
def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["service"] == "Singing Bowl Export Desk API"


def test_stats_empty_database():
    response = client.get("/api/stats")
    assert response.status_code == 200
    assert response.json() == {"total_leads": 0, "contacted": 0, "emails_sent": 0, "failed": 0}


def test_settings_status_not_configured():
    response = client.get("/api/settings/status")
    assert response.status_code == 200
    data = response.json()
    assert data["search_api"]["provider"] == "SERPAPI"
    assert data["search_api"]["connected"] is False
    assert data["email"]["provider"] == "Gmail"
    assert data["email"]["connected"] is False


def test_validation_error_shape():
    response = client.post("/api/leads/search", json={"keywords": ""})
    assert response.status_code == 422
    body = response.json()
    assert body["success"] is False
    assert "Validation error" in body["message"]


def test_unknown_route_returns_404():
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Search (SERPAPI not configured -> clear error, no fake success)
# ---------------------------------------------------------------------------
def test_search_requires_serpapi_key():
    response = client.post(
        "/api/leads/search",
        json={"keywords": "singing bowls wholesale", "countries": ["USA"], "limit": 5},
    )
    assert response.status_code == 503
    body = response.json()
    assert body["success"] is False
    assert "SERPAPI" in body["message"]


# ---------------------------------------------------------------------------
# Lead CRUD
# ---------------------------------------------------------------------------
def test_list_leads_empty():
    response = client.get("/api/leads")
    assert response.status_code == 200
    assert response.json() == {"success": True, "count": 0, "leads": []}


def test_get_lead_and_filters():
    make_lead(business_name="Soundtopia", email="info@soundtopia.com", country="USA")
    make_lead(business_name="Best Himalaya", email="business@besthimalaya.com", country="Nepal", contacted=True)

    all_leads = client.get("/api/leads").json()
    assert all_leads["count"] == 2

    usa = client.get("/api/leads?country=USA").json()
    assert usa["count"] == 1
    assert usa["leads"][0]["business_name"] == "Soundtopia"

    contacted = client.get("/api/leads?contacted=true").json()
    assert contacted["count"] == 1
    assert contacted["leads"][0]["business_name"] == "Best Himalaya"

    searched = client.get("/api/leads?search=himalaya").json()
    assert searched["count"] == 1

    by_email = {lead["email"]: lead for lead in all_leads["leads"]}
    soundtopia_id = by_email["info@soundtopia.com"]["id"]
    detail = client.get(f"/api/leads/{soundtopia_id}")
    assert detail.status_code == 200
    assert detail.json()["email"] == "info@soundtopia.com"


def test_get_missing_lead_404():
    response = client.get("/api/leads/99999")
    assert response.status_code == 404
    assert response.json()["success"] is False


def test_delete_lead():
    lead = make_lead()
    response = client.delete(f"/api/leads/{lead.id}")
    assert response.status_code == 200
    assert response.json() == {"success": True, "message": "Lead deleted successfully"}

    assert client.get(f"/api/leads/{lead.id}").status_code == 404
    assert client.get("/api/leads").json()["count"] == 0


def test_stats_after_leads():
    make_lead(email_sent=True, contacted=True)
    make_lead(email_failed=True)
    make_lead()
    stats = client.get("/api/stats").json()
    assert stats["total_leads"] == 3
    assert stats["contacted"] == 1
    assert stats["emails_sent"] == 1
    assert stats["failed"] == 1


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------
def test_csv_export():
    make_lead(business_name='Sound "Topia"', email="info@soundtopia.com")
    response = client.get("/api/leads/export")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert 'attachment; filename="singing-bowl-leads.csv"' in response.headers["content-disposition"]
    assert "business,owner,email" in response.text
    assert "Sound \"\"Topia\"\"" in response.text


# ---------------------------------------------------------------------------
# Email sending (Gmail not configured -> clear error, lead NOT marked failed)
# ---------------------------------------------------------------------------
def test_send_email_requires_gmail_config():
    lead = make_lead()
    response = client.post(f"/api/leads/{lead.id}/send-email")
    assert response.status_code == 503
    body = response.json()
    assert body["success"] is False
    assert "Gmail" in body["message"]

    # A configuration problem must not flip the lead's failure flags.
    detail = client.get(f"/api/leads/{lead.id}").json()
    assert detail["email_sent"] is False
    assert detail["email_failed"] is False
    assert detail["contacted"] is False


def test_send_email_missing_lead_404():
    response = client.post("/api/leads/99999/send-email")
    assert response.status_code == 404


def test_send_email_no_valid_address():
    lead = make_lead(email=None, email_sent=False)
    response = client.post(f"/api/leads/{lead.id}/send-email")
    assert response.status_code == 400
    assert "valid email" in response.json()["error"].lower()


# ---------------------------------------------------------------------------
# Campaigns
# ---------------------------------------------------------------------------
def test_campaign_create_and_latest():
    response = client.post(
        "/api/campaign",
        json={
            "subject": "Handcrafted Singing Bowl Export Catalog",
            "template": "<p>Hello {{ownerName}},</p><p>for {{businessName}}</p>",
        },
    )
    assert response.status_code == 200
    campaign_id = response.json()["campaign_id"]

    latest = client.get("/api/campaign/latest")
    assert latest.status_code == 200
    assert latest.json()["id"] == campaign_id
    assert latest.json()["subject"] == "Handcrafted Singing Bowl Export Catalog"


def test_campaign_latest_empty_404():
    response = client.get("/api/campaign/latest")
    assert response.status_code == 404


def test_bulk_send_requires_gmail_config():
    lead_a = make_lead(email="a@example.com")
    lead_b = make_lead(business_name="B", email="b@example.com")
    response = client.post(
        "/api/campaign/send",
        json={
            "subject": "Catalog",
            "template": "<p>Hello {{ownerName}},</p>",
            "lead_ids": [lead_a.id, lead_b.id],
        },
    )
    assert response.status_code == 503
    assert "Gmail" in response.json()["message"]


# ---------------------------------------------------------------------------
# Catalog uploads
# ---------------------------------------------------------------------------
def test_catalog_upload_valid_pdf():
    response = client.post(
        "/api/catalog/upload",
        files={"file": ("singing-bowl-catalog.pdf", b"%PDF-1.4 fake content", "application/pdf")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["catalog_id"] >= 1
    assert body["filename"] == "singing-bowl-catalog.pdf"

    latest = client.get("/api/catalog/latest")
    assert latest.status_code == 200
    assert latest.json()["filename"] == "singing-bowl-catalog.pdf"


def test_catalog_upload_rejects_non_pdf():
    response = client.post(
        "/api/catalog/upload",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 400
    assert response.json()["success"] is False


def test_catalog_upload_rejects_fake_pdf():
    response = client.post(
        "/api/catalog/upload",
        files={"file": ("fake.pdf", b"not a real pdf", "application/pdf")},
    )
    assert response.status_code == 400
    assert "Invalid PDF" in response.json()["message"]


def test_catalog_delete():
    upload = client.post(
        "/api/catalog/upload",
        files={"file": ("c.pdf", b"%PDF-1.4 x", "application/pdf")},
    ).json()
    catalog_id = upload["catalog_id"]

    response = client.delete(f"/api/catalog/{catalog_id}")
    assert response.status_code == 200

    assert client.get("/api/catalog/latest").status_code == 404


# ---------------------------------------------------------------------------
# Database reset (confirmation protected)
# ---------------------------------------------------------------------------
def test_reset_requires_confirmation():
    make_lead()
    response = client.post("/api/database/reset", json={"confirm": False})
    assert response.status_code == 400
    assert client.get("/api/leads").json()["count"] == 1


def test_reset_with_confirmation():
    make_lead()
    client.post("/api/campaign", json={"subject": "S", "template": "<p>T</p>"})

    response = client.post("/api/database/reset", json={"confirm": True})
    assert response.status_code == 200
    assert response.json() == {"success": True, "message": "Database reset successfully"}

    assert client.get("/api/leads").json()["count"] == 0
    assert client.get("/api/stats").json() == {
        "total_leads": 0,
        "contacted": 0,
        "emails_sent": 0,
        "failed": 0,
    }
    assert client.get("/api/campaign/latest").status_code == 404
