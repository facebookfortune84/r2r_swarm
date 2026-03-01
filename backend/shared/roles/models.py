from typing import List, Optional, Dict, Any
from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from enum import Enum

class RoleDepartment(str, Enum):
    EXECUTIVE = "Executive"
    PRODUCT = "Product"
    ENGINEERING = "Engineering"
    MARKETING = "Marketing"
    SALES = "Sales"
    SUPPORT = "Support"
    LEGAL = "Legal"
    FINANCE = "Finance"
    HR = "HR"
    OPERATIONS = "Operations"

class RoleSeniority(str, Enum):
    JUNIOR = "Junior"
    MID = "Mid"
    SENIOR = "Senior"
    LEAD = "Lead"
    PRINCIPAL = "Principal"
    DIRECTOR = "Director"
    VP = "VP"
    CXO = "CXO"

class RoleSpec(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    name: str = Field(index=True)
    department: RoleDepartment
    description: str
    seniority: RoleSeniority
    
    # Store IDs as JSON array: ["file_reader", "web_search", ...]
    tool_ids: List[str] = Field(default=[], sa_column=Column(JSON))
    
    # Permissions as JSON: {"can_deploy": true, "can_spend": false}
    permissions: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    
    # The "Playbook": Step-by-step instructions or patterns
    playbook: str  # Markdown or structured text describing how to perform tasks
    
    # Persona: Tone, style, risk tolerance
    persona: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    
    # Training Tags for RAG context retrieval
    training_tags: List[str] = Field(default=[], sa_column=Column(JSON))
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship to user
    # user: Optional["User"] = Relationship(back_populates="roles")
