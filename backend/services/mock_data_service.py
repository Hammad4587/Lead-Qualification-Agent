"""
Mock data service for generating realistic company and personnel data.
Uses deterministic randomization based on company name for consistent results.
"""

import random
from typing import Dict, List, Any


# Mock data constants
MOCK_INDUSTRIES = [
    "SaaS", "FinTech", "E-commerce", "Healthcare", "Manufacturing",
    "Enterprise Software", "Cybersecurity", "Marketing Tech", "HR Tech",
    "Data Analytics", "AI/ML", "EdTech", "Real Estate Tech"
]

MOCK_FUNDING_STAGES = [
    "Seed", "Series A", "Series B", "Series C", "Series D", "Public", "Bootstrapped"
]

MOCK_TECH_STACKS = [
    ["Salesforce", "HubSpot", "AWS", "Zendesk"],
    ["Microsoft Dynamics", "Azure", "Power BI", "Teams"],
    ["Google Workspace", "Google Cloud", "Tableau", "Slack"],
    ["SAP", "Oracle", "IBM Cloud", "ServiceNow"],
    ["Custom CRM", "AWS", "Snowflake", "Intercom"],
    ["Pipedrive", "DigitalOcean", "Looker", "Front"],
]

MOCK_LOCATIONS = [
    "San Francisco, CA", "New York, NY", "Austin, TX", "Seattle, WA",
    "Boston, MA", "Chicago, IL", "Los Angeles, CA", "Denver, CO",
    "Atlanta, GA", "Miami, FL", "Portland, OR", "Remote-First"
]

MOCK_TITLES = [
    "VP of Sales", "Chief Revenue Officer", "Director of Business Development",
    "VP of Marketing", "Chief Marketing Officer", "Head of Sales",
    "Director of Sales", "VP of Customer Success", "Chief Growth Officer",
    "Director of Revenue Operations", "VP of Enterprise Sales"
]

MOCK_DEPARTMENTS = ["Sales", "Marketing", "Business Development", "Revenue Operations"]

MOCK_FIRST_NAMES = [
    "Sarah", "Michael", "Jennifer", "David", "Lisa", "Robert",
    "Emily", "James", "Jessica", "John", "Amanda", "William",
    "Ashley", "Christopher", "Melissa", "Daniel", "Michelle", "Matthew"
]

MOCK_LAST_NAMES = [
    "Johnson", "Williams", "Brown", "Davis", "Miller", "Wilson",
    "Moore", "Taylor", "Anderson", "Thomas", "Jackson", "White",
    "Harris", "Martin", "Thompson", "Garcia", "Martinez", "Robinson"
]

COMPANY_DESCRIPTIONS = {
    "SaaS": "Leading cloud-based software solution provider helping businesses streamline operations and drive growth through innovative technology.",
    "FinTech": "Revolutionary financial technology company transforming how businesses manage payments, lending, and financial operations.",
    "E-commerce": "Fast-growing online retail platform connecting customers with unique products and exceptional shopping experiences.",
    "Healthcare": "Healthcare technology innovator improving patient outcomes through data-driven solutions and modern infrastructure.",
    "Manufacturing": "Advanced manufacturing company leveraging automation and smart technology to optimize production processes.",
    "Enterprise Software": "Enterprise software leader providing mission-critical solutions for large organizations worldwide.",
    "Cybersecurity": "Cutting-edge cybersecurity firm protecting businesses from evolving threats with AI-powered security solutions.",
    "Marketing Tech": "Marketing technology platform empowering brands to create personalized customer experiences at scale.",
    "HR Tech": "Human resources technology company revolutionizing talent management and employee engagement.",
    "Data Analytics": "Data analytics platform helping organizations turn raw data into actionable business insights.",
    "AI/ML": "Artificial intelligence company building next-generation machine learning solutions for enterprise applications.",
    "EdTech": "Educational technology platform transforming how students learn and educators teach in the digital age.",
    "Real Estate Tech": "Property technology company modernizing real estate transactions and property management."
}


def _get_seeded_random(company_name: str) -> random.Random:
    """
    Create a deterministic Random instance seeded by company name.
    This ensures the same company always gets the same mock data.
    """
    seed = abs(hash(company_name)) % (10 ** 8)
    return random.Random(seed)


