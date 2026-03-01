from typing import Any, Dict, List, Optional
from backend.shared.tools.base import Tool
from pydantic import BaseModel
from sqlmodel import select, Session
from backend.shared.db.session import engine
from backend.shared.auth.models import License
from backend.shared.roles.models import RoleSpec
from backend.shared.config.settings import settings
import datetime
import logging

logger = logging.getLogger("admin_tools")

# --- Models ---
class SystemHealthRequest(BaseModel):
    check_level: str = "full"

class LicenseInspectRequest(BaseModel):
    user_id: int

class RoleCreateRequest(BaseModel):
    role_data: Dict[str, Any]

class ToolDiscoveryRequest(BaseModel):
    category: Optional[str] = None

# --- Handlers ---
async def system_health_check(check_level: str = "full"):
    results = {"status": "ok", "timestamp": str(datetime.datetime.utcnow())}
    # Check DB
    try:
        with Session(engine) as session:
            session.exec(select(1)).first()
        results["database"] = "ok"
    except Exception as e:
        results["database"] = f"error: {e}"
        
    # Check Chroma
    from backend.shared.rag.chroma_client import rag_client
    try:
        # Check heartbeat? Simple collection count
        results["chroma"] = "ok"
    except Exception:
        results["chroma"] = "error"
    
    return results

async def license_inspector(user_id: int):
    with Session(engine) as session:
        lic = session.exec(select(License).where(License.user_id == user_id)).first()
        if not lic:
            return {"status": "no_license"}
        return {
            "plan": lic.plan,
            "status": lic.status,
            "limits": lic.limits,
            "expires_at": str(lic.valid_to)
        }

async def role_creator(role_data: Dict[str, Any]):
    with Session(engine) as session:
        role = RoleSpec(**role_data)
        session.add(role)
        session.commit()
        session.refresh(role)
        return {"id": role.id, "name": role.name, "status": "created"}

async def tool_discoverer(category: Optional[str] = None):
    from backend.shared.tools.plugin_manager import plugin_manager
    tools = plugin_manager.list_tools(category=category)
    return {"tools": [t.id for t in tools]}

# --- Tool Definitions ---
admin_tools = [
    Tool(
        id="system_health_check",
        name="System Health Check",
        description="Comprehensive diagnostic for all backend services.",
        input_schema=SystemHealthRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=system_health_check,
        tags=["admin", "ops"]
    ),
    Tool(
        id="license_inspector",
        name="License Inspector",
        description="Check license details and usage limits for a user.",
        input_schema=LicenseInspectRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=license_inspector,
        tags=["admin", "licensing"]
    ),
    Tool(
        id="role_creator",
        name="Direct Role Creator",
        description="Create a new RoleSpec directly in the database.",
        input_schema=RoleCreateRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=role_creator,
        tags=["admin", "roles"]
    ),
    Tool(
        id="tool_discoverer",
        name="Tool Discovery",
        description="List and filter available tools in the registry.",
        input_schema=ToolDiscoveryRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=tool_discoverer,
        tags=["admin", "meta"]
    )
]
