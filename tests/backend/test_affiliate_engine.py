import pytest
from backend.shared.affiliates.models import AffiliateLink, AffiliateClick
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select
from backend.shared.tools.affiliate_tools import affiliate_discovery
import asyncio
from unittest.mock import patch

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    return True

@pytest.mark.asyncio
async def test_affiliate_classification():
    # Mocking requests.get
    with patch("requests.get") as mock_get:
        mock_get.return_value.text = """
        <html>
            <body>
                <a href="https://amazon.com/dp/B001?tag=myaff-20">Amazon Product</a>
                <a href="https://example.com/regular">Regular Link</a>
                <a href="https://partner.network.com/click?id=123">Partner Link</a>
            </body>
        </html>
        """
        mock_get.return_value.status_code = 200
        
        results = await affiliate_discovery("http://test.com")
        links = results["links"]
        
        assert len(links) == 2
        assert any("amazon.com" in l["url"] for l in links)
        assert any("partner.network.com" in l["url"] for l in links)
        assert not any("example.com/regular" in l["url"] for l in links)

@pytest.mark.asyncio
async def test_affiliate_redirect_logging():
    from backend.core_primary.api.redirects import affiliate_redirect
    from fastapi import Request
    
    with Session(engine) as session:
        link = AffiliateLink(url="http://target.com", label="Test", source_page="http://source.com")
        session.add(link)
        session.commit()
        session.refresh(link)
        link_id = link.id
        
    # Mock FastAPI Request
    mock_request = patch("fastapi.Request").start()
    mock_request.client.host = "127.0.0.1"
    mock_request.headers = {"user-agent": "test-agent", "referer": "test-referer"}
    
    with Session(engine) as session:
        # Simulate call
        response = affiliate_redirect(link_id, mock_request, session, user_id=42, campaign_id=99)
        assert response.status_code == 302
        assert response.headers["location"] == "http://target.com"
        
        # Verify click log
        click = session.exec(select(AffiliateClick).where(AffiliateClick.link_id == link_id)).first()
        assert click is not None
        assert click.user_id == 42
        assert click.campaign_id == 99
        
        # Verify link click count
        session.refresh(link)
        assert link.clicks_count == 1
    
    patch.stopall()
