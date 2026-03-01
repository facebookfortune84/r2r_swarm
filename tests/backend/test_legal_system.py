import pytest
from backend.shared.tools.legal_tools import repo_compliance_scanner, legal_doc_generator
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select
from backend.shared.auth.models import User
from backend.shared.roles.models import RoleSpec
from backend.shared.swarm.models import Task, TaskStatus
import os
import asyncio
from unittest.mock import patch, MagicMock

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == "legal_test@example.com")).first()
        if not user:
            user = User(email="legal_test@example.com", password_hash="dummy")
            session.add(user)
            session.commit()
            session.refresh(user)
    return user.id

@pytest.mark.asyncio
async def test_repo_compliance_scanner():
    # Simulate settings presence
    with patch("backend.shared.config.settings.STRIPE_API_KEY", "sk_test_..."), 
         patch("backend.shared.config.settings.GROQ_API_KEY", "gsk_..."):
        
        results = await repo_compliance_scanner()
        assert "Stripe (Payments)" in results["integrations"]
        assert "Groq (AI Inference)" in results["integrations"]
        assert "email" in results["data_collected"]

@pytest.mark.asyncio
async def test_legal_doc_generator():
    context = {
        "brand_info": {"name": "TestCorp", "product": "Swarm", "contact": "legal@test.com"},
        "integrations": ["Stripe", "Gmail"]
    }
    
    result = await legal_doc_generator("privacy", context)
    assert result["status"] == "generated"
    assert os.path.exists(result["path"])
    
    with open(result["path"], "r") as f:
        content = f.read()
        assert "Privacy Policy for TestCorp" in content
        assert "Stripe, Gmail" in content
    
    # Cleanup
    if os.path.exists("legal/privacy.md"):
        os.remove("legal/privacy.md")

@pytest.mark.asyncio
async def test_legal_review_mission(setup_db):
    user_id = setup_db
    from backend.core_primary.api.v1.legal import run_legal_review
    
    with Session(engine) as session:
        user = session.get(User, user_id)
        # Create legal roles for user
        gc = RoleSpec(user_id=user_id, name="General Counsel", department="Legal", description="D", seniority="CXO", playbook="P", tool_ids=["legal_doc_generator", "repo_compliance_scanner"])
        session.add(gc)
        session.commit()
    
    # Mock swarm execution to avoid expensive LLM calls
    with patch("backend.shared.swarm.engine.SovereignSwarm.execute_task", new_callable=AsyncMock) as mock_exec:
        resp = await run_legal_review(current_user=user)
        assert resp["status"] == "completed"
        assert "task_id" in resp
        
from unittest.mock import AsyncMock
