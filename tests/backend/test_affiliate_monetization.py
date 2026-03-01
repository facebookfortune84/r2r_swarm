import pytest
from backend.shared.tools.affiliate_tools import affiliate_discovery
from backend.shared.affiliates.recommendations import enrich_link_with_recommendation
from backend.shared.affiliates.models import AffiliateLink
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select
from unittest.mock import patch

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    return True

@pytest.mark.asyncio
async def test_classification_and_enrichment():
    # 1. Test Classification logic
    with patch("requests.get") as mock_get:
        mock_get.return_value.text = '<a href="https://elevenlabs.io/?from=r2r">Voice</a>'
        mock_get.return_value.status_code = 200
        
        results = await affiliate_discovery("http://mock.com")
        link = results["links"][0]
        assert "elevenlabs" in link["url"]
        
        # 2. Test Recommendation Enrichment
        rec = enrich_link_with_recommendation(link["url"])
        assert rec is not None
        assert rec.name == "ElevenLabs"
        assert "Voice Meeting" in rec.complement_swarm

@pytest.mark.asyncio
async def test_affiliate_stats_api():
    from backend.core_primary.api.v1.affiliates import get_affiliate_stats
    
    with Session(engine) as session:
        # Create mock links with clicks
        l1 = AffiliateLink(url="http://t1.com/groq", label="Groq", source_page="s", clicks_count=10)
        l2 = AffiliateLink(url="http://t2.com/stripe", label="Stripe", source_page="s", clicks_count=5)
        session.add(l1)
        session.add(l2)
        session.commit()
        
        stats = get_affiliate_stats(session)
        assert stats["total_clicks"] == 15
        assert stats["top_performing"][0]["name"] == "Groq"
