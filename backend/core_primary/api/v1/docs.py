from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from typing import List, Optional, Dict
from backend.shared.rag.ingestion import ingest_file, ingest_url
from backend.shared.rag.chroma_client import rag_client
from backend.core_primary.dependencies import get_current_user
from backend.shared.auth.models import User
from pydantic import BaseModel
import json

router = APIRouter()

class URLIngestRequest(BaseModel):
    url: str
    metadata: Optional[Dict] = {}

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    metadata_json: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user)
):
    metadata = {}
    if metadata_json:
        metadata = json.loads(metadata_json)
    
    content = await file.read()
    ids = await ingest_file(current_user.id, content, file.filename, metadata)
    return {"status": "success", "ids": ids, "filename": file.filename}

@router.post("/url")
async def ingest_url_endpoint(request: URLIngestRequest, current_user: User = Depends(get_current_user)):
    ids = await ingest_url(current_user.id, request.url, request.metadata)
    return {"status": "success", "ids": ids, "url": request.url}

@router.get("/")
def list_documents(role_tag: Optional[str] = None, current_user: User = Depends(get_current_user)):
    where = None
    if role_tag:
        where = {"role": role_tag}
    
    results = rag_client.list_documents(current_user.id, where=where)
    return {"documents": results}

@router.get("/{doc_id}")
def get_document(doc_id: str, current_user: User = Depends(get_current_user)):
    result = rag_client.get_document(current_user.id, doc_id)
    if not result["ids"]:
        raise HTTPException(status_code=404, detail="Document not found")
    return result

@router.delete("/{doc_id}")
def delete_document(doc_id: str, current_user: User = Depends(get_current_user)):
    rag_client.delete_document(current_user.id, doc_id)
    return {"status": "success", "message": f"Document {doc_id} deleted."}
