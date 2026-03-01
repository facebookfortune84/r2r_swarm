from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlmodel import Session, select
from backend.shared.db.session import get_session
from backend.shared.affiliates.models import AffiliateLink, AffiliateClick
from datetime import datetime

router = APIRouter()

@router.get("/{link_id}")
def affiliate_redirect(
    link_id: int, 
    request: Request, 
    session: Session = Depends(get_session),
    user_id: Optional[int] = None,
    campaign_id: Optional[int] = None
):
    link = session.get(AffiliateLink, link_id)
    if not link:
        return RedirectResponse(url="/")
        
    # Log click with attribution
    click = AffiliateClick(
        link_id=link.id,
        timestamp=datetime.utcnow(),
        ip_address=request.client.host,
        user_agent=request.headers.get("user-agent"),
        referrer=request.headers.get("referer"),
        user_id=user_id,
        campaign_id=campaign_id
    )
    session.add(click)
    # Increment count
    link.clicks_count += 1
    session.add(link)
    
    session.commit()
    
    return RedirectResponse(url=link.url)
