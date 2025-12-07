"""
Enrichment Routes - Manage enrichment jobs and track progress.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import asyncio

from config import get_db
from schemas import EnrichmentJobCreate, EnrichmentJobResponse, LeadResponse
from services import enrichment_service


router = APIRouter(prefix="/api/enrichment", tags=["enrichment"])


@router.post("/start", response_model=EnrichmentJobResponse)
async def start_enrichment_job(
    job_data: EnrichmentJobCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Start a new enrichment job for specified leads.

    Args:
        job_data: List of lead IDs to enrich

    Returns:
        Created job with status
    """
    if not job_data.lead_ids:
        raise HTTPException(status_code=400, detail="No lead IDs provided")

    try:
        # Create job
        job = await enrichment_service.create_enrichment_job(
            db,
            job_data.lead_ids
        )
        await db.commit()

        # Start background processing
        asyncio.create_task(
            enrichment_service.process_enrichment_job(db, job.id)
        )

        return EnrichmentJobResponse.model_validate(job)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error starting enrichment job: {str(e)}"
        )


@router.get("/jobs/{job_id}", response_model=EnrichmentJobResponse)
async def get_job_status(
    job_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get enrichment job status and progress.

    Used for polling to track job completion.
    """
    job = await enrichment_service.get_job(db, job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return EnrichmentJobResponse.model_validate(job)


@router.get("/jobs/{job_id}/leads", response_model=List[LeadResponse])
async def get_job_leads(
    job_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all leads associated with an enrichment job.

    Useful for displaying job details and results.
    """
    # Verify job exists
    job = await enrichment_service.get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Get leads
    leads = await enrichment_service.get_job_leads(db, job_id)

    return [LeadResponse.model_validate(lead) for lead in leads]
