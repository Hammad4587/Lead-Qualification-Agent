"""
Enrichment Service - Manages lead enrichment jobs and LangGraph workflow execution.
"""

from typing import List
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import (
    Lead, CompanyData, Personnel, LeadScore, OutreachTemplate,
    EnrichmentJob, JobLead
)
from agents.orchestrator import enrich_lead


async def create_enrichment_job(
    db: AsyncSession,
    lead_ids: List[int]
) -> EnrichmentJob:
    """
    Create a new enrichment job for a list of leads.

    Args:
        db: Database session
        lead_ids: List of lead IDs to enrich

    Returns:
        Created EnrichmentJob object
    """
    job = EnrichmentJob(
        total_leads=len(lead_ids),
        processed_leads=0,
        failed_leads=0,
        status="running"
    )
    db.add(job)
    await db.flush()

    # Link leads to job
    for lead_id in lead_ids:
        job_lead = JobLead(job_id=job.id, lead_id=lead_id)
        db.add(job_lead)

    await db.flush()
    await db.refresh(job)
    return job


async def get_job(db: AsyncSession, job_id: int) -> EnrichmentJob:
    """
    Get an enrichment job by ID.

    Args:
        db: Database session
        job_id: ID of the job

    Returns:
        EnrichmentJob object or None
    """
    return await db.get(EnrichmentJob, job_id)


