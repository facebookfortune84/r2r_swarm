import requests
from bs4 import BeautifulSoup
from typing import List, Optional, Dict
from backend.shared.tools.base import Tool
from backend.shared.rag.chroma_client import rag_client
from pydantic import BaseModel
import uuid

# --- Models ---

class RAGQueryRequest(BaseModel):
    query: str
    n_results: int = 5
    role_filter: Optional[str] = None # Filter by role tag if present

class RAGIngestTextRequest(BaseModel):
    text: str
    metadata: Dict[str, str] = {}

class RAGIngestUrlRequest(BaseModel):
    url: str
    tags: List[str] = []

class TeachRoleRequest(BaseModel):
    role_name: str
    text_content: str
    source_name: str

# --- Handlers ---

async def rag_query(query: str, n_results: int = 5, role_filter: Optional[str] = None):
    # In a real tool, we need the user_id context.
    user_id = 1 
    
    where = None
    if role_filter:
        where = {"role": role_filter}
        
    results = rag_client.query(user_id=user_id, query_text=query, n_results=n_results, where=where)
    
    context_text = "\n---\n".join(results["documents"][0])
    
    # We return the context and a special instruction for the agent
    return {
        "context": context_text,
        "metadatas": results["metadatas"][0],
        "hallucination_mitigation": "CRITICAL: Answer ONLY from the provided context. If the answer is not in the context, say 'I don't know based on the provided documents.' Do not use outside knowledge."
    }

async def rag_ingest_text(text: str, metadata: Dict[str, str] = {}):
    user_id = 1
    doc_id = str(uuid.uuid4())
    rag_client.upsert_documents(user_id, [text], [metadata], [doc_id])
    return {"status": "success", "doc_id": doc_id}

async def rag_ingest_url(url: str, tags: List[str] = []):
    user_id = 1
    try:
        resp = requests.get(url, timeout=10)
        soup = BeautifulSoup(resp.text, 'html.parser')
        text = soup.get_text(separator="\n", strip=True)[:10000] # Limit size
        
        metadata = {"source": url, "type": "web"}
        if tags:
            metadata["tags"] = ",".join(tags)
            
        doc_id = str(uuid.uuid4())
        rag_client.upsert_documents(user_id, [text], [metadata], [doc_id])
        return {"status": "success", "doc_id": doc_id, "snippet": text[:200]}
    except Exception as e:
        return {"error": str(e)}

async def teach_role(role_name: str, text_content: str, source_name: str):
    user_id = 1
    metadata = {"role": role_name, "source": source_name, "type": "instruction"}
    doc_id = str(uuid.uuid4())
    rag_client.upsert_documents(user_id, [text_content], [metadata], [doc_id])
    return {"status": "success", "message": f"Taught {role_name} new knowledge."}

# --- Tool Definitions ---

rag_tools = [
    Tool(
        id="rag_query",
        name="Knowledge Base Search",
        description="Search the internal knowledge base/RAG for information.",
        input_schema=RAGQueryRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=rag_query,
        tags=["rag", "knowledge"]
    ),
    Tool(
        id="rag_ingest_text",
        name="Save to Memory",
        description="Save a text snippet to long-term memory.",
        input_schema=RAGIngestTextRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=rag_ingest_text,
        tags=["rag", "memory"]
    ),
    Tool(
        id="rag_ingest_url",
        name="Learn from URL",
        description="Scrape a URL and save its content to memory.",
        input_schema=RAGIngestUrlRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=rag_ingest_url,
        tags=["rag", "web"]
    ),
    Tool(
        id="teach_role",
        name="Teach Role",
        description="Add specific instructions or knowledge for a specific role.",
        input_schema=TeachRoleRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=teach_role,
        tags=["rag", "training"]
    )
]
