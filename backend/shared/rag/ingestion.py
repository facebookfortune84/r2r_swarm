import io
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional, Any
from backend.shared.config.settings import settings
from backend.shared.rag.chroma_client import rag_client
import uuid
import logging

# Optional: pypdf for PDF processing
try:
    import pypdf
except ImportError:
    pypdf = None

logger = logging.getLogger("ingestion")

def chunk_text(text: str, chunk_size: int = settings.RAG_CHUNK_SIZE, overlap: int = settings.RAG_CHUNK_OVERLAP) -> List[str]:
    """Splits text into overlapping chunks of a given size."""
    if not text:
        return []
    
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += (chunk_size - overlap)
        
    return chunks

async def ingest_file(user_id: int, file_content: bytes, filename: str, metadata: Dict[str, Any] = {}) -> List[str]:
    """Ingest a file (PDF, TXT, MD) into ChromaDB."""
    text = ""
    ext = filename.split(".")[-1].lower()
    
    if ext == "pdf":
        if pypdf:
            reader = pypdf.PdfReader(io.BytesIO(file_content))
            text = "
".join([page.extract_text() for page in reader.pages if page.extract_text()])
        else:
            logger.error("pypdf not installed, cannot process PDF.")
            raise ImportError("pypdf is required for PDF ingestion.")
    elif ext in ["txt", "md"]:
        text = file_content.decode("utf-8", errors="ignore")
    else:
        raise ValueError(f"Unsupported file extension: {ext}")

    chunks = chunk_text(text)
    ids = [str(uuid.uuid4()) for _ in range(len(chunks))]
    metadatas = []
    for _ in range(len(chunks)):
        m = metadata.copy()
        m.update({"filename": filename, "type": ext})
        metadatas.append(m)
        
    rag_client.upsert_documents(user_id, chunks, metadatas, ids)
    return ids

async def ingest_url(user_id: int, url: str, metadata: Dict[str, Any] = {}) -> List[str]:
    """Ingest content from a URL."""
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Basic cleanup: remove script/style
        for s in soup(["script", "style"]):
            s.decompose()
            
        text = soup.get_text(separator="
", strip=True)
        chunks = chunk_text(text)
        ids = [str(uuid.uuid4()) for _ in range(len(chunks))]
        metadatas = []
        for _ in range(len(chunks)):
            m = metadata.copy()
            m.update({"source_url": url, "type": "url", "title": soup.title.string if soup.title else ""})
            metadatas.append(m)
            
        rag_client.upsert_documents(user_id, chunks, metadatas, ids)
        return ids
    except Exception as e:
        logger.error(f"Failed to ingest URL {url}: {e}")
        raise e
