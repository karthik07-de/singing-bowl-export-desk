"""Email sending orchestration.

Responsible for:
- loading the current campaign / catalog
- personalizing the template per lead
- calling the Gmail service
- writing EmailLog records (every attempt is logged)
- updating lead flags (contacted / email_sent / email_failed)

Safety rules:
- Leads without a valid email are never sent to.
- Already-sent leads are never re-sent automatically.
- Failed emails are never retried automatically — only an explicit user
  action (clicking Send) triggers a send.
- Nothing is sent at application startup.
"""
from pathlib import Path

from sqlalchemy.orm import Session

from .. import config
from ..errors import APIError, ConfigurationError
from ..models import Campaign, Catalog, EmailLog, Lead
from ..utils import validators
from . import gmail_service, template_service


def get_latest_campaign(db: Session) -> Campaign | None:
    return db.query(Campaign).order_by(Campaign.id.desc()).first()


def get_latest_catalog(db: Session) -> Catalog | None:
    return db.query(Catalog).order_by(Catalog.id.desc()).first()


def get_catalog(db: Session, catalog_id: int | None) -> Catalog | None:
    if not catalog_id:
        return None
    return db.query(Catalog).filter(Catalog.id == catalog_id).first()


def _attachment_path(catalog: Catalog | None) -> str | None:
    if not catalog:
        return None
    path = Path(config.UPLOADS_DIR) / catalog.stored_filename
    return str(path) if path.exists() else None


def _log(db: Session, lead, campaign_id, email, subject, status, error_message=None) -> None:
    db.add(
        EmailLog(
            lead_id=lead.id if lead else None,
            campaign_id=campaign_id,
            recipient_email=email,
            subject=subject,
            status=status,
            error_message=error_message,
        )
    )


def send_single(
    db: Session,
    lead: Lead,
    subject: str,
    template: str,
    campaign: Campaign | None = None,
    catalog: Catalog | None = None,
) -> None:
    """Send one personalized email to one lead.

    Raises APIError on invalid email / config issues; actual Gmail send
    failures are recorded (email_failed=True + failed EmailLog) and re-raised.
    """
    email = validators.normalize_email(lead.email)
    if not email:
        raise APIError(
            400, "Unable to send email", "This lead does not have a valid email address"
        )

    if lead.email_sent:
        raise APIError(
            400,
            "Email was already sent to this lead",
            f"Lead {lead.id} was already emailed",
        )

    try:
        html = template_service.personalize(template, lead, config)
        gmail_service.send_email(email, subject, html, _attachment_path(catalog))
    except ConfigurationError:
        # Configuration problems are not send failures — do not mark the lead.
        raise
    except APIError as exc:
        lead.email_failed = True
        _log(db, lead, campaign.id if campaign else None, email, subject, "failed", exc.message)
        db.commit()
        raise

    lead.contacted = True
    lead.email_sent = True
    lead.email_failed = False
    _log(db, lead, campaign.id if campaign else None, email, subject, "sent")
    db.commit()


def send_bulk(
    db: Session,
    leads: list[Lead],
    subject: str,
    template: str,
    catalog: Catalog | None = None,
    campaign_id: int | None = None,
) -> dict:
    """Send a campaign to many leads, continuing after individual failures.

    Returns {"total", "sent", "failed", "skipped", "results"}.
    """
    # Fail fast on configuration problems so the caller gets a clear error
    # instead of N confusing per-lead failures.
    gmail_service.ensure_configured()

    results: list[dict] = []
    sent = failed = skipped = 0

    for lead in leads:
        email = validators.normalize_email(lead.email)
        if not email:
            skipped += 1
            results.append(
                {
                    "lead_id": lead.id,
                    "business_name": lead.business_name,
                    "email": None,
                    "status": "skipped",
                    "message": "No valid email address",
                }
            )
            continue
        if lead.email_sent:
            skipped += 1
            results.append(
                {
                    "lead_id": lead.id,
                    "business_name": lead.business_name,
                    "email": email,
                    "status": "skipped",
                    "message": "Email was already sent",
                }
            )
            continue

        try:
            html = template_service.personalize(template, lead, config)
            gmail_service.send_email(email, subject, html, _attachment_path(catalog))
        except Exception as exc:  # keep going: one failure must not stop the campaign
            failed += 1
            lead.email_failed = True
            error_text = str(exc)[:300] or exc.__class__.__name__
            _log(db, lead, campaign_id, email, subject, "failed", error_text)
            db.commit()
            results.append(
                {
                    "lead_id": lead.id,
                    "business_name": lead.business_name,
                    "email": email,
                    "status": "failed",
                    "message": error_text,
                }
            )
        else:
            sent += 1
            lead.contacted = True
            lead.email_sent = True
            lead.email_failed = False
            _log(db, lead, campaign_id, email, subject, "sent")
            db.commit()
            results.append(
                {
                    "lead_id": lead.id,
                    "business_name": lead.business_name,
                    "email": email,
                    "status": "sent",
                    "message": "Email sent",
                }
            )

    return {
        "total": len(leads),
        "sent": sent,
        "failed": failed,
        "skipped": skipped,
        "results": results,
    }



