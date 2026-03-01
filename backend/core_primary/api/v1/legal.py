from fastapi import APIRouter, Depends, HTTPException
from backend.shared.swarm.engine import SovereignSwarm
from backend.shared.roles.models import RoleSpec
from backend.shared.db.session import get_session
from sqlmodel import Session, select
from backend.core_primary.dependencies import get_current_user
from backend.shared.auth.models import User
from typing import List, Dict, Any
import os

router = APIRouter()

@router.post("/review")
async def run_legal_review(current_user: User = Depends(get_current_user)):
    """Triggers a swarm mission where legal agents scan and update platform docs."""
    swarm = SovereignSwarm(current_user.id)
    
    # Identify legal agents
    session_gen = get_session()
    session = next(session_gen)
    try:
        legal_roles = session.exec(select(RoleSpec).where(
            RoleSpec.user_id == current_user.id,
            RoleSpec.department == "Legal"
        )).all()
        
        if not legal_roles:
            return {"status": "error", "message": "No legal agents found in workforce."}
            
        role_ids = [r.id for r in legal_roles]
        
        from backend.shared.swarm.models import Task, TaskStatus
        task = Task(
            user_id=current_user.id,
            goal="Update platform legal documentation.",
            description="Scan the current codebase and configuration to identify all data processing activities and third-party integrations. Generate updated Terms of Service, Privacy Policy, and Email Policy in Markdown format. Save them to the /legal directory.",
            requested_roles=["General Counsel", "Compliance Officer"],
            status=TaskStatus.PENDING
        )
        
        session.add(task)
        session.commit()
        
        # In a real app, this would be handled by the worker.
        # We trigger the execute_task manually here for the "Legal Review" action.
        await swarm.execute_task(task)
        
        return {"status": "completed", "task_id": task.id, "result": task.result}
    finally:
        session.close()

@router.get("/{doc_type}")
def get_legal_doc(doc_type: str):
    """Serves a generated legal document by type (terms, privacy, email-policy, dpa)."""
    file_path = f"legal/{doc_type}.md"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Document not found. Run /review first.")
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    return {"type": doc_type, "content": content}
