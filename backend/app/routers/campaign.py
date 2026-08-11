"""Campaign endpoints: create, fetch latest, and bulk send."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..errors import APIError
from ..models import Campaign, Lead
from ..services import email_service

router = APIRouter()


@router.post(
    "",
    response_model=schemas.CampaignCreateResponse,
    summary="Create a new campaign",
    description="Save an email subject + HTML template as the current campaign.",
)
def create_campaign(payload: schemas.CampaignCreate, db: Session = Depends(get_db)):
    campaign = Campaign(subject=payload.subject.strip(), template=payload.template)
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return {"success": True, "campaign_id": campaign.id}


@router.get(
    "/latest",
    response_model=schemas.CampaignOut,
    summary="Get the latest campaign",
    responses={404: {"model": schemas.ErrorResponse, "description": "No campaign exists yet"}},
)
def get_latest_campaign(db: Session = Depends(get_db)):
    campaign = email_service.get_latest_campaign(db)
    if not campaign:
        raise APIError(404, "No campaign found", "Create a campaign first")
    return campaign


@router.post(
    "/send",
    response_model=schemas.BulkSendResponse,
    summary="Send a campaign to selected leads",
    description=(
        "Send the personalized campaign email to every lead in lead_ids. "
        "Leads without a valid email or already-emailed leads are skipped. "
        "A failure for one lead does not stop the rest of the campaign."
    ),
    responses={
        404: {"model": schemas.ErrorResponse, "description": "No matching leads or catalog"},
        503: {"model": schemas.ErrorResponse, "description": "Gmail is not configured"},
    },
)
def send_campaign(payload: schemas.BulkSendRequest, db: Session = Depends(get_db)):
    leads = db.query(Lead).filter(Lead.id.in_(payload.lead_ids)).all()
    if not leads:
        raise APIError(404, "No leads found", "None of the given lead_ids matched a lead")

    catalog = email_service.get_catalog(db, payload.catalog_id)
    if payload.catalog_id and catalog is None:
        raise APIError(404, "Catalog not found", f"No catalog with id {payload.catalog_id}")

    campaign = Campaign(
        subject=payload.subject.strip(),
        template=payload.template,
        catalog_filename=catalog.filename if catalog else None,
        total_recipients=len(leads),
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)

    result = email_service.send_bulk(
        db,
        leads,
        subject=campaign.subject,
        template=campaign.template,
        catalog=catalog,
        campaign_id=campaign.id,
    )

    campaign.total_recipients = result["total"]
    campaign.successful_count = result["sent"]
    campaign.failed_count = result["failed"]
    db.commit()

    return {
        "success": True,
        "total": result["total"],
        "sent": result["sent"],
        "failed": result["failed"],
        "skipped": result["skipped"],
        "results": result["results"],
    }
