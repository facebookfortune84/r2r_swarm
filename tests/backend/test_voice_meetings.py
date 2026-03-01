import pytest
from backend.shared.voice.models import MeetingSession, MeetingParticipant, MeetingStatus
from backend.shared.db.session import engine, init_db
from sqlmodel import Session, select
from backend.shared.auth.models import User
from backend.shared.roles.models import RoleSpec
from unittest.mock import AsyncMock, patch
import datetime

@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    with Session(engine) as session:
        user = session.exec(select(User).where(User.email == "voice_test@example.com")).first()
        if not user:
            user = User(email="voice_test@example.com", password_hash="dummy")
            session.add(user)
            session.commit()
            session.refresh(user)
        
        role = RoleSpec(user_id=user.id, name="Voice Agent", department="Support", description="Voice", seniority="Mid", playbook="P", tool_ids=[])
        session.add(role)
        session.commit()
    return user.id, role.id

@pytest.mark.asyncio
async def test_meeting_session_creation(setup_db):
    user_id, role_id = setup_db
    from backend.core_primary.api.v1.voice import start_meeting_session, StartMeetingRequest
    
    with Session(engine) as session:
        user = session.get(User, user_id)
        request = StartMeetingRequest(name="Voice Meeting", role_ids=[role_id])
        meeting = start_meeting_session(request, current_user=user, session=session)
        
        assert meeting.name == "Voice Meeting"
        assert meeting.status == MeetingStatus.ACTIVE
        assert len(meeting.participants) == 2 # 1 Human + 1 Agent

@pytest.mark.asyncio
async def test_voice_turn_execution(setup_db):
    user_id, role_id = setup_db
    from backend.shared.voice.service import voice_service
    
    # Mock TTS and LLM
    with patch("backend.shared.voice.service.ElevenLabsVoiceEngine") as MockTTS, 
         patch("backend.shared.voice.service.SovereignSwarm") as MockSwarm:
        
        mock_tts = MockTTS.return_value
        mock_tts.generate_speech.return_value = b"AUDIO_DATA"
        
        mock_swarm = MockSwarm.return_value
        mock_agent = AsyncMock()
        mock_agent.role.name = "Voice Agent"
        mock_agent.role.persona = {}
        mock_agent.run.return_value = "Hello, I am speaking."
        mock_swarm.get_agent.return_value = mock_agent
        
        # Test run_agent_turn
        # Note: We need a mock session_id. 
        # The broadcast_event will be a no-op as active_connections will be empty.
        await voice_service.run_agent_turn(session_id=1, user_id=user_id, role_id=role_id, input_text="Hello")
        
        assert mock_agent.run.called
        assert mock_tts.generate_speech.called
