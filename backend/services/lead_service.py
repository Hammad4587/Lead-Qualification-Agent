"""
Lead Service - Business logic for lead CRUD operations, filtering, and CSV export.
"""

from typing import List, Optional
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from models import Lead, CompanyData, Personnel, LeadScore, OutreachTemplate
import pandas as pd
from io import StringIO


async def create_lead(
    db: AsyncSession,
    company_name: str,
    domain: Optional[str] = None,
    industry: Optional[str] = None
) -> Lead:
    """
    Create a new lead in the database.

    Args:
        db: Database session
        company_name: Name of the company
        domain: Company domain (optional)
        industry: Company industry (optional)

    Returns:
        Created Lead object
    """
    lead = Lead(
        company_name=company_name,
        domain=domain,
        industry=industry,
        status="pending",
        overall_score=0
    )
    db.add(lead)
    await db.flush()  # Get the ID without committing
    await db.refresh(lead)
    return lead


async def get_lead(db: AsyncSession, lead_id: int) -> Optional[Lead]:
    """
    Get a lead by ID with all enrichment data loaded.

    Args:
        db: Database session
        lead_id: ID of the lead

    Returns:
        Lead object with all relationships loaded, or None if not found
    """
    stmt = (
        select(Lead)
        .options(
            selectinload(Lead.company_data),
            selectinload(Lead.personnel),
            selectinload(Lead.lead_score),
            selectinload(Lead.outreach_template)
        )
        .where(Lead.id == lead_id)
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_leads(
    db: AsyncSession,
    min_score: int = 0,
    max_score: int = 100,
    industry: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 50
) -> tuple[List[Lead], int]:
    """
    Get leads with filtering and pagination.

    Args:
        db: Database session
        min_score: Minimum lead score filter
        max_score: Maximum lead score filter
        industry: Industry filter (optional)
        status: Status filter (optional)
        page: Page number (1-indexed)
        page_size: Number of items per page

    Returns:
        Tuple of (list of leads, total count)
    """
    # Build filters
    filters = [
        Lead.overall_score >= min_score,
        Lead.overall_score <= max_score
    ]

    if industry:
        filters.append(Lead.industry == industry)

    if status and status != "all":
        filters.append(Lead.status == status)

    # Count total
    count_stmt = select(Lead).where(and_(*filters))
    count_result = await db.execute(count_stmt)
    total = len(count_result.scalars().all())

    # Get paginated results
    offset = (page - 1) * page_size
    stmt = (
        select(Lead)
        .where(and_(*filters))
        .order_by(Lead.overall_score.desc(), Lead.created_at.desc())
        .limit(page_size)
        .offset(offset)
    )
    result = await db.execute(stmt)
    leads = result.scalars().all()

    return list(leads), total


async def delete_lead(db: AsyncSession, lead_id: int) -> bool:
    """
    Delete a lead and all associated data (CASCADE).

    Args:
        db: Database session
        lead_id: ID of the lead to delete

    Returns:
        True if deleted, False if not found
    """
    lead = await db.get(Lead, lead_id)
    if not lead:
        return False

    await db.delete(lead)
    await db.flush()
    return True


async def export_leads_to_csv(
    db: AsyncSession,
    min_score: int = 0,
    max_score: int = 100,
    industry: Optional[str] = None,
    status: Optional[str] = None
) -> str:
    """
    Export filtered leads to CSV format.

    Args:
        db: Database session
        min_score: Minimum lead score filter
        max_score: Maximum lead score filter
        industry: Industry filter (optional)
        status: Status filter (optional)

    Returns:
        CSV string
    """
    # Get all leads matching filters (no pagination)
    leads, _ = await get_leads(
        db,
        min_score=min_score,
        max_score=max_score,
        industry=industry,
        status=status,
        page=1,
        page_size=10000  # High limit to get all
    )

    # Load enrichment data for each lead
    enriched_leads = []
    for lead in leads:
        lead_with_data = await get_lead(db, lead.id)

        row = {
            "company_name": lead.company_name,
            "domain": lead.domain or "",
            "industry": lead.industry or "",
            "status": lead.status,
            "overall_score": lead.overall_score,
            "created_at": lead.created_at.isoformat(),
        }

        # Add company data
        if lead_with_data.company_data:
            cd = lead_with_data.company_data
            row.update({
                "headcount": cd.headcount,
                "funding_stage": cd.funding_stage,
                "funding_amount": cd.funding_amount,
                "location": cd.location,
            })

        # Add primary decision maker
        if lead_with_data.personnel:
            primary = lead_with_data.personnel[0]
            row.update({
                "primary_contact": primary.name,
                "contact_title": primary.title,
                "contact_department": primary.department,
            })

        # Add scoring
        if lead_with_data.lead_score:
            score = lead_with_data.lead_score
            row.update({
                "company_fit_score": score.company_fit_score,
                "buying_signal_score": score.buying_signal_score,
                "personnel_score": score.personnel_score,
            })

        enriched_leads.append(row)

    # Convert to DataFrame and CSV
    df = pd.DataFrame(enriched_leads)
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)
    return csv_buffer.getvalue()


async def update_lead_status(
    db: AsyncSession,
    lead_id: int,
    status: str
) -> Optional[Lead]:
    """
    Update lead status.

    Args:
        db: Database session
        lead_id: ID of the lead
        status: New status value

    Returns:
        Updated lead or None if not found
    """
    lead = await db.get(Lead, lead_id)
    if not lead:
        return None

    lead.status = status
    await db.flush()
    await db.refresh(lead)
    return lead


async def update_lead_score(
    db: AsyncSession,
    lead_id: int,
    overall_score: int
) -> Optional[Lead]:
    """
    Update lead overall score.

    Args:
        db: Database session
        lead_id: ID of the lead
        overall_score: New score value

    Returns:
        Updated lead or None if not found
    """
    lead = await db.get(Lead, lead_id)
    if not lead:
        return None

    lead.overall_score = overall_score
    await db.flush()
    await db.refresh(lead)
    return lead
