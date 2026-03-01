import httpx
import json
import logging
from typing import List, Dict, Any, Optional
from backend.shared.config.settings import settings
from backend.shared.llm.interface import LLMClient

# Setup logging
logger = logging.getLogger("groq_client")
logging.basicConfig(level=settings.LOG_LEVEL)

class GroqClient(LLMClient):
    def __init__(self, api_key: str = settings.GROQ_API_KEY, base_url: str = "https://api.groq.com/openai/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        # Lazy load embeddings to avoid startup overhead if not used
        self._embedder = None

    def _get_embedder(self):
        if not self._embedder:
            try:
                from sentence_transformers import SentenceTransformer
                self._embedder = SentenceTransformer('all-MiniLM-L6-v2')
            except ImportError:
                logger.error("sentence-transformers not installed. Embeddings will fail.")
                raise ImportError("Please install sentence-transformers for local embeddings.")
        return self._embedder

    async def chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        tools: Optional[List[Dict]] = None,
        tool_choice: Optional[str] = None
    ) -> Dict[str, Any]:
        if not model:
            model = settings.fast_model

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens, # Unified for Groq
        }
        
        # Groq supports tools now
        if tools:
            payload["tools"] = tools
            if tool_choice:
                payload["tool_choice"] = tool_choice

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"Groq API Error: {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Groq Client Error: {str(e)}")
            raise

    async def get_embedding(self, text: str) -> List[float]:
        # Groq doesn't host embeddings yet (or reliably). We use local sentence-transformers.
        embedder = self._get_embedder()
        # Ensure synchronous call is handled if running in async loop, 
        # though sentence-transformers is CPU bound.
        # For production, this should be offloaded to a thread or worker.
        embedding = embedder.encode(text).tolist()
        return embedding

# Singleton instance
groq_client = GroqClient()
