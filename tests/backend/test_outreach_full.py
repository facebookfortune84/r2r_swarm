import pytest
from backend.shared.outreach.models import Lead, Campaign, Sequence, SequenceStep, CampaignStatus, LeadStatus, CampaignLead
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select
from backend.shared.auth.models import User
from backend.shared.models.integrations import UserIntegration, IntegrationProvider
from backend.shared.utils.encryption import encrypt_data
import datetime
from unittest.mock import MagicMock, patch

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == "outreach_test@example.com")).first()
        if not user:
            user = User(email="outreach_test@example.com", password_hash="dummy")
            session.add(user)
            session.commit()
            session.refresh(user)
            
        # Add integration
        integration = session.exec(select(UserIntegration).where(UserIntegration.user_id == user.id)).first()
        if not integration:
            integration = UserIntegration(
                user_id=user.id,
                provider=IntegrationProvider.GMAIL,
                access_token=encrypt_data("mock_access"),
                refresh_token=encrypt_data("mock_refresh"),
                is_active=True
            )
            session.add(integration)
            session.commit()
            
    return user.id

@pytest.mark.asyncio
async def test_campaign_send_and_unsubscribe(setup_db):
    user_id = setup_db
    
    with Session(engine) as session:
        # 1. Create Lead
        lead = Lead(user_id=user_id, name="Test Lead", email="lead@example.com")
        session.add(lead)
        
        # 2. Create Sequence
        seq = Sequence(user_id=user_id, name="Test Seq")
        session.add(seq)
        session.commit()
        session.refresh(seq)
        
        step = SequenceStep(sequence_id=seq.id, template_subject="Hi!", template_body="Hello {{ name }}", step_order=0)
        session.add(step)
        
        # 3. Create Campaign
        camp = Campaign(user_id=user_id, sequence_id=seq.id, name="Test Camp", status=CampaignStatus.ACTIVE)
        session.add(camp)
        session.commit()
        session.refresh(camp)
        
        cl = CampaignLead(campaign_id=camp.id, lead_id=lead.id)
        session.add(cl)
        session.commit()
        
        lead_id = lead.id
        campaign_id = camp.id

    # 4. Mock Send
    from backend.shared.tools.outreach_tools import send_email_handler
    
    with patch("backend.shared.tools.outreach_tools.GmailClient") as MockClient:
        mock_instance = MockClient.return_value
        mock_instance.send_email.return_value = {"id": "msg_123"}
        
        # We override user_id in send_email_handler for test or assume global context
        # In current impl it's hardcoded to 1. For test, we verify the logic call.
        result = await send_email_handler(to_email="lead@example.com", subject="Test", body_html="<p>Test</p>", lead_id=lead_id)
        assert result["status"] == "sent"
        
    # 5. Unsubscribe
    from backend.core_primary.api.v1.outreach import unsubscribe_lead
    
    with Session(engine) as session:
        resp = unsubscribe_lead(email="lead@example.com", session=session)
        assert resp["status"] == "unsubscribed"
        
        # Verify DB
        updated_lead = session.get(Lead, lead_id)
        assert updated_lead.unsubscribed == True
        
        updated_camp = session.get(Campaign, campaign_id)
        assert updated_camp.unsubscribe_count == 1
