import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from backend.shared.config.settings import settings
import logging
from typing import List, Dict, Optional
import os

logger = logging.getLogger("rag")

class RAGClient:
    def __init__(self, persist_directory: str = settings.VECTOR_STORE_PATH):
        # Using simple local persistence
        if not os.path.exists(persist_directory):
            os.makedirs(persist_directory, exist_ok=True)
            
        self.client = chromadb.PersistentClient(path=persist_directory)
        
        # Default embedding function
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

    def get_collection(self, user_id: int):
        # One collection per user for strict multi-tenancy
        collection_name = f"user_{user_id}_docs"
        return self.client.get_or_create_collection(
            name=collection_name, 
            embedding_function=self.embedding_fn
        )

    def upsert_documents(self, user_id: int, documents: List[str], metadatas: List[Dict], ids: List[str]):
        collection = self.get_collection(user_id)
        collection.upsert(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        logger.info(f"Upserted {len(documents)} docs for user {user_id}")

    def query(self, user_id: int, query_text: str, n_results: int = 5, where: Optional[Dict] = None):
        collection = self.get_collection(user_id)
        results = collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where=where
        )
        return results

    def get_document(self, user_id: int, doc_id: str):
        collection = self.get_collection(user_id)
        return collection.get(ids=[doc_id])

    def list_documents(self, user_id: int, where: Optional[Dict] = None):
        collection = self.get_collection(user_id)
        return collection.get(where=where)

    def delete_document(self, user_id: int, doc_id: str):
        collection = self.get_collection(user_id)
        collection.delete(ids=[doc_id])

    def delete_collection(self, user_id: int):
        collection_name = f"user_{user_id}_docs"
        try:
            self.client.delete_collection(collection_name)
        except (ValueError, Exception):
            pass # Already deleted or not found

rag_client = RAGClient()
