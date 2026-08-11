"""Catalog (PDF upload) endpoints."""
import os
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from .. import config, schemas
from ..database import get_db
from ..errors import APIError
from ..models import Catalog
from ..utils.helpers import safe_storage_filename

router = APIRouter()

MAX_UPLOAD_BYTES = config.MAX_UPLOAD_MB * 1024 * 1024


@router.post(
    "/upload",
    response_model=schemas.CatalogUploadResponse,
    summary="Upload a PDF catalog",
    description=(
        "Accept a multipart/form-data upload. Only PDF files up to "
        f"{config.MAX_UPLOAD_MB} MB are accepted. Files are stored in uploads/ "
        "with a generated safe filename."
    ),
    responses={400: {"model": schemas.ErrorResponse, "description": "Not a valid PDF / too large"}},
)
async def upload_catalog(file: UploadFile = File(...), db: Session = Depends(get_db)):
    original_name = (file.filename or "").strip()
    if not original_name.lower().endswith(".pdf"):
        raise APIError(400, "Only PDF files are supported", "File must have a .pdf extension")

    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise APIError(
            400,
            "File is too large",
            f"Maximum allowed size is {config.MAX_UPLOAD_MB} MB",
        )
    if not content.startswith(b"%PDF"):
        raise APIError(400, "Invalid PDF file", "The file does not appear to be a valid PDF")

    # Never trust the client filename for the on-disk path.
    stored_name = safe_storage_filename(original_name)
    config.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    (config.UPLOADS_DIR / stored_name).write_bytes(content)

    catalog = Catalog(
        filename=os.path.basename(original_name),
        stored_filename=stored_name,
        file_size=len(content),
    )
    db.add(catalog)
    db.commit()
    db.refresh(catalog)

    return {"success": True, "catalog_id": catalog.id, "filename": catalog.filename}


@router.get(
    "/latest",
    response_model=schemas.CatalogOut,
    summary="Get the latest uploaded catalog",
    responses={404: {"model": schemas.ErrorResponse, "description": "No catalog uploaded yet"}},
)
def get_latest_catalog(db: Session = Depends(get_db)):
    catalog = db.query(Catalog).order_by(Catalog.id.desc()).first()
    if not catalog:
        raise APIError(404, "No catalog found", "Upload a PDF catalog first")
    return catalog


@router.delete(
    "/{catalog_id}",
    response_model=schemas.MessageResponse,
    summary="Delete a catalog",
    description="Remove the catalog record and its stored file.",
    responses={404: {"model": schemas.ErrorResponse, "description": "Catalog not found"}},
)
def delete_catalog(catalog_id: int, db: Session = Depends(get_db)):
    catalog = db.get(Catalog, catalog_id)
    if not catalog:
        raise APIError(404, "Catalog not found", f"No catalog with id {catalog_id}")

    stored_path = Path(config.UPLOADS_DIR) / catalog.stored_filename
    try:
        stored_path.unlink(missing_ok=True)
    except OSError:
        pass  # file already gone — record deletion should still succeed

    db.delete(catalog)
    db.commit()
    return {"success": True, "message": "Catalog deleted successfully"}
