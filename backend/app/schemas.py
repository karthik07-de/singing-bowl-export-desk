"""Pydantic schemas for requests and responses.

These double as the request/response models shown in the /docs Swagger UI.
"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Leads
# ---------------------------------------------------------------------------
class LeadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_name: str
    owner_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    country: Optional[str] = None
    website: Optional[str] = None
    source: str
    score: int
    contacted: bool
    email_sent: bool
    email_failed: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class LeadSearchRequest(BaseModel):
    keywords: str = Field(..., min_length=1, max_length=500, description="Search keywords, e.g. 'singing bowls wholesale'")
    countries: List[str] = Field(default_factory=list, description="Country names to restrict the search, e.g. ['USA', 'UK']")
    limit: int = Field(5, ge=1, le=20, description="Maximum number of results to process")
    seed_urls: List[str] = Field(default_factory=list, description="Optional seed URLs the user supplied")


class SearchResponse(BaseModel):
    success: bool = True
    count: int = 0
    leads: List[LeadOut] = Field(default_factory=list)


class LeadsResponse(BaseModel):
    success: bool = True
    count: int = 0
    leads: List[LeadOut] = Field(default_factory=list)


class SendEmailResponse(BaseModel):
    success: bool = True
    message: str
    lead_id: Optional[int] = None


class MessageResponse(BaseModel):
    success: bool
    message: str


# ---------------------------------------------------------------------------
# Campaigns
# ---------------------------------------------------------------------------
class CampaignCreate(BaseModel):
    subject: str = Field(..., min_length=1, max_length=255)
    template: str = Field(..., min_length=1)


class CampaignCreateResponse(BaseModel):
    success: bool = True
    campaign_id: int


class CampaignOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subject: str
    template: str
    catalog_filename: Optional[str] = None
    created_at: Optional[datetime] = None
    total_recipients: int
    successful_count: int
    failed_count: int


class BulkSendRequest(BaseModel):
    subject: str = Field(..., min_length=1, max_length=255)
    template: str = Field(..., min_length=1)
    lead_ids: List[int] = Field(..., min_length=1)
    catalog_id: Optional[int] = None


class BulkSendItem(BaseModel):
    lead_id: int
    business_name: str
    email: Optional[str] = None
    status: str  # sent | failed | skipped
    message: str


class BulkSendResponse(BaseModel):
    success: bool = True
    total: int
    sent: int
    failed: int
    skipped: int = 0
    results: List[BulkSendItem] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Catalogs
# ---------------------------------------------------------------------------
class CatalogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    file_size: int
    created_at: Optional[datetime] = None


class CatalogUploadResponse(BaseModel):
    success: bool = True
    catalog_id: int
    filename: str


# ---------------------------------------------------------------------------
# Statistics / settings / health / admin
# ---------------------------------------------------------------------------
class StatsResponse(BaseModel):
    total_leads: int
    contacted: int
    emails_sent: int
    failed: int


class ProviderStatus(BaseModel):
    provider: str
    connected: bool


class SettingsStatusResponse(BaseModel):
    search_api: ProviderStatus
    email: ProviderStatus


class HealthResponse(BaseModel):
    status: str
    service: str


class ResetRequest(BaseModel):
    confirm: bool = Field(False, description="Must be true to reset the database")


class ResetResponse(BaseModel):
    success: bool = True
    message: str


class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    error: Optional[str] = None
