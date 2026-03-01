import asyncio
import base64
import json
import logging
from typing import Optional
from fastapi import WebSocket, WebSocketDisconnect
from backend.shared.config.settings import settings
from backend.shared.llm.groq_client import groq_client
import httpx

logger = logging.getLogger("voice_service")

from backend.shared.voice.engines import ElevenLabsVoiceEngine, NvidiaPersonaVoiceEngine
from backend.shared.swarm.engine import SovereignSwarm
from backend.shared.voice.models import MeetingSession, MeetingStatus
from backend.shared.db.session import engine
from backend.shared.config.settings import settings
import httpx
from sqlmodel import Session, select
import asyncio
import base64
import json
import logging
from typing import Dict, List, Optional
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger("voice_service")

class VoiceService:
    def __init__(self):
        self.elevenlabs = ElevenLabsVoiceEngine()
        self.nvidia = NvidiaPersonaVoiceEngine()
        self.stt_model = "distil-whisper-large-v3-en"
        self.active_connections: Dict[int, List[WebSocket]] = {} # session_id -> list[websocket]
        self.current_speaker: Dict[int, Optional[str]] = {} # session_id -> current role name
        self.interrupt_flags: Dict[int, asyncio.Event] = {} # session_id -> event

    def _get_interrupt_flag(self, session_id: int) -> asyncio.Event:
        if session_id not in self.interrupt_flags:
            self.interrupt_flags[session_id] = asyncio.Event()
        return self.interrupt_flags[session_id]

    async def transcribe_audio(self, audio_bytes: bytes) -> str:
        if not settings.GROQ_API_KEY:
            return ""

        files = {'file': ('audio.wav', audio_bytes, 'audio/wav')}
        data = {'model': self.stt_model}
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/audio/transcriptions",
                headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
                files=files,
                data=data
            )
            if response.status_code == 200:
                return response.json().get("text", "")
            else:
                logger.error(f"STT Error: {response.text}")
                return ""

    async def broadcast_event(self, session_id: int, event: Dict):
        if session_id in self.active_connections:
            for ws in self.active_connections[session_id]:
                try:
                    await ws.send_json(event)
                except Exception:
                    continue

    async def run_agent_turn(self, session_id: int, user_id: int, role_id: int, input_text: str):
        """Run a single agent's turn and stream audio to the meeting."""
        swarm = SovereignSwarm(user_id)
        agent = await swarm.get_agent(role_id)
        if not agent: return

        # 1. Update speaker status
        self.current_speaker[session_id] = agent.role.name
        await self.broadcast_event(session_id, {"type": "speaking", "role": agent.role.name})

        # 2. Get LLM response
        response_text = await agent.run(input_text, max_steps=1)
        
        # 3. Check for interrupt during LLM/TTS
        flag = self._get_interrupt_flag(session_id)
        if flag.is_set():
            logger.info(f"Turn for {agent.role.name} interrupted.")
            return

        # 4. TTS
        # Default voice ID for agents if not in persona
        voice_id = agent.role.persona.get("voice_id", "21m00Tcm4TlvDq8ikWAM")
        audio_content = await self.elevenlabs.generate_speech(response_text, voice_id, agent.role.persona)
        
        if audio_content:
            await self.broadcast_event(session_id, {
                "type": "audio",
                "role": agent.role.name,
                "data": base64.b64encode(audio_content).decode(),
                "text": response_text
            })

        self.current_speaker[session_id] = None
        await self.broadcast_event(session_id, {"type": "speaking", "role": None})

    async def handle_websocket(self, websocket: WebSocket, session_id: int, user_id: int):
        await websocket.accept()
        if session_id not in self.active_connections:
            self.active_connections[session_id] = []
        self.active_connections[session_id].append(websocket)
        
        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                if message["type"] == "audio":
                    # Human input (Barge-in / Speaking)
                    flag = self._get_interrupt_flag(session_id)
                    flag.set() # Interrupt current agent
                    
                    audio_bytes = base64.b64decode(message["data"])
                    text = await self.transcribe_audio(audio_bytes)
                    
                    if text:
                        await self.broadcast_event(session_id, {"type": "transcript", "role": "Human", "text": text})
                        flag.clear() # Resume and start agent response
                        
                        # Fetch meeting session to find agent participants
                        with Session(engine) as db:
                            meeting = db.get(MeetingSession, session_id)
                            if meeting:
                                # Simple: the first agent responds to human
                                agents = [p for p in meeting.participants if p.is_agent]
                                if agents:
                                    asyncio.create_task(self.run_agent_turn(session_id, user_id, agents[0].role_id, text))
                
                elif message["type"] == "interrupt":
                    logger.info("Human manually interrupted via UI.")
                    self._get_interrupt_flag(session_id).set()
                    await self.broadcast_event(session_id, {"type": "interrupted", "by": "Human"})

        except WebSocketDisconnect:
            self.active_connections[session_id].remove(websocket)
            logger.info(f"User disconnected from meeting {session_id}")

voice_service = VoiceService()


voice_service = VoiceService()
