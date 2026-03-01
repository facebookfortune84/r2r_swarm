from typing import List, Optional
from backend.shared.tools.base import Tool
from backend.shared.config.settings import settings
from pydantic import BaseModel
from sqlmodel import Session, select
from backend.shared.db.session import engine
from backend.shared.affiliates.models import AffiliateLink
import requests
from bs4 import BeautifulSoup
import re

class AffiliateDiscoveryRequest(BaseModel):
    url: Optional[str] = None # Defaults to settings.AFFILIATE_SOURCE_SITE

class AffiliateScrapeRequest(BaseModel):
    site_url: str = settings.AFFILIATE_SOURCE_SITE

AFFILIATE_PATTERNS = [
    r"ref=", r"aff=", r"click\?", r"partner=", r"utm_medium=affiliate",
    r"amzn\.to", r"bit\.ly", r"go\.", r"shareasale", r"impactradius"
]

async def affiliate_discovery(url: Optional[str] = None):
    target_url = url or settings.AFFILIATE_SOURCE_SITE
    resp = requests.get(target_url, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, 'html.parser')
    
    links = []
    for a in soup.find_all('a', href=True):
        href = a['href']
        label = a.get_text(strip=True) or "Unknown Link"
        
        # Classification
        is_affiliate = any(re.search(pat, href, re.I) for pat in AFFILIATE_PATTERNS)
        
        if is_affiliate:
            links.append({
                "url": href,
                "label": label,
                "category": "Discovered",
                "source_page": target_url
            })
    
    return {"links": links[:50]}

async def affiliate_scraper(site_url: str):
    """Deeply analyze a domain for affiliate programs and links."""
    result = await affiliate_discovery(site_url)
    discovered = result["links"]
    
    with Session(engine) as session:
        for link_data in discovered:
            # Avoid duplicates
            existing = session.exec(select(AffiliateLink).where(AffiliateLink.url == link_data["url"])).first()
            if not existing:
                link = AffiliateLink(**link_data)
                session.add(link)
        session.commit()
    
    return {
        "source": site_url,
        "new_links_count": len(discovered),
        "links": discovered
    }

affiliate_tools = [
    Tool(
        id="affiliate_discovery",
        name="Discover Affiliate Links",
        description="Scrapes the affiliate source site for potential links.",
        input_schema=AffiliateDiscoveryRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=affiliate_discovery,
        tags=["affiliate", "scraping"]
    ),
    Tool(
        id="affiliate_scraper",
        name="Affiliate Engine Scraper",
        description="Deeply analyze a domain for affiliate programs and links.",
        input_schema=AffiliateScrapeRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=affiliate_scraper,
        tags=["affiliate", "engine"]
    )
]

