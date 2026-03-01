from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from backend.shared.tools.plugin_manager import plugin_manager
from backend.core_primary.dependencies import get_current_user
from backend.shared.auth.models import User
from pydantic import BaseModel

router = APIRouter()

class ToolDetail(BaseModel):
    id: str
    name: str
    description: str
    tags: List[str]
    input_schema: dict

@router.get("/", response_model=List[ToolDetail])
def list_tools(category: Optional[str] = None, current_user: User = Depends(get_current_user)):
    """List available tools with optional category filtering."""
    tools = plugin_manager.list_tools(category=category)
    return [
        ToolDetail(
            id=t.id,
            name=t.name,
            description=t.description,
            tags=t.tags,
            input_schema=t.input_schema
        ) for t in tools
    ]

@router.get("/{tool_id}", response_model=ToolDetail)
def get_tool_details(tool_id: str, current_user: User = Depends(get_current_user)):
    """Retrieve detailed information about a specific tool."""
    tool = plugin_manager.get_tool(tool_id)
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    
    return ToolDetail(
        id=tool.id,
        name=tool.name,
        description=tool.description,
        tags=tool.tags,
        input_schema=tool.input_schema
    )
