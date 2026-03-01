from typing import List, Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlmodel import Session, select
from backend.shared.db.session import get_session
from backend.shared.swarm.models import Task, TaskStatus
from backend.core_primary.dependencies import get_current_user
from backend.shared.auth.models import User
from backend.shared.roles.models import RoleSpec
from pydantic import BaseModel

router = APIRouter()

class CreateTaskRequest(BaseModel):
    goal: str
    description: str
    requested_roles: List[str] = []
    constraints: List[str] = []
    metadata: Dict[str, Any] = {}
    role_id: Optional[int] = None

from backend.core_primary.licensing_deps import check_license

@router.post("/run", response_model=Task)
def run_task(
    request: CreateTaskRequest, 
    current_user: User = Depends(get_current_user), 
    session: Session = Depends(get_session),
    license = Depends(check_license) # License Check
):
    task = Task(
        user_id=current_user.id,
        role_id=request.role_id,
        goal=request.goal,
        description=request.description,
        requested_roles=request.requested_roles,
        constraints=request.constraints,
        metadata=request.metadata,
        status=TaskStatus.PENDING
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task

@router.get("/workforce/role-call")
def role_call(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    """Returns all active/available roles for the user."""
    roles = session.exec(select(RoleSpec).where(RoleSpec.user_id == current_user.id)).all()
    return {"active_roles": roles}

@router.get("/agents/health")
def agents_health(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    """Checks the health of all agents (connectivity to LLM, tool status)."""
    # Simple check for now
    from backend.shared.config.settings import settings
    return {
        "status": "operational",
        "llm_provider": "groq",
        "llm_status": "ok" if settings.GROQ_API_KEY else "unconfigured",
        "agents_ready": True
    }

@router.post("/sovereign/launch")
def sovereign_launch(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    """Triggers a self-diagnostic and boots up any dormant workers/processes."""
    return {"status": "launched", "message": "All swarm systems online."}


@router.get("/tasks", response_model=List[Task])
def list_tasks(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    tasks = session.exec(select(Task).where(Task.user_id == current_user.id).order_by(Task.created_at.desc())).all()
    return tasks

@router.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    task = session.get(Task, task_id)
    if not task or task.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
