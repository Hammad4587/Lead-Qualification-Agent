"""
Company Research Agent - Gathers and analyzes company information.
"""

from typing import Dict, Any
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import ANTHROPIC_API_KEY
from services.mock_data_service import generate_company_data


# Initialize Claude
llm = ChatAnthropic(
    model="claude-3-5-sonnet-20241022",
    anthropic_api_key=ANTHROPIC_API_KEY,
    temperature=0
)


async def company_research_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Research company and enrich with company data.

    This agent:
    1. Fetches mock company data
    2. Uses Claude to analyze and enhance the data
    3. Returns structured company information

    Args:
        state: Current state containing lead_id, company_name, domain

    Returns:
        Updated state with company_data populated
    """
    try:
        company_name = state["company_name"]
        domain = state.get("domain", "")

        # Get mock company data
        mock_data = generate_company_data(company_name, domain)

        # Use Claude to analyze and provide insights
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a company research analyst. Analyze the provided company data and provide a brief strategic assessment.

Focus on:
- Key business indicators (size, funding, growth)
- Industry positioning
- Growth trajectory and signals
- Technology adoption

Provide a 2-3 sentence executive summary that would help a sales team understand this company's profile."""),
            ("human", """Company: {company_name}
Industry: {industry}
Headcount: {headcount} employees
Funding: {funding_stage} - ${funding_amount:,.0f}
Location: {location}
Founded: {founded_year}
Tech Stack: {tech_stack}
Growth Signals: {growth_signals}

Provide your strategic assessment:""")
        ])

        chain = prompt | llm | StrOutputParser()

        # Get Claude's analysis
        analysis = await chain.ainvoke({
            "company_name": company_name,
            "industry": mock_data.get("industry", "Unknown"),
            "headcount": mock_data.get("headcount", 0),
            "funding_stage": mock_data.get("funding_stage", "Unknown"),
            "funding_amount": mock_data.get("funding_amount", 0),
            "location": mock_data.get("location", "Unknown"),
            "founded_year": mock_data.get("founded_year", "Unknown"),
            "tech_stack": ", ".join(mock_data.get("tech_stack", [])),
            "growth_signals": str(mock_data.get("growth_signals", {}))
        })

        # Add Claude's analysis to the company data
        mock_data["ai_analysis"] = analysis

        # Update state
        state["company_data"] = mock_data
        state["current_step"] = "company_research_complete"

        print(f"✓ Company research completed for {company_name}")

    except Exception as e:
        error_msg = f"Company research failed: {str(e)}"
        state["errors"].append(error_msg)
        state["company_data"] = None
        print(f"✗ {error_msg}")

    return state
