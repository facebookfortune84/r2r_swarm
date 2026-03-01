from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from backend.shared.db.session import get_session
from backend.shared.models.blog import BlogPost

router = APIRouter()

@router.get("/posts", response_model=List[BlogPost])
def list_blog_posts(session: Session = Depends(get_session)):
    """Returns all published blog posts."""
    statement = select(BlogPost).where(BlogPost.status == "published").order_by(BlogPost.created_at.desc())
    return session.exec(statement).all()

@router.get("/posts/{slug}", response_model=BlogPost)
def get_blog_post(slug: str, session: Session = Depends(get_session)):
    """Retrieve a specific blog post by slug."""
    statement = select(BlogPost).where(BlogPost.slug == slug)
    post = session.exec(statement).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post
