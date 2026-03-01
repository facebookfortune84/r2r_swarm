import pytest
from backend.shared.roles.role_factory import role_factory
from backend.shared.tools.plugin_manager import plugin_manager
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select
from backend.shared.auth.models import User
from backend.shared.roles.models import RoleSpec
import asyncio

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == "role_test@example.com")).first()
        if not user:
            user = User(email="role_test@example.com", password_hash="dummy")
            session.add(user)
            session.commit()
            session.refresh(user)
    return user.id

@pytest.mark.asyncio
async def test_role_interview_simulation():
    questions = await role_factory.simulate_role_interview("A specialist in quantum computing for cloud security.")
    assert len(questions) >= 3
    assert any("quantum" in q.lower() or "security" in q.lower() or "goals" in q.lower() for q in questions)

@pytest.mark.asyncio
async def test_teach_role_tool(setup_db):
    user_id = setup_db
    # Create a role to teach
    with Session(engine) as session:
        role = RoleSpec(
            user_id=user_id,
            name="Quantum Expert",
            department="Engineering",
            description="Expert",
            seniority="Senior",
            playbook="Play",
            tool_ids=[]
        )
        session.add(role)
        session.commit()
        session.refresh(role)
        role_id = role.id

    result = await plugin_manager.execute_tool(
        "teach_role_knowledge",
        role_id=role_id,
        user_id=user_id,
        source_type="text",
        content="Quantum computers use qubits instead of bits.",
        tags=["quantum", "intro"]
    )
    assert result["status"] == "success"
    assert "doc_id" in result["output"]

@pytest.mark.asyncio
async def test_admin_and_sales_tools(setup_db):
    user_id = setup_db
    
    # Test Health Check
    health = await plugin_manager.execute_tool("system_health_check")
    assert health["status"] == "success"
    assert health["output"]["status"] == "ok"
    
    # Test Lead Prospecting (Mocked output in tool)
    prospects = await plugin_manager.execute_tool("prospect_lead", query="SaaS founders", target_role="CEO", user_id=user_id)
    assert prospects["status"] == "success"
    assert len(prospects["output"]["sample"]) == 2