async def get_job_leads(db: AsyncSession, job_id: int) -> List[Lead]:
    """
    Get all leads associated with a job.

    Args:
        db: Database session
        job_id: ID of the job

    Returns:
        List of Lead objects
    """
    stmt = (
        select(Lead)
        .join(JobLead)
        .where(JobLead.job_id == job_id)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def save_enrichment_results(
    db: AsyncSession,
    lead_id: int,
    enrichment_data: dict
) -> None:
    """
    Save enrichment results to the database.

    Args:
        db: Database session
        lead_id: ID of the lead
        enrichment_data: Enrichment data from LangGraph workflow
    """
    # Get the lead
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise ValueError(f"Lead {lead_id} not found")

    # Save company data
    company_data_dict = enrichment_data.get("company_data")
    if company_data_dict:
        # Check if company data already exists
        existing_company_data = await db.execute(
            select(CompanyData).where(CompanyData.lead_id == lead_id)
        )
        existing = existing_company_data.scalar_one_or_none()

        if existing:
            # Update existing
            for key, value in company_data_dict.items():
                if key not in ["ai_analysis"]:  # Skip non-DB fields
                    setattr(existing, key, value)
        else:
            # Create new
            company_data = CompanyData(
                lead_id=lead_id,
                headcount=company_data_dict.get("headcount"),
                funding_stage=company_data_dict.get("funding_stage"),
                funding_amount=company_data_dict.get("funding_amount"),
                founded_year=company_data_dict.get("founded_year"),
                location=company_data_dict.get("location"),
                description=company_data_dict.get("description"),
                growth_signals=company_data_dict.get("growth_signals"),
                tech_stack=company_data_dict.get("tech_stack")
            )
            db.add(company_data)

        # Update lead industry if not set
        if not lead.industry and company_data_dict.get("industry"):
            lead.industry = company_data_dict.get("industry")

    # Save personnel
    personnel_list = enrichment_data.get("personnel_data", [])
    if personnel_list:
        # Delete existing personnel
        existing_personnel = await db.execute(
            select(Personnel).where(Personnel.lead_id == lead_id)
        )
        for existing in existing_personnel.scalars():
            await db.delete(existing)

        # Create new personnel records
        for person_dict in personnel_list:
            person = Personnel(
                lead_id=lead_id,
                name=person_dict.get("name"),
                title=person_dict.get("title"),
                department=person_dict.get("department"),
                linkedin_url=person_dict.get("linkedin_url"),
                recent_job_change=person_dict.get("recent_job_change", False)
            )
            db.add(person)

    # Save scoring
    scoring_dict = enrichment_data.get("scoring_data")
    if scoring_dict:
        # Check if score already exists
        existing_score = await db.execute(
            select(LeadScore).where(LeadScore.lead_id == lead_id)
        )
        existing = existing_score.scalar_one_or_none()

        if existing:
            # Update existing
            existing.overall_score = scoring_dict.get("overall_score", 0)
            existing.company_fit_score = scoring_dict.get("company_fit_score")
            existing.buying_signal_score = scoring_dict.get("buying_signal_score")
            existing.personnel_score = scoring_dict.get("personnel_score")
            existing.reasoning = scoring_dict.get("reasoning")
        else:
            # Create new
            lead_score = LeadScore(
                lead_id=lead_id,
                overall_score=scoring_dict.get("overall_score", 0),
                company_fit_score=scoring_dict.get("company_fit_score"),
                buying_signal_score=scoring_dict.get("buying_signal_score"),
                personnel_score=scoring_dict.get("personnel_score"),
                reasoning=scoring_dict.get("reasoning")
            )
            db.add(lead_score)

        # Update lead overall score
        lead.overall_score = scoring_dict.get("overall_score", 0)

    # Save outreach template
    outreach_dict = enrichment_data.get("outreach_data")
    if outreach_dict:
        # Check if outreach template already exists
        existing_outreach = await db.execute(
            select(OutreachTemplate).where(OutreachTemplate.lead_id == lead_id)
        )
        existing = existing_outreach.scalar_one_or_none()

        if existing:
            # Update existing
            existing.subject_line = outreach_dict.get("subject_line")
            existing.email_body = outreach_dict.get("email_body")
            existing.talking_points = outreach_dict.get("talking_points")
            existing.personalization_notes = outreach_dict.get("personalization_notes")
        else:
            # Create new
            outreach = OutreachTemplate(
                lead_id=lead_id,
                subject_line=outreach_dict.get("subject_line"),
                email_body=outreach_dict.get("email_body"),
                talking_points=outreach_dict.get("talking_points"),
                personalization_notes=outreach_dict.get("personalization_notes")
            )
            db.add(outreach)

    await db.flush()


async def process_enrichment_job(
    db: AsyncSession,
    job_id: int
) -> None:
    """
    Process all leads in an enrichment job sequentially.

    This function:
    1. Gets all leads for the job
    2. Runs LangGraph enrichment for each lead
    3. Saves results to database
    4. Updates job progress
    5. Marks job complete

    Args:
        db: Database session
        job_id: ID of the enrichment job
    """
    job = await get_job(db, job_id)
    if not job:
        raise ValueError(f"Job {job_id} not found")

    leads = await get_job_leads(db, job_id)

    print(f"\n{'='*70}")
    print(f"Processing enrichment job {job_id} with {len(leads)} leads")
    print(f"{'='*70}\n")

    for i, lead in enumerate(leads, 1):
        try:
            print(f"\n[{i}/{len(leads)}] Processing: {lead.company_name}")

            # Update lead status
            lead.status = "processing"
            await db.flush()

            # Run LangGraph enrichment workflow
            enrichment_result = await enrich_lead(
                lead_id=lead.id,
                company_name=lead.company_name,
                domain=lead.domain
            )

            # Save results to database
            await save_enrichment_results(db, lead.id, enrichment_result)

            # Update lead status
            if enrichment_result.get("errors"):
                lead.status = "failed"
                job.failed_leads += 1
                print(f"✗ Lead {lead.id} failed with errors")
            else:
                lead.status = "enriched"
                print(f"✓ Lead {lead.id} enriched successfully")

            # Update job progress
            job.processed_leads += 1
            await db.commit()  # Commit after each lead

        except Exception as e:
            print(f"✗ Error processing lead {lead.id}: {str(e)}")
            lead.status = "failed"
            job.failed_leads += 1
            job.processed_leads += 1
            await db.commit()

    # Mark job complete
    job.status = "completed"
    job.completed_at = datetime.utcnow()
    await db.commit()

    print(f"\n{'='*70}")
    print(f"Job {job_id} completed")
    print(f"Processed: {job.processed_leads}/{job.total_leads}")
    print(f"Failed: {job.failed_leads}")
    print(f"{'='*70}\n")
