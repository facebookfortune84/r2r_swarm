from typing import Optional, Dict
from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from enum import Enum

class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    role_id: Optional[int] = Field(default=None, foreign_key="rolespec.id")
    goal: str
    description: str
    requested_roles: List[str] = Field(default=[], sa_column=Column(JSON))
    constraints: List[str] = Field(default=[], sa_column=Column(JSON))
    metadata: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    meeting_log: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    
    # role: Optional["RoleSpec"] = Relationship()
