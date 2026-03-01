from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from backend.shared.db.session import get_session
from backend.shared.affiliates.models import AffiliateLink
from backend.shared.tools.affiliate_tools import affiliate_discovery
from backend.core_primary.dependencies import get_current_user
from backend.shared.auth.models import User
from pydantic import BaseModel

router = APIRouter()

class CreateAffiliateLinkRequest(BaseModel):
    source_url: str
    affiliate_url: str
    product_name: str
    category: str
    commission_rate: float

@router.get("/links", response_model=List[AffiliateLink])
def list_affiliate_links(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    # Assuming global or per-user links? Prompt says "Affiliate Engine... Scraper that crawls...".
    # Usually affiliate links are global resource or per user.
    # For now, let's return all.
    return session.exec(select(AffiliateLink)).all()

@router.post("/links", response_model=AffiliateLink)
def create_affiliate_link(request: CreateAffiliateLinkRequest, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    link = AffiliateLink(**request.dict())
    session.add(link)
    session.commit()
    session.refresh(link)
    return link

from backend.shared.affiliates.recommendations import RECOMMENDED_PARTNERS, enrich_link_with_recommendation
from sqlalchemy import func
from backend.shared.affiliates.models import AffiliateClick

@router.get("/recommendations")
def get_recommendations(session: Session = Depends(get_session)):
    """Returns enriched affiliate links for the dashboard."""
    links = session.exec(select(AffiliateLink)).all()
    results = []
    for link in links:
        rec = enrich_link_with_recommendation(link.url)
        if rec:
            results.append({
                "id": link.id,
                "url": f"{settings.BACKEND_URL}/a/{link.id}",
                "name": rec.name,
                "who_its_for": rec.who_its_for,
                "why_useful": rec.why_useful,
                "complement_swarm": rec.complement_swarm,
                "icon": rec.icon,
                "clicks": link.clicks_count
            })
    return results

@router.get("/stats")
def get_affiliate_stats(session: Session = Depends(get_session)):
    """Returns aggregate click stats for the admin dashboard."""
    total_clicks = session.exec(select(func.sum(AffiliateLink.clicks_count))).one() or 0
    top_links = session.exec(select(AffiliateLink).order_by(AffiliateLink.clicks_count.desc()).limit(5)).all()
    return {
        "total_clicks": total_clicks,
        "top_performing": [{"name": l.label, "clicks": l.clicks_count} for l in top_links]
    }
