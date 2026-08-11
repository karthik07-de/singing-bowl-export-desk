"""Database admin endpoints.

The reset endpoint requires explicit confirmation (`confirm: true`) to
protect against accidental calls. It deletes only application data —
never configuration, Gmail credentials, or API keys.
"""
from pathlib import Path

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import config, schemas
from ..database import get_db
from ..errors import APIError
from ..models import Campaign, Catalog, EmailLog, Lead

router = APIRouter()


@router.post(
    "/reset",
    response_model=schemas.ResetResponse,
    summary="Reset the database",
    description=(
        "Delete all leads, campaigns, email logs, and uploaded catalog "
        "records. Requires {\"confirm\": true}. Application configuration, "
        "Gmail credentials, and API keys are never touched."
    ),
    responses={400: {"model": schemas.ErrorResponse, "description": "Missing confirmation"}},
)
def reset_database(payload: schemas.ResetRequest, db: Session = Depends(get_db)):
    if not payload.confirm:
        raise APIError(
            400,
            "Database reset requires confirmation",
            "Send {\"confirm\": true} to reset the database",
        )

    db.query(EmailLog).delete()
    db.query(Lead).delete()
    db.query(Campaign).delete()

    # Remove stored catalog files along with their records.
    catalogs = db.query(Catalog).all()
    for catalog in catalogs:
        stored_path = Path(config.UPLOADS_DIR) / catalog.stored_filename
        try:
            stored_path.unlink(missing_ok=True)
        except OSError:
            pass
    db.query(Catalog).delete()

    db.commit()
    return {"success": True, "message": "Database reset successfully"}
