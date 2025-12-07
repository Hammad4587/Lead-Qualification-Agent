"""
Scoring Agent - Calculates lead score with AI reasoning.
"""

from typing import Dict, Any
from pydantic import BaseModel, Field
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from config import ANTHROPIC_API_KEY


# Initialize Claude
llm = ChatAnthropic(
    model="claude-3-5-sonnet-20241022",
    anthropic_api_key=ANTHROPIC_API_KEY,
    temperature=0
)


class LeadScoringOutput(BaseModel):
    """Structured output for lead scoring"""
    overall_score: int = Field(..., ge=0, le=100, description="Overall lead score from 0-100")
    company_fit_score: int = Field(..., ge=0, le=100, description="How well the company fits ideal customer profile")
    buying_signal_score: int = Field(..., ge=0, le=100, description="Strength of buying signals (funding, hiring, growth)")
    personnel_score: int = Field(..., ge=0, le=100, description="Quality and accessibility of decision makers")
    reasoning: str = Field(..., description="Detailed explanation of the scoring rationale")


async def scoring_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate lead score based on all enrichment data.

    Scoring factors:
    - Company fit: Industry, size, funding stage, tech stack
    - Buying signals: Recent funding, hiring, expansion, new products
    - Personnel: Quality of decision makers, recent changes, accessibility

    Args:
        state: Current state with company_data and personnel_data

    Returns:
        Updated state with scoring_data populated
    """
    try:
        company_name = state["company_name"]
        company_data = state.get("company_data", {})
        personnel_data = state.get("personnel_data", [])

        if not company_data:
            raise ValueError("Company data not available for scoring")

        # Prepare data for scoring
        industry = company_data.get("industry", "Unknown")
        headcount = company_data.get("headcount", 0)
        funding_stage = company_data.get("funding_stage", "Unknown")
        funding_amount = company_data.get("funding_amount", 0)
        growth_signals = company_data.get("growth_signals", {})
        tech_stack = company_data.get("tech_stack", [])

        # Format personnel info
        personnel_summary = ", ".join([
            f"{p['title']}" for p in personnel_data[:3]
        ]) if personnel_data else "No decision makers identified"

        # Count active growth signals
        active_signals = [k for k, v in growth_signals.items() if v]

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a lead scoring expert. Score this lead on a 0-100 scale based on:

1. Company Fit (0-100): Industry alignment, company size, funding stage, tech stack sophistication
   - Higher scores for: SaaS/Tech companies, 200-5000 employees, Series A-C funding
   - Consider: Industry relevance, company maturity, technology adoption

2. Buying Signals (0-100): Growth indicators suggesting readiness to buy
   - Active hiring: +20 points
   - Recent funding: +30 points
   - Geographic expansion: +20 points
   - New product launches: +15 points
   - Multiple signals: bonus points

3. Personnel Quality (0-100): Decision maker accessibility and seniority
   - C-level/VP contacts: +30 points each
   - Multiple decision makers: +20 bonus
   - Recent job changes: +15 points (building new stack)
   - Sales/Revenue roles: +10 points (budget authority)

Overall Score: Weighted average (Company Fit: 30%, Buying Signals: 40%, Personnel: 30%)

Provide detailed reasoning explaining your scoring."""),
            ("human", """Company: {company_name}

Company Profile:
- Industry: {industry}
- Size: {headcount} employees
- Funding: {funding_stage} (${funding_amount:,.0f})
- Tech Stack: {tech_stack}

Growth Signals ({num_signals} active):
{growth_signals}

Decision Makers:
{personnel_summary}

Score this lead and explain your reasoning:""")
        ])

        # Use structured output with Pydantic
        structured_llm = llm.with_structured_output(LeadScoringOutput)
        chain = prompt | structured_llm

        # Get scoring from Claude
        scoring_result: LeadScoringOutput = await chain.ainvoke({
            "company_name": company_name,
            "industry": industry,
            "headcount": headcount,
            "funding_stage": funding_stage,
            "funding_amount": funding_amount,
            "tech_stack": ", ".join(tech_stack),
            "num_signals": len(active_signals),
            "growth_signals": ", ".join(active_signals) if active_signals else "None",
            "personnel_summary": personnel_summary
        })

        # Convert to dict for state
        scoring_data = {
            "overall_score": scoring_result.overall_score,
            "company_fit_score": scoring_result.company_fit_score,
            "buying_signal_score": scoring_result.buying_signal_score,
            "personnel_score": scoring_result.personnel_score,
            "reasoning": scoring_result.reasoning
        }

        state["scoring_data"] = scoring_data
        state["current_step"] = "scoring_complete"

        print(f"✓ Lead scored: {company_name} = {scoring_result.overall_score}/100")

    except Exception as e:
        error_msg = f"Scoring failed: {str(e)}"
        state["errors"].append(error_msg)
        state["scoring_data"] = {
            "overall_score": 0,
            "company_fit_score": 0,
            "buying_signal_score": 0,
            "personnel_score": 0,
            "reasoning": f"Scoring failed due to error: {str(e)}"
        }
        print(f"✗ {error_msg}")

    return state
