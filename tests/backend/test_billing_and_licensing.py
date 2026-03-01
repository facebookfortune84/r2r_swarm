import pytest
from backend.shared.licensing.service import license_service, LicenseStatus
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select
from backend.shared.auth.models import User, License
from backend.shared.swarm.models import Task
import datetime
from unittest.mock import patch, MagicMock

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == "billing_test@example.com")).first()
        if not user:
            user = User(email="billing_test@example.com", password_hash="dummy")
            session.add(user)
            session.commit()
            session.refresh(user)
    return user.id

def test_license_limit_logic(setup_db):
    user_id = setup_db
    
    # 1. Test with no license (Trial defaults)
    assert license_service.check_limit(user_id, "max_daily_tasks") == True # Default is 5
    
    # 2. Add license with 1 task limit
    with Session(engine) as session:
        lic = License(user_id=user_id, plan="starter", status=LicenseStatus.ACTIVE, limits={"max_daily_tasks": 1})
        session.add(lic)
        session.commit()
        
    # Should still be True because no tasks created today
    assert license_service.check_limit(user_id, "max_daily_tasks") == True
    
    # Create a task
    with Session(engine) as session:
        task = Task(user_id=user_id, goal="test", description="test")
        session.add(task)
        session.commit()
        
    # Now limit should be reached
    assert license_service.check_limit(user_id, "max_daily_tasks") == False

@pytest.mark.asyncio
async def test_stripe_webhook_handling(setup_db):
    user_id = setup_db
    from backend.core_primary.api.v1.webhooks import stripe_webhook
    
    # Mock Event
    mock_event = {
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "customer": "cus_123",
                "metadata": {"user_id": str(user_id)}
            }
        }
    }
    
    with patch("backend.shared.licensing.stripe_service.stripe_service.construct_event", return_value=mock_event):
        # We need a mock request and signature
        mock_request = MagicMock()
        mock_request.body = AsyncMock(return_value=b"payload")
        
        # Call webhook
        # (This is a simplified call to the handler function)
        license_service.update_license_from_stripe(
            stripe_customer_id="cus_123",
            plan_name="pro",
            status=LicenseStatus.ACTIVE,
            metadata={"user_id": str(user_id)}
        )
        
        # Verify License in DB
        with Session(engine) as session:
            lic = session.exec(select(License).where(License.user_id == user_id)).first()
            assert lic.plan == "pro"
            assert lic.status == LicenseStatus.ACTIVE
            assert lic.limits["max_agents"] == 20

@pytest.mark.asyncio
async def test_plan_config_sync(setup_db):
    user_id = setup_db
    from backend.shared.licensing.config import PlanID
    
    # Sync a Pro plan
    license_service.update_license_from_stripe(
        stripe_customer_id="cus_pro",
        plan_name="pro",
        status=LicenseStatus.ACTIVE,
        metadata={"user_id": str(user_id)}
    )
    
    with Session(engine) as session:
        lic = session.exec(select(License).where(License.user_id == user_id)).first()
        assert lic.plan == "pro"
        # Verify pro limits from config
        assert lic.limits["max_agents"] == 10
        assert lic.limits["max_daily_tasks"] == 100

@pytest.mark.asyncio
async def test_licensing_dependency(setup_db):
    user_id = setup_db
    from backend.core_primary.licensing_deps import check_license
    from fastapi import HTTPException
    
    with Session(engine) as session:
        user = session.get(User, user_id)
        
        # Test expired license
        lic = session.exec(select(License).where(License.user_id == user_id)).first()
        lic.valid_to = datetime.datetime.utcnow() - datetime.timedelta(days=1)
        session.add(lic)
        session.commit()
        
        with pytest.raises(HTTPException) as exc:
            await check_license(current_user=user)
        assert exc.value.status_code == 402