def generate_company_data(company_name: str, domain: str = "") -> Dict[str, Any]:
    """
    Generate mock company enrichment data based on company name.

    Args:
        company_name: Name of the company
        domain: Company domain (optional, not used in current implementation)

    Returns:
        Dictionary containing company enrichment data
    """
    rng = _get_seeded_random(company_name)

    industry = rng.choice(MOCK_INDUSTRIES)
    headcount = rng.choice([
        rng.randint(50, 200),      # Small
        rng.randint(200, 500),     # Medium
        rng.randint(500, 2000),    # Large
        rng.randint(2000, 10000),  # Enterprise
    ])

    funding_stage = rng.choice(MOCK_FUNDING_STAGES)

    # Funding amount correlates with stage
    funding_multipliers = {
        "Seed": (0.5, 3),
        "Series A": (3, 15),
        "Series B": (15, 50),
        "Series C": (50, 150),
        "Series D": (150, 500),
        "Public": (500, 5000),
        "Bootstrapped": (0, 0)
    }
    min_funding, max_funding = funding_multipliers.get(funding_stage, (5, 50))
    funding_amount = rng.uniform(min_funding, max_funding) * 1_000_000 if funding_stage != "Bootstrapped" else 0

    # Founded year (last 5-20 years)
    founded_year = 2025 - rng.randint(5, 20)

    location = rng.choice(MOCK_LOCATIONS)
    description = COMPANY_DESCRIPTIONS.get(industry, "Innovative technology company transforming the industry.")

    # Growth signals - higher probability for well-funded companies
    hiring_probability = 0.7 if funding_stage in ["Series B", "Series C", "Series D"] else 0.4
    funding_recent_probability = 0.6 if funding_stage in ["Series A", "Series B", "Series C"] else 0.2
    expansion_probability = 0.5 if headcount > 500 else 0.3

    growth_signals = {
        "hiring": rng.random() < hiring_probability,
        "funding_recent": rng.random() < funding_recent_probability,
        "expansion": rng.random() < expansion_probability,
        "new_product_launch": rng.random() < 0.3
    }

    tech_stack = rng.choice(MOCK_TECH_STACKS)

    return {
        "headcount": headcount,
        "funding_stage": funding_stage,
        "funding_amount": round(funding_amount, 2),
        "founded_year": founded_year,
        "location": location,
        "description": description,
        "growth_signals": growth_signals,
        "tech_stack": tech_stack,
        "industry": industry
    }


def generate_personnel(company_name: str, headcount: int, industry: str = None) -> List[Dict[str, Any]]:
    """
    Generate mock personnel (decision makers) based on company characteristics.

    Args:
        company_name: Name of the company
        headcount: Number of employees (determines number of decision makers)
        industry: Company industry (optional, affects titles)

    Returns:
        List of personnel dictionaries
    """
    rng = _get_seeded_random(company_name + "_personnel")

    # Number of decision makers scales with company size
    if headcount < 200:
        num_personnel = 1
    elif headcount < 1000:
        num_personnel = 2
    else:
        num_personnel = 3

    personnel = []
    used_titles = set()

    for i in range(num_personnel):
        # Ensure unique titles
        available_titles = [t for t in MOCK_TITLES if t not in used_titles]
        if not available_titles:
            break

        title = rng.choice(available_titles)
        used_titles.add(title)

        # Determine department based on title
        if "Sales" in title or "Revenue" in title or "Business Development" in title:
            department = "Sales"
        elif "Marketing" in title:
            department = "Marketing"
        elif "Growth" in title:
            department = "Business Development"
        else:
            department = rng.choice(MOCK_DEPARTMENTS)

        first_name = rng.choice(MOCK_FIRST_NAMES)
        last_name = rng.choice(MOCK_LAST_NAMES)
        name = f"{first_name} {last_name}"

        # LinkedIn URL (mock)
        linkedin_url = f"https://linkedin.com/in/{first_name.lower()}{last_name.lower()}"

        # Recent job change - less common
        recent_job_change = rng.random() < 0.15

        personnel.append({
            "name": name,
            "title": title,
            "department": department,
            "linkedin_url": linkedin_url,
            "recent_job_change": recent_job_change
        })

    return personnel


def generate_buying_signals(company_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate buying signals based on company data.
    This is a helper function that can be used by agents.

    Args:
        company_data: Company enrichment data

    Returns:
        Dictionary of buying signals with urgency indicators
    """
    signals = {}
    urgency_score = 0

    growth_signals = company_data.get("growth_signals", {})

    if growth_signals.get("hiring"):
        signals["active_hiring"] = True
        urgency_score += 25

    if growth_signals.get("funding_recent"):
        signals["recent_funding"] = True
        urgency_score += 30

    if growth_signals.get("expansion"):
        signals["geographic_expansion"] = True
        urgency_score += 20

    if growth_signals.get("new_product_launch"):
        signals["new_product"] = True
        urgency_score += 15

    # Company size signals
    headcount = company_data.get("headcount", 0)
    if headcount > 1000:
        signals["enterprise_scale"] = True
        urgency_score += 10

    signals["urgency_score"] = min(urgency_score, 100)
    signals["high_intent"] = urgency_score >= 50

    return signals
