from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from datetime import timedelta
from backend.shared.db.session import get_session
from backend.shared.auth.models import User
from backend.shared.auth.schemas import UserCreate, UserLogin, Token, UserResponse
from backend.shared.auth.utils import get_password_hash, verify_password, create_access_token
from backend.shared.config.settings import settings

router = APIRouter()

@router.post("/signup", response_model=UserResponse)
def signup(user: UserCreate, session: Session = Depends(get_session)):
    db_user = session.exec(select(User).where(User.email == user.email)).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        password_hash=hashed_password,
        full_name=user.full_name
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == form_data.username)).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/refresh", response_model=Token)
def refresh_token(token: str, session: Session = Depends(get_session)):
    # Simple refresh: verify old token and issue new
    # Typically refresh tokens are stored in DB, but JWT allows simple refresh if valid
    # For robust auth, use a stored refresh token
    pass # TODO: Implement refresh token logic if needed
    return {"access_token": "new_token", "token_type": "bearer"} # Placeholder

from backend.core_primary.dependencies import get_current_user

@router.get("/me", response_model=UserResponse)
def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user
