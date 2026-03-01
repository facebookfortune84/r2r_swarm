from typing import List, Dict, Any, Optional
from backend.shared.tools.base import Tool
from backend.shared.roles.models import RoleSpec, RoleDepartment, RoleSeniority
from backend.shared.auth.models import License
from backend.shared.db.session import get_session
from backend.shared.config.settings import settings
from pydantic import BaseModel
from sqlmodel import select
import datetime

# --- Models ---

class CreateRoleRequest(BaseModel):
    name: str
    department: RoleDepartment
    description: str
    seniority: RoleSeniority
    playbook: str
    tool_ids: List[str]
    training_tags: List[str]
    persona: Dict[str, Any]

class InspectLicenseRequest(BaseModel):
    pass

class RunDiagnosticsRequest(BaseModel):
    check_type: str = "full"

# --- Handlers ---

async def create_role_handler(name: str, department: RoleDepartment, description: str, seniority: RoleSeniority, playbook: str, tool_ids: List[str], training_tags: List[str], persona: Dict[str, Any]):
    user_id = 1 # Hardcoded for now
    session_gen = get_session()
    session = next(session_gen)
    try:
        # Check license limits first (simplified)
        role = RoleSpec(
            user_id=user_id,
            name=name,
            department=department,
            description=description,
            seniority=seniority,
            playbook=playbook,
            tool_ids=tool_ids,
            training_tags=training_tags,
            persona=persona
        )
        session.add(role)
        session.commit()
        session.refresh(role)
        return {"status": "created", "role_id": role.id, "name": role.name}
    except Exception as e:
        session.rollback()
        return {"error": str(e)}
    finally:
        session.close()

async def inspect_license_handler():
    user_id = 1
    session_gen = get_session()
    session = next(session_gen)
    try:
        statement = select(License).where(License.user_id == user_id)
        license_obj = session.exec(statement).first()
        if not license_obj:
            return {"status": "none"}
        return {
            "plan": license_obj.plan,
            "status": license_obj.status,
            "limits": license_obj.limits,
            "valid_until": license_obj.valid_to
        }
    finally:
        session.close()

async def run_diagnostics_handler(check_type: str = "full"):
    # Simple check of connectivity
    results = {
        "database": "unknown",
        "redis": "unknown",
        "llm": "unknown"
    }
    
    # DB Check
    try:
        session_gen = get_session()
        session = next(session_gen)
        session.exec(select(1)).first()
        results["database"] = "ok"
        session.close()
    except Exception as e:
        results["database"] = f"failed: {e}"

    # LLM Check (simulated)
    try:
        # Import here to avoid circular
        from backend.shared.llm.groq_client import groq_client
        # Don't actually call if expensive, just check init
        if settings.GROQ_API_KEY:
            results["llm"] = "configured"
        else:
            results["llm"] = "missing_key"
    except Exception as e:
        results["llm"] = f"failed: {e}"

    return results

# --- Tool Definitions ---

meta_tools = [
    Tool(
        id="create_role",
        name="Hire New Agent",
        description="Create a new AI employee (Role) with specific skills.",
        input_schema=CreateRoleRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=create_role_handler,
        tags=["meta", "management"]
    ),
    Tool(
        id="inspect_license",
        name="Check Usage Limits",
        description="Check current plan limits and usage.",
        input_schema=InspectLicenseRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=inspect_license_handler,
        tags=["meta", "billing"]
    ),
    Tool(
        id="run_diagnostics",
        name="System Health Check",
        description="Run self-diagnostics on the platform.",
        input_schema=RunDiagnosticsRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=run_diagnostics_handler,
        tags=["meta", "ops"]
    )
]
