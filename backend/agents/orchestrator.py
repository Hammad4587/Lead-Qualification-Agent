"""
LangGraph Orchestrator - Coordinates the multi-agent lead enrichment workflow.

Workflow:
START → Company Research → Personnel Research → Scoring → Outreach Generation → END
"""

from typing import TypedDict, List, Dict, Optional, Annotated
import operator
from langgraph.graph import StateGraph, END

# Import agent functions
from agents.company_agent import company_research_node
from agents.personnel_agent import personnel_research_node
from agents.scoring_agent import scoring_node
from agents.outreach_agent import outreach_generation_node


class LeadState(TypedDict):
    """
    State schema for the lead enrichment workflow.

    The state is passed through each agent, with each agent adding its enrichment data.
    """
    # Input data
    lead_id: int
    company_name: str
    domain: Optional[str]

    # Agent outputs
    company_data: Optional[Dict]
    personnel_data: Optional[List[Dict]]
    scoring_data: Optional[Dict]
    outreach_data: Optional[Dict]

    # Additional context
    contact_strategy: Optional[str]  # From personnel agent

    # Tracking
    errors: Annotated[List[str], operator.add]  # Allows appending errors
    current_step: str


# Create the workflow graph
workflow = StateGraph(LeadState)

# Add agent nodes
workflow.add_node("company_research", company_research_node)
workflow.add_node("personnel_research", personnel_research_node)
workflow.add_node("scoring", scoring_node)
workflow.add_node("outreach_generation", outreach_generation_node)

# Define the workflow sequence
workflow.set_entry_point("company_research")
workflow.add_edge("company_research", "personnel_research")
workflow.add_edge("personnel_research", "scoring")
workflow.add_edge("scoring", "outreach_generation")
workflow.add_edge("outreach_generation", END)

# Compile the workflow
lead_enrichment_graph = workflow.compile()


async def enrich_lead(lead_id: int, company_name: str, domain: str = None) -> Dict:
    """
    Run the complete lead enrichment workflow.

    Args:
        lead_id: Database ID of the lead
        company_name: Name of the company
        domain: Company domain (optional)

    Returns:
        Complete enrichment result with all agent outputs
    """
    print(f"\n{'='*60}")
    print(f"Starting enrichment for: {company_name} (Lead ID: {lead_id})")
    print(f"{'='*60}\n")

    # Initialize state
    initial_state: LeadState = {
        "lead_id": lead_id,
        "company_name": company_name,
        "domain": domain,
        "company_data": None,
        "personnel_data": None,
        "scoring_data": None,
        "outreach_data": None,
        "contact_strategy": None,
        "errors": [],
        "current_step": "initialized"
    }

    # Run the workflow
    final_state = await lead_enrichment_graph.ainvoke(initial_state)

    print(f"\n{'='*60}")
    print(f"Enrichment complete for: {company_name}")
    if final_state.get("errors"):
        print(f"⚠ Errors encountered: {len(final_state['errors'])}")
        for error in final_state["errors"]:
            print(f"  - {error}")
    else:
        print(f"✓ All agents completed successfully")
    print(f"{'='*60}\n")

    return final_state


# For debugging: Visualize the workflow
def print_workflow():
    """Print the workflow structure"""
    print("\nLead Enrichment Workflow:")
    print("─" * 50)
    print("1. Company Research Agent")
    print("   └─> Gathers company info, funding, growth signals")
    print()
    print("2. Personnel Research Agent")
    print("   └─> Identifies decision makers and contact strategy")
    print()
    print("3. Scoring Agent")
    print("   └─> Calculates lead score with reasoning")
    print()
    print("4. Outreach Generation Agent")
    print("   └─> Creates personalized email and talking points")
    print("─" * 50)


if __name__ == "__main__":
    # For testing
    import asyncio

    async def test_workflow():
        """Test the workflow with a sample lead"""
        result = await enrich_lead(
            lead_id=1,
            company_name="Acme Corp",
            domain="acme.com"
        )

        print("\n" + "="*60)
        print("ENRICHMENT RESULTS")
        print("="*60)

        if result.get("company_data"):
            print(f"\nCompany: {result['company_name']}")
            print(f"Industry: {result['company_data'].get('industry')}")
            print(f"Headcount: {result['company_data'].get('headcount')}")
            print(f"Funding: {result['company_data'].get('funding_stage')}")

        if result.get("personnel_data"):
            print(f"\nDecision Makers: {len(result['personnel_data'])}")
            for person in result['personnel_data']:
                print(f"  - {person['name']}, {person['title']}")

        if result.get("scoring_data"):
            print(f"\nLead Score: {result['scoring_data'].get('overall_score')}/100")
            print(f"Reasoning: {result['scoring_data'].get('reasoning')[:150]}...")

        if result.get("outreach_data"):
            print(f"\nSubject: {result['outreach_data'].get('subject_line')}")
            print(f"Email Preview: {result['outreach_data'].get('email_body')[:150]}...")

    print_workflow()
    asyncio.run(test_workflow())
