from typing import List, Optional, Dict, Any
from backend.shared.tools.base import Tool
from pydantic import BaseModel
from backend.shared.rag.chroma_client import rag_client
import requests
from bs4 import BeautifulSoup
import uuid
import logging

logger = logging.getLogger("rag_teach_tools")

# --- Models ---
class RoleTeachRequest(BaseModel):
    role_id: int
    user_id: int
    source_type: str # "text", "url", "file"
    content: str # Text content or URL
    tags: List[str] = []

# --- Handlers ---
async def teach_role_tool(role_id: int, user_id: int, source_type: str, content: str, tags: List[str] = []):
    """Ingest knowledge and link to a specific role."""
    doc_id = str(uuid.uuid4())
    metadata = {
        "role_id": str(role_id),
        "source_type": source_type,
        "type": "role_training",
        "tags": ",".join(tags)
    }
    
    text_to_ingest = content
    if source_type == "url":
        try:
            resp = requests.get(content, timeout=10)
            soup = BeautifulSoup(resp.text, 'html.parser')
            text_to_ingest = soup.get_text(separator="
", strip=True)
            metadata["source_url"] = content
        except Exception as e:
            raise ValueError(f"Failed to scrape URL {content}: {e}")
            
    rag_client.upsert_documents(user_id, [text_to_ingest], [metadata], [doc_id])
    
    return {
        "status": "success",
        "doc_id": doc_id,
        "role_id": role_id,
        "message": f"Knowledge ingested and linked to role {role_id}."
    }

# --- Tool Definitions ---
rag_teach_tools = [
    Tool(
        id="teach_role_knowledge",
        name="Teach Role Knowledge",
        description="Ingest documentation or URLs and link them to a specific role for contextual training.",
        input_schema=RoleTeachRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=teach_role_tool,
        tags=["rag", "training", "roles"]
    )
]
