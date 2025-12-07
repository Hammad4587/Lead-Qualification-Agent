from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


# Company Data Schemas
class CompanyDataBase(BaseModel):
    headcount: Optional[int] = None
    funding_stage: Optional[str] = None
    funding_amount: Optional[float] = None
    founded_year: Optional[int] = None
    location: Optional[str] = None
    description: Optional[str] = None
    growth_signals: Optional[Dict[str, Any]] = None
    tech_stack: Optional[List[str]] = None


class CompanyDataResponse(CompanyDataBase):
    id: int
    lead_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Personnel Schemas
class PersonnelBase(BaseModel):
    name: Optional[str] = None
    title: Optional[str] = None
    department: Optional[str] = None
    linkedin_url: Optional[str] = None
    recent_job_change: bool = False


class PersonnelResponse(PersonnelBase):
    id: int
    lead_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Lead Score Schemas
class LeadScoreBase(BaseModel):
    overall_score: int = Field(..., ge=0, le=100)
    company_fit_score: Optional[int] = Field(None, ge=0, le=100)
    buying_signal_score: Optional[int] = Field(None, ge=0, le=100)
    personnel_score: Optional[int] = Field(None, ge=0, le=100)
    reasoning: Optional[str] = None


class LeadScoreResponse(LeadScoreBase):
    id: int
    lead_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Outreach Template Schemas
class OutreachTemplateBase(BaseModel):
    subject_line: Optional[str] = None
    email_body: Optional[str] = None
    talking_points: Optional[List[str]] = None
    personalization_notes: Optional[str] = None


class OutreachTemplateResponse(OutreachTemplateBase):
    id: int
    lead_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Lead Schemas
class LeadCreate(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=255)
    domain: Optional[str] = Field(None, max_length=255)
    industry: Optional[str] = Field(None, max_length=100)


class LeadBase(LeadCreate):
    status: str = "pending"
    overall_score: int = 0


class LeadResponse(BaseModel):
    id: int
    company_name: str
    domain: Optional[str] = None
    industry: Optional[str] = None
    status: str
    overall_score: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LeadDetailResponse(LeadResponse):
    """Complete lead information with all enrichment data"""
    company_data: Optional[CompanyDataResponse] = None
    personnel: List[PersonnelResponse] = []
    scoring: Optional[LeadScoreResponse] = None
    outreach: Optional[OutreachTemplateResponse] = None

    model_config = ConfigDict(from_attributes=True)


# Enrichment Job Schemas
class EnrichmentJobCreate(BaseModel):
    lead_ids: List[int]


class EnrichmentJobResponse(BaseModel):
    id: int
    total_leads: int
    processed_leads: int
    failed_leads: int
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# CSV Upload Schema
class CSVUploadResponse(BaseModel):
    job_id: int
    total_leads: int
    status: str
    message: str = "CSV upload successful. Enrichment started."


# Manual Lead Entry Response
class ManualLeadResponse(BaseModel):
    lead: LeadResponse
    message: str = "Lead created successfully."


# Leads List Response with Pagination
class LeadsListResponse(BaseModel):
    leads: List[LeadResponse]
    total: int
    page: int = 1
    page_size: int = 50


# Filter Parameters
class LeadFilters(BaseModel):
    min_score: int = Field(0, ge=0, le=100)
    max_score: int = Field(100, ge=0, le=100)
    industry: Optional[str] = None
    status: Optional[str] = None
    page: int = Field(1, ge=1)
    page_size: int = Field(50, ge=1, le=100)
