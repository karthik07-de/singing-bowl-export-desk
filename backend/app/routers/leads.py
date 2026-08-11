"""Leads endpoints."""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..errors import APIError
from ..models import EmailLog, Lead
from ..services import email_service, lead_service, serpapi_service
from ..services.csv_service import EXPORT_FILENAME, leads_to_csv

router = APIRouter()


@router.post(
    "/search",
    response_model=schemas.SearchResponse,
    summary="Search for business leads",
    description=(
        "Search Google through SERPAPI, extract business contact details, "
        "score, deduplicate, and save new leads to the database."
    ),
    responses={
        502: {"model": schemas.ErrorResponse, "description": "SERPAPI failure (invalid key, timeout, upstream error)"},
        503: {"model": schemas.ErrorResponse, "description": "SERPAPI is not configured"},
    },
)
async def search_leads(payload: schemas.LeadSearchRequest, db: Session = Depends(get_db)):
    organic_results = await serpapi_service.search_google(
        keywords=payload.keywords,
        countries=payload.countries,
        limit=payload.limit,
    )
    lead_dicts = await lead_service.process_search_results(
        organic_results=organic_results,
        countries=payload.countries,
        seed_urls=payload.seed_urls,
    )
    saved = lead_service.save_new_leads(db, lead_dicts)
    return {"success": True, "count": len(saved), "leads": saved}


@router.get(
    "",
    response_model=schemas.LeadsResponse,
    summary="List all leads",
    description="Return all leads with optional country, contacted, search, and limit filters.",
)
def list_leads(
    country: Optional[str] = Query(None, description="Filter by country (substring match)"),
    contacted: Optional[bool] = Query(None, description="Filter by contacted status"),
    limit: Optional[int] = Query(None, ge=1, le=100, description="Maximum number of leads to return"),
    search: Optional[str] = Query(None, description="Search business name or email"),
    db: Session = Depends(get_db),
):
    query = db.query(Lead)
    if country:
        query = query.filter(Lead.country.ilike(f"%{country.strip()}%"))
    if contacted is not None:
        query = query.filter(Lead.contacted.is_(contacted))
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(or_(Lead.business_name.ilike(term), Lead.email.ilike(term)))
    query = query.order_by(Lead.score.desc(), Lead.id.desc())
    if limit:
        query = query.limit(limit)

    leads = query.all()
    return {"success": True, "count": len(leads), "leads": leads}


@router.get(
    "/export",
    summary="Export leads as CSV",
    description=f"Generate and download a CSV file ({EXPORT_FILENAME}) of all leads.",
)
def export_leads(db: Session = Depends(get_db)):
    leads = db.query(Lead).order_by(Lead.id.desc()).all()
    csv_text = leads_to_csv(leads)
    return StreamingResponse(
        iter([csv_text]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{EXPORT_FILENAME}"'},
    )


@router.get(
    "/{lead_id}",
    response_model=schemas.LeadOut,
    summary="Get a single lead",
    responses={404: {"model": schemas.ErrorResponse, "description": "Lead not found"}},
)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise APIError(404, "Lead not found", f"No lead with id {lead_id}")
    return lead


@router.delete(
    "/{lead_id}",
    response_model=schemas.MessageResponse,
    summary="Delete a lead",
    responses={404: {"model": schemas.ErrorResponse, "description": "Lead not found"}},
)
def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise APIError(404, "Lead not found", f"No lead with id {lead_id}")

    db.query(EmailLog).filter(EmailLog.lead_id == lead_id).delete()
    db.delete(lead)
    db.commit()
    return {"success": True, "message": "Lead deleted successfully"}


@router.post(
    "/{lead_id}/send-email",
    response_model=schemas.SendEmailResponse,
    summary="Send an email to a single lead",
    description=(
        "Personalize the current campaign template for the lead, attach the "
        "latest uploaded PDF catalog if available, send via Gmail API, update "
        "the lead, and log the attempt."
    ),
    responses={
        400: {"model": schemas.ErrorResponse, "description": "No valid email / already emailed"},
        404: {"model": schemas.ErrorResponse, "description": "Lead not found"},
        503: {"model": schemas.ErrorResponse, "description": "Gmail is not configured"},
    },
)
def send_email(lead_id: int, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise APIError(404, "Lead not found", f"No lead with id {lead_id}")

    campaign = email_service.get_latest_campaign(db)
    catalog = email_service.get_latest_catalog(db)

    from ..services import template_service

    email_service.send_single(
        db,
        lead,
        subject=campaign.subject if campaign else template_service.DEFAULT_SUBJECT,
        template=campaign.template if campaign else template_service.DEFAULT_TEMPLATE,
        campaign=campaign,
        catalog=catalog,
    )
    return {"success": True, "message": "Email sent successfully", "lead_id": lead.id}
