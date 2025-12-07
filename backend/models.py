from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Boolean,
    Text,
    DECIMAL,
    ForeignKey,
    CheckConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from config import Base


class Lead(Base):
    """Core leads table"""
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=False)
    domain = Column(String(255), nullable=True)
    industry = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    status = Column(String(50), default="pending", nullable=False)  # pending, processing, enriched, failed
    overall_score = Column(
        Integer,
        default=0,
        nullable=False,
        info={"check": "overall_score >= 0 AND overall_score <= 100"}
    )

    # Relationships
    company_data = relationship("CompanyData", back_populates="lead", cascade="all, delete-orphan", uselist=False)
    personnel = relationship("Personnel", back_populates="lead", cascade="all, delete-orphan")
    lead_score = relationship("LeadScore", back_populates="lead", cascade="all, delete-orphan", uselist=False)
    outreach_template = relationship("OutreachTemplate", back_populates="lead", cascade="all, delete-orphan", uselist=False)
    job_associations = relationship("JobLead", back_populates="lead", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("overall_score >= 0 AND overall_score <= 100", name="check_overall_score_range"),
    )


class CompanyData(Base):
    """Company enrichment data"""
    __tablename__ = "company_data"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    headcount = Column(Integer, nullable=True)
    funding_stage = Column(String(50), nullable=True)
    funding_amount = Column(DECIMAL(15, 2), nullable=True)
    founded_year = Column(Integer, nullable=True)
    location = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    growth_signals = Column(JSONB, nullable=True)  # {hiring: true, funding_recent: true, expansion: false}
    tech_stack = Column(JSONB, nullable=True)  # ["Salesforce", "HubSpot", "AWS"]
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship
    lead = relationship("Lead", back_populates="company_data")


class Personnel(Base):
    """Decision makers and key personnel"""
    __tablename__ = "personnel"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=True)
    title = Column(String(255), nullable=True)
    department = Column(String(100), nullable=True)
    linkedin_url = Column(String(500), nullable=True)
    recent_job_change = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship
    lead = relationship("Lead", back_populates="personnel")


class LeadScore(Base):
    """Lead scoring details"""
    __tablename__ = "lead_scores"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    overall_score = Column(Integer, nullable=False, info={"check": "overall_score >= 0 AND overall_score <= 100"})
    company_fit_score = Column(Integer, nullable=True, info={"check": "company_fit_score >= 0 AND company_fit_score <= 100"})
    buying_signal_score = Column(Integer, nullable=True, info={"check": "buying_signal_score >= 0 AND buying_signal_score <= 100"})
    personnel_score = Column(Integer, nullable=True, info={"check": "personnel_score >= 0 AND personnel_score <= 100"})
    reasoning = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship
    lead = relationship("Lead", back_populates="lead_score")

    __table_args__ = (
        CheckConstraint("overall_score >= 0 AND overall_score <= 100", name="check_lead_overall_score_range"),
        CheckConstraint("company_fit_score >= 0 AND company_fit_score <= 100", name="check_company_fit_score_range"),
        CheckConstraint("buying_signal_score >= 0 AND buying_signal_score <= 100", name="check_buying_signal_score_range"),
        CheckConstraint("personnel_score >= 0 AND personnel_score <= 100", name="check_personnel_score_range"),
    )


class OutreachTemplate(Base):
    """Outreach email templates"""
    __tablename__ = "outreach_templates"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_line = Column(String(500), nullable=True)
    email_body = Column(Text, nullable=True)
    talking_points = Column(JSONB, nullable=True)  # ["Point 1", "Point 2"]
    personalization_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship
    lead = relationship("Lead", back_populates="outreach_template")


class EnrichmentJob(Base):
    """Batch enrichment jobs for tracking progress"""
    __tablename__ = "enrichment_jobs"

    id = Column(Integer, primary_key=True, index=True)
    total_leads = Column(Integer, nullable=False)
    processed_leads = Column(Integer, default=0, nullable=False)
    failed_leads = Column(Integer, default=0, nullable=False)
    status = Column(String(50), default="running", nullable=False)  # running, completed, failed
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    job_leads = relationship("JobLead", back_populates="job", cascade="all, delete-orphan")


class JobLead(Base):
    """Association table linking jobs to leads"""
    __tablename__ = "job_leads"

    job_id = Column(Integer, ForeignKey("enrichment_jobs.id", ondelete="CASCADE"), primary_key=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), primary_key=True)

    # Relationships
    job = relationship("EnrichmentJob", back_populates="job_leads")
    lead = relationship("Lead", back_populates="job_associations")
