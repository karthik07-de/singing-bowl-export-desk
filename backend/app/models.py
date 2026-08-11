"""SQLAlchemy ORM models.

Tables:
- leads       : businesses discovered through SERPAPI searches
- campaigns   : email campaign subject + template configurations
- email_logs  : every send attempt (success or failure)
- catalogs    : uploaded PDF catalogs
"""
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text

from .database import Base
from .utils.helpers import utcnow


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    business_name = Column(String(255), nullable=False)
    owner_name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True, index=True)
    phone = Column(String(50), nullable=True)
    country = Column(String(100), nullable=True)
    website = Column(String(500), nullable=True)
    source = Column(String(100), nullable=False, default="search_result")
    score = Column(Integer, default=0)
    contacted = Column(Boolean, default=False)
    email_sent = Column(Boolean, default=False)
    email_failed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True)
    subject = Column(String(255), nullable=False)
    template = Column(Text, nullable=False)
    catalog_filename = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=utcnow)
    total_recipients = Column(Integer, default=0)
    successful_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)


class EmailLog(Base):
    __tablename__ = "email_logs"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=True, index=True)
    recipient_email = Column(String(255), nullable=False)
    subject = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False, default="sent")  # sent | failed
    error_message = Column(Text, nullable=True)
    sent_at = Column(DateTime, default=utcnow)


class Catalog(Base):
    __tablename__ = "catalogs"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)          # original display name
    stored_filename = Column(String(255), nullable=False)   # safe name on disk
    file_size = Column(Integer, default=0)
    created_at = Column(DateTime, default=utcnow)
