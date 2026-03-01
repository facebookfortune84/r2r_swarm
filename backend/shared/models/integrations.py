from typing import Optional
from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from enum import Enum

class IntegrationProvider(str, Enum):
    GMAIL = "gmail"
    LINKEDIN = "linkedin"
    SLACK = "slack"
    TWITTER = "twitter"

class UserIntegration(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    provider: IntegrationProvider
    access_token: str # Encrypted
    refresh_token: Optional[str] = None # Encrypted
    expires_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    scopes: str = ""
    is_active: bool = True
    
    # user: Optional["User"] = Relationship(back_populates="integrations")
