"""
Lead Management Routes - CRUD operations, CSV upload/export, filtering.
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import pandas as pd
import asyncio

from config import get_db
from schemas import (
    LeadCreate, LeadResponse, LeadDetailResponse, LeadsListResponse,
    CSVUploadResponse, ManualLeadResponse
)
from services import lead_service, enrichment_service


router = APIRouter(prefix="/api/leads", tags=["leads"])


@router.post("/upload", response_model=CSVUploadResponse)
async def upload_leads_csv(
    file: UploadFile = File(...),
    auto_enrich: bool = Query(True, description="Automatically start enrichment"),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload CSV file with leads and optionally start enrichment.

    CSV must have at least a 'company_name' column.
    Optional columns: domain, industry

    Returns:
        Job ID and status if auto_enrich=True, otherwise just lead count
    """
    try:
        # Read CSV
        contents = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(contents))

        # Validate CSV has required columns
        if "company_name" not in df.columns:
            raise HTTPException(
                status_code=400,
                detail="CSV must contain a 'company_name' column"
            )

        # Create leads
        lead_ids = []
        for _, row in df.iterrows():
            lead = await lead_service.create_lead(
                db,
                company_name=row["company_name"],
                domain=row.get("domain"),
                industry=row.get("industry")
            )
            lead_ids.append(lead.id)

        await db.commit()

        # Create enrichment job if auto_enrich
        if auto_enrich and lead_ids:
            job = await enrichment_service.create_enrichment_job(db, lead_ids)
            await db.commit()

            # Start background processing
            asyncio.create_task(
                enrichment_service.process_enrichment_job(db, job.id)
            )

            return CSVUploadResponse(
                job_id=job.id,
                total_leads=len(lead_ids),
                status="running",
                message=f"Uploaded {len(lead_ids)} leads. Enrichment job {job.id} started."
            )

        return CSVUploadResponse(
            job_id=None,
            total_leads=len(lead_ids),
            status="uploaded",
            message=f"Uploaded {len(lead_ids)} leads successfully."
        )

    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="CSV file is empty")
    except pd.errors.ParserError:
        raise HTTPException(status_code=400, detail="Invalid CSV format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing CSV: {str(e)}")


@router.post("/manual", response_model=ManualLeadResponse)
async def create_manual_lead(
    lead_data: LeadCreate,
    auto_enrich: bool = Query(False, description="Automatically start enrichment"),
    db: AsyncSession = Depends(get_db)
):
    """
    Manually create a single lead.

    Args:
        lead_data: Lead information
        auto_enrich: Start enrichment immediately

    Returns:
        Created lead and optional job ID
    """
    try:
        lead = await lead_service.create_lead(
            db,
            company_name=lead_data.company_name,
            domain=lead_data.domain,
            industry=lead_data.industry
        )
        await db.commit()

        response = ManualLeadResponse(
            lead=LeadResponse.model_validate(lead),
            message="Lead created successfully."
        )

        # Start enrichment if requested
        if auto_enrich:
            job = await enrichment_service.create_enrichment_job(db, [lead.id])
            await db.commit()

            asyncio.create_task(
                enrichment_service.process_enrichment_job(db, job.id)
            )

            response.message = f"Lead created and enrichment started (Job ID: {job.id})."

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating lead: {str(e)}")


@router.get("", response_model=LeadsListResponse)
async def list_leads(
    min_score: int = Query(0, ge=0, le=100),
    max_score: int = Query(100, ge=0, le=100),
    industry: Optional[str] = Query(None),
    status: Optional[str] = Query("all"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    List leads with filtering and pagination.

    Filters:
    - min_score/max_score: Score range
    - industry: Filter by industry
    - status: pending, processing, enriched, failed, or "all"
    - page/page_size: Pagination
    """
    try:
        leads, total = await lead_service.get_leads(
            db,
            min_score=min_score,
            max_score=max_score,
            industry=industry,
            status=status,
            page=page,
            page_size=page_size
        )

        return LeadsListResponse(
            leads=[LeadResponse.model_validate(lead) for lead in leads],
            total=total,
            page=page,
            page_size=page_size
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching leads: {str(e)}")


@router.get("/{lead_id}", response_model=LeadDetailResponse)
async def get_lead_detail(
    lead_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get complete lead information with all enrichment data.
    """
    lead = await lead_service.get_lead(db, lead_id)

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    return LeadDetailResponse.model_validate(lead)


@router.delete("/{lead_id}")
async def delete_lead(
    lead_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a lead and all associated enrichment data.
    """
    deleted = await lead_service.delete_lead(db, lead_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Lead not found")

    await db.commit()
    return {"message": f"Lead {lead_id} deleted successfully"}


@router.get("/export/csv")
async def export_leads_csv(
    min_score: int = Query(0, ge=0, le=100),
    max_score: int = Query(100, ge=0, le=100),
    industry: Optional[str] = Query(None),
    status: Optional[str] = Query("all"),
    db: AsyncSession = Depends(get_db)
):
    """
    Export filtered leads to CSV.

    Returns CSV file with lead data and enrichment information.
    """
    try:
        csv_data = await lead_service.export_leads_to_csv(
            db,
            min_score=min_score,
            max_score=max_score,
            industry=industry,
            status=status
        )

        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=leads_export.csv"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting leads: {str(e)}")
