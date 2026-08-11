"""Statistics endpoint — all values computed live from the database."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..models import Lead

router = APIRouter()


@router.get(
    "",
    response_model=schemas.StatsResponse,
    summary="Get lead statistics",
    description="Compute total leads, contacted, emails sent, and failed from the database.",
)
def get_stats(db: Session = Depends(get_db)):
    total_leads = db.query(Lead).count()
    contacted = db.query(Lead).filter(Lead.contacted.is_(True)).count()
    emails_sent = db.query(Lead).filter(Lead.email_sent.is_(True)).count()
    failed = db.query(Lead).filter(Lead.email_failed.is_(True)).count()

    return {
        "total_leads": total_leads,
        "contacted": contacted,
        "emails_sent": emails_sent,
        "failed": failed,
    }
