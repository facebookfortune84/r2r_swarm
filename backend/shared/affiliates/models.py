from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime

class AffiliateLink(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    url: str = Field(index=True) # Target affiliate URL
    label: str # Display text or product name
    category: Optional[str] = None
    source_page: str # Page where link was discovered
    clicks_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    clicks: list["AffiliateClick"] = Relationship(back_populates="link")

class AffiliateClick(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    link_id: int = Field(foreign_key="affiliatelink.id")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    referrer: Optional[str] = None
    user_id: Optional[int] = None # If logged in
    campaign_id: Optional[int] = None # If coming from a campaign
    
    link: Optional[AffiliateLink] = Relationship(back_populates="clicks")
