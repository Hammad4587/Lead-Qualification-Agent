"""
Personnel Research Agent - Identifies decision makers and key contacts.
"""

from typing import Dict, Any, List
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import ANTHROPIC_API_KEY
from services.mock_data_service import generate_personnel


# Initialize Claude
llm = ChatAnthropic(
    model="claude-3-5-sonnet-20241022",
    anthropic_api_key=ANTHROPIC_API_KEY,
    temperature=0
)


async def personnel_research_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Research and identify key decision makers at the company.

    This agent:
    1. Generates mock personnel data based on company characteristics
    2. Uses Claude to provide strategic contact insights
    3. Returns list of decision makers with analysis

    Args:
        state: Current state containing company_data

    Returns:
        Updated state with personnel_data populated
    """
    try:
        company_name = state["company_name"]
        company_data = state.get("company_data")

        if not company_data:
            raise ValueError("Company data not available from previous agent")

        headcount = company_data.get("headcount", 100)
        industry = company_data.get("industry", "Technology")

        # Generate mock personnel
        personnel_list = generate_personnel(company_name, headcount, industry)

        # Use Claude to provide insights about the decision makers
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a sales intelligence analyst. Based on the personnel list and company context, provide strategic insights about who to approach and why.

Your analysis should:
- Identify the primary decision maker
- Suggest the best approach strategy
- Note any timing opportunities (recent job changes)

Provide a 2-3 sentence recommendation."""),
            ("human", """Company: {company_name} ({industry}, {headcount} employees)

Decision Makers:
{personnel_summary}

Provide your contact strategy recommendation:""")
        ])

        # Format personnel for the prompt
        personnel_summary = "\n".join([
            f"- {p['name']}, {p['title']} ({p['department']})" +
            (" - Recently joined" if p.get('recent_job_change') else "")
            for p in personnel_list
        ])

        chain = prompt | llm | StrOutputParser()

        # Get Claude's recommendation
        contact_strategy = await chain.ainvoke({
            "company_name": company_name,
            "industry": industry,
            "headcount": headcount,
            "personnel_summary": personnel_summary
        })

        # Add contact strategy to state
        state["personnel_data"] = personnel_list
        state["contact_strategy"] = contact_strategy
        state["current_step"] = "personnel_research_complete"

        print(f"✓ Personnel research completed for {company_name} - Found {len(personnel_list)} decision makers")

    except Exception as e:
        error_msg = f"Personnel research failed: {str(e)}"
        state["errors"].append(error_msg)
        state["personnel_data"] = []
        print(f"✗ {error_msg}")

    return state
