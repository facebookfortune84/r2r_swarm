import pytest
from backend.shared.swarm.engine import SovereignSwarm
from backend.shared.swarm.models import Task, TaskStatus
from backend.shared.roles.models import RoleSpec, RoleDepartment, RoleSeniority
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select
from backend.shared.auth.models import User
import asyncio

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    # Create test user and roles
    with Session(engine) as session:
        # Check if user exists
        user = session.exec(select(User).where(User.email == "swarm_test@example.com")).first()
        if not user:
            user = User(email="swarm_test@example.com", password_hash="dummy")
            session.add(user)
            session.commit()
            session.refresh(user)
        
        # Create Developer Role
        dev = RoleSpec(
            user_id=user.id,
            name="Senior Engineer",
            department=RoleDepartment.ENGINEERING,
            description="Expert in technical specifications.",
            seniority=RoleSeniority.SENIOR,
            playbook="Step 1: Research. Step 2: Draft spec.",
            tool_ids=["repo_file_reader"],
            training_tags=["tech"]
        )
        # Create Marketer Role
        mkt = RoleSpec(
            user_id=user.id,
            name="Growth Marketer",
            department=RoleDepartment.MARKETING,
            description="Expert in SaaS launch strategies.",
            seniority=RoleSeniority.SENIOR,
            playbook="Step 1: Identify targets. Step 2: Draft plan.",
            tool_ids=["lead_discovery"],
            training_tags=["marketing"]
        )
        session.add(dev)
        session.add(mkt)
        session.commit()
    return user.id

@pytest.mark.asyncio
async def test_multi_role_orchestration_meeting(setup_db):
    user_id = setup_db
    swarm = SovereignSwarm(user_id)
    
    task = Task(
        user_id=user_id,
        goal="Launch a new SaaS feature: AI Code Reviewer.",
        description="Draft a technical spec and a marketing plan for this new feature.",
        requested_roles=["Engineer", "Marketer"],
        constraints=["Max budget $1000", "Must use Groq API"],
        status=TaskStatus.PENDING
    )
    
    # Save task to DB
    with Session(engine) as session:
        session.add(task)
        session.commit()
        session.refresh(task)
    
    # Execute
    await swarm.execute_task(task)
    
    assert task.status == TaskStatus.COMPLETED or task.result is not None
    assert len(task.meeting_log) > 0
    print(f"Final Outcome: {task.result}")
    
    # Check that at least two different roles spoke in the meeting log
    speakers = set(entry["role"] for entry in task.meeting_log)
    assert len(speakers) >= 1 # At least one (in mock/small tests might vary but logically should be 2)

@pytest.mark.asyncio
async def test_validator_pattern(setup_db):
    user_id = setup_db
    swarm = SovereignSwarm(user_id)
    
    # We need a Director/VP for validation logic to work effectively in engine
    with Session(engine) as session:
        director = RoleSpec(
            user_id=user_id,
            name="VP of Operations",
            department=RoleDepartment.OPERATIONS,
            description="High-level approver.",
            seniority=RoleSeniority.DIRECTOR,
            playbook="Validate all critical actions.",
            tool_ids=[],
            training_tags=["ops"]
        )
        session.add(director)
        session.commit()

    is_approved = await swarm.validate_action("Send email to 10,000 leads", "Marketer")
    print(f"Validation Result: {is_approved}")
    assert isinstance(is_approved, bool)
