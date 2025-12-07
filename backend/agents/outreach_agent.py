"""
Outreach Agent - Generates personalized email templates and talking points.
"""

from typing import Dict, Any, List
from pydantic import BaseModel, Field
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from config import ANTHROPIC_API_KEY


# Initialize Claude
llm = ChatAnthropic(
    model="claude-3-5-sonnet-20241022",
    anthropic_api_key=ANTHROPIC_API_KEY,
    temperature=0.3  # Slightly higher temperature for creative email writing
)


class OutreachOutput(BaseModel):
    """Structured output for outreach templates"""
    subject_line: str = Field(..., description="Compelling email subject line (max 60 characters)")
    email_body: str = Field(..., description="Personalized email body (150-200 words)")
    talking_points: List[str] = Field(..., description="3-5 key talking points for the sales conversation")
    personalization_notes: str = Field(..., description="Additional context and personalization suggestions")


async def outreach_generation_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate personalized outreach email and talking points.

    This agent:
    1. Analyzes all enrichment data
    2. Identifies key personalization angles
    3. Creates compelling outreach template

    Args:
        state: Current state with all enrichment data

    Returns:
        Updated state with outreach_data populated
    """
    try:
        company_name = state["company_name"]
        company_data = state.get("company_data", {})
        personnel_data = state.get("personnel_data", [])
        scoring_data = state.get("scoring_data", {})

        if not company_data or not personnel_data:
            raise ValueError("Insufficient data for outreach generation")

        # Get primary decision maker
        primary_contact = personnel_data[0] if personnel_data else None
        if not primary_contact:
            raise ValueError("No decision maker identified")

        contact_name = primary_contact.get("name", "there")
        contact_title = primary_contact.get("title", "")
        first_name = contact_name.split()[0] if contact_name else "there"

        # Extract key data points
        industry = company_data.get("industry", "")
        headcount = company_data.get("headcount", 0)
        funding_stage = company_data.get("funding_stage", "")
        funding_amount = company_data.get("funding_amount", 0)
        growth_signals = company_data.get("growth_signals", {})
        tech_stack = company_data.get("tech_stack", [])
        overall_score = scoring_data.get("overall_score", 0)

        # Identify active growth signals
        active_signals = [k.replace("_", " ") for k, v in growth_signals.items() if v]

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert B2B sales email writer. Create a highly personalized outreach email that:

1. Demonstrates research and understanding of the prospect's business
2. References specific, relevant signals (funding, hiring, growth)
3. Leads with value, not features
4. Includes a clear, low-friction call to action
5. Maintains a professional yet conversational tone

Best practices:
- Subject line: Specific, intriguing, max 60 chars
- Email: 150-200 words, 2-3 short paragraphs
- Personalization: Reference specific company signals
- Value prop: Focus on outcomes, not features
- CTA: Low commitment (15-min call, specific topic)

Avoid:
- Generic templates
- Self-focused language ("we", "our product")
- Multiple CTAs
- Buzzwords without substance"""),
            ("human", """Create a personalized outreach email for:

Prospect: {contact_name}, {contact_title} at {company_name}
Company Profile:
- Industry: {industry}
- Size: {headcount} employees
- Funding: {funding_stage} (${funding_amount:,.0f})
- Active Growth Signals: {growth_signals}
- Tech Stack: {tech_stack}
- Lead Score: {overall_score}/100 (qualification: {qualification})

Context: We're reaching out to help them scale their sales operations / improve their sales technology / optimize their revenue operations (choose most relevant based on their profile).

Generate a compelling outreach strategy:""")
        ])

        # Determine qualification level
        if overall_score >= 70:
            qualification = "High priority - strong fit and buying signals"
        elif overall_score >= 50:
            qualification = "Medium priority - good fit or moderate signals"
        else:
            qualification = "Lower priority - nurture opportunity"

        # Use structured output
        structured_llm = llm.with_structured_output(OutreachOutput)
        chain = prompt | structured_llm

        # Generate outreach
        outreach_result: OutreachOutput = await chain.ainvoke({
            "contact_name": contact_name,
            "contact_title": contact_title,
            "company_name": company_name,
            "industry": industry,
            "headcount": headcount,
            "funding_stage": funding_stage,
            "funding_amount": funding_amount,
            "growth_signals": ", ".join(active_signals) if active_signals else "None identified",
            "tech_stack": ", ".join(tech_stack[:3]),
            "overall_score": overall_score,
            "qualification": qualification
        })

        # Convert to dict for state
        outreach_data = {
            "subject_line": outreach_result.subject_line,
            "email_body": outreach_result.email_body,
            "talking_points": outreach_result.talking_points,
            "personalization_notes": outreach_result.personalization_notes,
            "primary_contact": contact_name,
            "contact_title": contact_title
        }

        state["outreach_data"] = outreach_data
        state["current_step"] = "outreach_generation_complete"

        print(f"✓ Outreach template generated for {contact_name} at {company_name}")

    except Exception as e:
        error_msg = f"Outreach generation failed: {str(e)}"
        state["errors"].append(error_msg)
        state["outreach_data"] = {
            "subject_line": f"Connecting with {state['company_name']}",
            "email_body": "Unable to generate personalized outreach due to insufficient data.",
            "talking_points": [],
            "personalization_notes": error_msg
        }
        print(f"✗ {error_msg}")

    return state
