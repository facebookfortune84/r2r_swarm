from typing import List, Optional, Dict, Any
from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from enum import Enum

class LeadStatus(str, Enum):
    NEW = "new"
    CONTACTED = "contacted"
    OPENED = "opened"
    CLICKED = "clicked"
    REPLIED = "replied"
    CONVERTED = "converted"
    UNSUBSCRIBED = "unsubscribed"
    BOUNCED = "bounced"

class Lead(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    name: str
    company: Optional[str] = None
    email: str = Field(index=True)
    role: Optional[str] = None
    website: Optional[str] = None
    status: LeadStatus = LeadStatus.NEW
    source: str = "manual"
    tags: List[str] = Field(default=[], sa_column=Column(JSON))
    unsubscribed: bool = False
    metadata: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # user: Optional["User"] = Relationship(back_populates="leads")
    campaign_leads: List["CampaignLead"] = Relationship(back_populates="lead")

class Sequence(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    name: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    steps: List["SequenceStep"] = Relationship(back_populates="sequence")
    campaigns: List["Campaign"] = Relationship(back_populates="sequence")

class SequenceStep(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sequence_id: int = Field(foreign_key="sequence.id")
    template_subject: str
    template_body: str  # Jinja2 template
    wait_days: int = 0  # Days to wait after previous step
    step_order: int
    
    sequence: Optional[Sequence] = Relationship(back_populates="steps")

class CampaignStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"

class Campaign(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    sequence_id: Optional[int] = Field(foreign_key="sequence.id")
    name: str
    status: CampaignStatus = CampaignStatus.DRAFT
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    # Stats
    sent_count: int = 0
    open_count: int = 0
    reply_count: int = 0
    unsubscribe_count: int = 0
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    sequence: Optional[Sequence] = Relationship(back_populates="campaigns")
    campaign_leads: List["CampaignLead"] = Relationship(back_populates="campaign")

class CampaignLead(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    campaign_id: int = Field(foreign_key="campaign.id")
    lead_id: int = Field(foreign_key="lead.id")
    current_step: int = 0
    next_action_at: Optional[datetime] = None
    status: str = "pending" # active, completed, failed
    
    campaign: Optional[Campaign] = Relationship(back_populates="campaign_leads")
    lead: Optional[Lead] = Relationship(back_populates="campaign_leads")
