from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional, Dict, Any
from backend.shared.rag.chroma_client import rag_client
from backend.core_primary.dependencies import get_current_user
from backend.shared.auth.models import User
from backend.shared.roles.models import RoleSpec
from sqlmodel import Session, select
from backend.shared.db.session import get_session
from pydantic import BaseModel
import logging

router = APIRouter()
logger = logging.getLogger("rag_api")

class RAGQueryRequest(BaseModel):
    query: str
    n_results: int = 5
    scope: str = "user" # global, user, workspace, role
    role_id: Optional[int] = None
    workspace_id: Optional[str] = None

@router.post("/query")
async def rag_query_endpoint(
    request: RAGQueryRequest, 
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Execute a scoped RAG query."""
    where = {}
    
    if request.scope == "role" and request.role_id:
        role = session.get(RoleSpec, request.role_id)
        if role and role.user_id == current_user.id:
            # Match role or any of its training tags in metadata
            # Chroma "where" supports $or
            role_tags = role.training_tags or []
            if role_tags:
                where["$or"] = [{"role": role.name}] + [{"tags": {"$contains": tag}} for tag in role_tags]
            else:
                where["role"] = role.name
        else:
            raise HTTPException(status_code=404, detail="Role not found or access denied.")
            
    elif request.scope == "workspace" and request.workspace_id:
        where["workspace_id"] = request.workspace_id
    
    # Simple user-level isolation is handled by get_collection(user_id) in rag_client
    # If scope is "global" (system level), we'd need a separate system user_id
    user_id = current_user.id
    if request.scope == "global":
        user_id = 0 # Assume 0 is system user_id for shared docs
        
    results = rag_client.query(user_id=user_id, query_text=request.query, n_results=request.n_results, where=where if where else None)
    
    return {
        "query": request.query,
        "results": results["documents"][0],
        "metadatas": results["metadatas"][0],
        "ids": results["ids"][0]
    }
