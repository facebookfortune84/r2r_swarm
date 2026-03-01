from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import httpx
import logging
from backend.shared.config.settings import settings

logger = logging.getLogger("voice_engines")

class VoiceEngine(ABC):
    @abstractmethod
    async def generate_speech(self, text: str, voice_id: str, persona_config: Optional[Dict] = None) -> bytes:
        pass

class ElevenLabsVoiceEngine(VoiceEngine):
    def __init__(self, api_key: str = settings.ELEVENLABS_API_KEY):
        self.api_key = api_key
        self.base_url = "https://api.elevenlabs.io/v1"

    async def generate_speech(self, text: str, voice_id: str, persona_config: Optional[Dict] = None) -> bytes:
        if not self.api_key:
            logger.warning("ElevenLabs API Key missing. Returning empty audio.")
            return b""
            
        url = f"{self.base_url}/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        data = {
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": persona_config.get("stability", 0.5) if persona_config else 0.5,
                "similarity_boost": persona_config.get("similarity_boost", 0.5) if persona_config else 0.5
            }
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=data, headers=headers)
            if response.status_code == 200:
                return response.content
            else:
                logger.error(f"ElevenLabs Error: {response.text}")
                return b""

class NvidiaPersonaVoiceEngine(VoiceEngine):
    """Placeholder for Nvidia Persona integration via custom endpoints."""
    def __init__(self, base_url: str = "https://api.nvidia.com/v1"): # Example
        self.base_url = base_url

    async def generate_speech(self, text: str, voice_id: str, persona_config: Optional[Dict] = None) -> bytes:
        # In a real implementation, this would call Nvidia Riva or Cloud API
        # For now, we will fallback to ElevenLabs or return a mock if configured
        logger.info(f"Nvidia Persona {voice_id} generating speech for: {text[:20]}...")
        # Mocking for now as Nvidia persona typically requires a specific cloud endpoint
        return b"MOCK_NVIDIA_AUDIO"
