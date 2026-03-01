from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from backend.shared.voice.service import voice_service
from backend.shared.auth.utils import decode_access_token
from backend.shared.db.session import get_session
from sqlmodel import Session, select
from backend.shared.auth.models import User

from backend.shared.voice.models import MeetingSession, MeetingParticipant, MeetingStatus
from pydantic import BaseModel
from typing import List, Optional
import datetime

router = APIRouter()

class StartMeetingRequest(BaseModel):
    name: str
    role_ids: List[int]

@router.post("/session/start", response_model=MeetingSession)
def start_meeting_session(request: StartMeetingRequest, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    meeting = MeetingSession(
        user_id=current_user.id,
        name=request.name,
        status=MeetingStatus.ACTIVE,
        started_at=datetime.datetime.utcnow()
    )
    session.add(meeting)
    session.commit()
    session.refresh(meeting)
    
    # Add human participant
    human = MeetingParticipant(session_id=meeting.id, user_id=current_user.id, name=current_user.full_name or "Human", is_agent=False)
    session.add(human)
    
    # Add agents
    for rid in request.role_ids:
        # Verify role exists and belongs to user
        from backend.shared.roles.models import RoleSpec
        role = session.get(RoleSpec, rid)
        if role and role.user_id == current_user.id:
            agent_p = MeetingParticipant(session_id=meeting.id, role_id=rid, name=role.name, is_agent=True)
            session.add(agent_p)
    
    session.commit()
    session.refresh(meeting)
    return meeting

@router.get("/session/{id}/join")
def join_meeting_session(id: int, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    meeting = session.get(MeetingSession, id)
    if not meeting or meeting.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    # Return WS URL or token info
    return {
        "ws_url": f"{settings.BACKEND_URL.replace('http', 'ws')}/ws/voice/{id}",
        "session_id": id,
        "token": "MOCK_SESSION_TOKEN"
    }

@router.post("/interrupt")
async def interrupt_session(session_id: int, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    from backend.shared.voice.service import voice_service
    # Signal service to stop current TTS
    await voice_service.broadcast_event(session_id, {"type": "interrupted", "by": "Human"})
    return {"status": "ok"}

@router.websocket("/ws/voice/{session_id}")
async def voice_endpoint(websocket: WebSocket, session_id: int, token: str):
    payload = decode_access_token(token)
    if not payload:
        await websocket.close(code=1008)
        return
        
    user_email = payload.get("sub")
    with Session(engine) as db:
        user = db.exec(select(User).where(User.email == user_email)).first()
        if not user:
            await websocket.close(code=1008)
            return

        # Delegate to service
        await voice_service.handle_websocket(websocket, session_id, user.id)

