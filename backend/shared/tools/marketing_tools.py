import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from backend.shared.tools.base import Tool
from pydantic import BaseModel
try:
    from duckduckgo_search import DDGS
except ImportError:
    DDGS = None

# --- Models ---

class LeadDiscoveryRequest(BaseModel):
    query: str
    num_results: int = 10

class LeadEnrichmentRequest(BaseModel):
    website_url: str

class LeadScoringRequest(BaseModel):
    lead_data: Dict[str, str]

# --- Handlers ---

async def lead_discovery(query: str, num_results: int = 10):
    if not DDGS:
        raise ImportError("duckduckgo_search not installed.")
    
    with DDGS() as ddgs:
        results = [r for r in ddgs.text(query, max_results=num_results)]
    
    return {"leads": results}

async def lead_enrichment(website_url: str):
    resp = requests.get(website_url, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, 'html.parser')
    
    # Extract meta description
    meta_desc = soup.find("meta", attrs={"name": "description"})
    description = meta_desc["content"] if meta_desc else "No description found."
    
    # Extract title
    title = soup.title.string if soup.title else "No title"
    
    # Extract potential emails (simple regex)
    import re
    text = soup.get_text()
    emails = list(set(re.findall(r"[a-z0-9\.\-+_]+@[a-z0-9\.\-+_]+\.[a-z]+", text, re.I)))
    
    return {
        "title": title,
        "description": description,
        "emails_found": emails[:5]
    }


async def lead_scoring(lead_data: Dict[str, str]):
    score = 0
    reasons = []
    
    # Simple heuristic scoring
    if "email" in lead_data:
        score += 20
        reasons.append("Has email")
    if "company" in lead_data:
        score += 10
        reasons.append("Has company name")
    if "linkedin" in lead_data.get("socials", ""):
        score += 15
        reasons.append("Has LinkedIn")
    
    role = lead_data.get("role", "").lower()
    if any(x in role for x in ["vp", "director", "head", "chief", "founder"]):
        score += 30
        reasons.append("High value role")
        
    return {"score": score, "reasons": reasons}

# --- Tool Definitions ---

marketing_tools = [
    Tool(
        id="lead_discovery",
        name="Find Leads",
        description="Search the web for potential leads matching criteria.",
        input_schema=LeadDiscoveryRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=lead_discovery,
        tags=["marketing", "search"]
    ),
    Tool(
        id="lead_enrichment",
        name="Enrich Lead",
        description="Scrape a company website to find details.",
        input_schema=LeadEnrichmentRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=lead_enrichment,
        tags=["marketing", "scraping"]
    ),
    Tool(
        id="lead_scoring",
        name="Score Lead",
        description="Calculate a quality score for a lead.",
        input_schema=LeadScoringRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=lead_scoring,
        tags=["marketing", "logic"]
    )
]
