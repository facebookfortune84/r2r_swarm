from typing import List, Optional, Dict
from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from enum import Enum

class MeetingStatus(str, Enum):
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    PAUSED = "paused"
    ENDED = "ended"

class MeetingSession(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    name: str
    status: MeetingStatus = MeetingStatus.SCHEDULED
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    transcript: List[Dict] = Field(default=[], sa_column=Column(JSON)) # List of {"speaker": "Role", "text": "Hello"}
    
    participants: List["MeetingParticipant"] = Relationship(back_populates="session")
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class MeetingParticipant(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="meetingsession.id")
    role_id: Optional[int] = Field(default=None, foreign_key="rolespec.id") # If agent
    user_id: Optional[int] = Field(default=None, foreign_key="user.id") # If human (or just null for guest)
    name: str # Display name
    is_agent: bool = True
    joined_at: datetime = Field(default_factory=datetime.utcnow)
    left_at: Optional[datetime] = None
    
    session: Optional[MeetingSession] = Relationship(back_populates="participants")
