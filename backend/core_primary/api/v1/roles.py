from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from backend.shared.db.session import get_session
from backend.shared.roles.models import RoleSpec, RoleDepartment, RoleSeniority
from backend.shared.roles.role_factory import role_factory
from backend.core_primary.dependencies import get_current_user
from backend.shared.auth.models import User
from pydantic import BaseModel

router = APIRouter()

class GenerateRoleRequest(BaseModel):
    description: str

@router.post("/generate", response_model=RoleSpec)
async def generate_role(request: GenerateRoleRequest, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    try:
        role = await role_factory.create_role_from_description(current_user.id, request.description)
        return role
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=List[RoleSpec])
def list_roles(current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    roles = session.exec(select(RoleSpec).where(RoleSpec.user_id == current_user.id)).all()
    return roles

@router.get("/{role_id}", response_model=RoleSpec)
def get_role(role_id: int, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    role = session.get(RoleSpec, role_id)
    if not role or role.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Role not found")
    return role

@router.post("/", response_model=RoleSpec)
def create_role(role: RoleSpec, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    role.user_id = current_user.id
    session.add(role)
    session.commit()
    session.refresh(role)
    return role

@router.put("/{role_id}", response_model=RoleSpec)
def update_role(role_id: int, role_data: RoleSpec, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    role = session.get(RoleSpec, role_id)
    if not role or role.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Role not found")
    
    role_dict = role_data.dict(exclude_unset=True)
    for key, value in role_dict.items():
        setattr(role, key, value)
    
    session.add(role)
    session.commit()
    session.refresh(role)
    return role

class InterviewRoleRequest(BaseModel):
    description: str

@router.post("/interview")
async def interview_role(request: InterviewRoleRequest):
    """Simulate an interview to clarify role requirements."""
    questions = await role_factory.simulate_role_interview(request.description)
    return {"questions": questions}

@router.post("/{role_id}/tools", response_model=RoleSpec)
def add_tool_to_role(role_id: int, tool_id: str, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    role = session.get(RoleSpec, role_id)
    if not role or role.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Role not found")
    
    if tool_id not in role.tool_ids:
        role.tool_ids.append(tool_id)
        session.add(role)
        session.commit()
        session.refresh(role)
    return role

@router.delete("/{role_id}/tools/{tool_id}", response_model=RoleSpec)
def remove_tool_from_role(role_id: int, tool_id: str, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    role = session.get(RoleSpec, role_id)
    if not role or role.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Role not found")
    
    if tool_id in role.tool_ids:
        role.tool_ids.remove(tool_id)
        session.add(role)
        session.commit()
        session.refresh(role)
    return role

class TeachRoleRequest(BaseModel):
    source_type: str # "text" or "url"
    content: str
    tags: List[str] = []

@router.post("/{role_id}/teach")
async def teach_role_endpoint(role_id: int, request: TeachRoleRequest, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    """Ingest knowledge specifically for this role."""
    role = session.get(RoleSpec, role_id)
    if not role or role.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Role not found")
    
    from backend.shared.tools.plugin_manager import plugin_manager
    result = await plugin_manager.execute_tool(
        "teach_role_knowledge",
        role_id=role_id,
        user_id=current_user.id,
        source_type=request.source_type,
        content=request.content,
        tags=request.tags
    )
    return result

@router.get("/{role_id}/train")
def trigger_training(role_id: int, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    """Simulates a training session based on training_tags."""
    role = session.get(RoleSpec, role_id)
    if not role or role.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Role not found")
    
    return {"status": "trained", "message": f"Agent {role.name} has completed training for {role.training_tags}."}

