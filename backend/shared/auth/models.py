from typing import Optional, List, Dict
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship
from enum import Enum
from pydantic import EmailStr
from sqlalchemy import JSON, Column

class UserRole(str, Enum):
    ADMIN = "admin"
    CUSTOMER = "customer"

class LicenseStatus(str, Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELLED = "cancelled"
    TRIAL = "trial"

class License(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    plan: str = "basic"  # pro, enterprise
    status: LicenseStatus = LicenseStatus.TRIAL
    valid_from: datetime = Field(default_factory=datetime.utcnow)
    valid_to: Optional[datetime] = None
    limits: Dict = Field(default={}, sa_column=Column(JSON)) # max_agents, max_daily_runs
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    user: Optional["User"] = Relationship(back_populates="license")

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    password_hash: str
    full_name: Optional[str] = None
    role: UserRole = UserRole.CUSTOMER
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    license: Optional[License] = Relationship(back_populates="user", sa_relationship_kwargs={"uselist": False})
    
    # We will define other relationships as strings to avoid circular imports if needed, 
    # or import later. For now, let's keep it clean.
