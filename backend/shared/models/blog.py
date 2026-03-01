from typing import Optional, List
from sqlmodel import SQLModel, Field
from datetime import datetime

class BlogPost(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    slug: str = Field(unique=True, index=True)
    excerpt: str
    content: str # Markdown
    author: str = "Realms2Riches Swarm"
    status: str = "draft" # draft, published
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
