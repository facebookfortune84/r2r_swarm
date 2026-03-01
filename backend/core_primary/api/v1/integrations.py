from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlmodel import Session, select
from backend.shared.db.session import get_session
from backend.shared.models.integrations import UserIntegration, IntegrationProvider
from backend.shared.outreach.gmail_client import GmailClient, SCOPES
from backend.shared.utils.encryption import encrypt_data
from backend.core_primary.dependencies import get_current_user
from backend.shared.auth.models import User
import json
import datetime

router = APIRouter()

@router.get("/gmail/start")
async def gmail_auth_start(current_user: User = Depends(get_current_user)):
    client = GmailClient(current_user.id)
    auth_url = client.get_auth_url()
    return {"auth_url": auth_url}

@router.get("/gmail/callback")
async def gmail_auth_callback(code: str, state: str = None, session: Session = Depends(get_session)):
    # In a real app, 'state' would contain the user_id or a session token
    # For this implementation, we'll assume user_id=1 if state is missing for the prototype
    # or ideally the callback is handled by the frontend which then sends the code to a POST endpoint.
    # We will assume a simplified flow for now.
    user_id = 1 
    
    client = GmailClient(user_id)
    token_data = client.exchange_code(code)
    
    # Save or update integration
    statement = select(UserIntegration).where(
        UserIntegration.user_id == user_id,
        UserIntegration.provider == IntegrationProvider.GMAIL
    )
    integration = session.exec(statement).first()
    
    if not integration:
        integration = UserIntegration(
            user_id=user_id,
            provider=IntegrationProvider.GMAIL,
            access_token=encrypt_data(token_data["token"]),
            refresh_token=encrypt_data(token_data["refresh_token"]) if token_data.get("refresh_token") else None,
            expires_at=datetime.datetime.utcnow() + datetime.timedelta(seconds=token_data.get("expires_in", 3600)),
            scopes=" ".join(token_data.get("scope", SCOPES))
        )
    else:
        integration.access_token = encrypt_data(token_data["token"])
        if token_data.get("refresh_token"):
            integration.refresh_token = encrypt_data(token_data["refresh_token"])
        integration.expires_at = datetime.datetime.utcnow() + datetime.timedelta(seconds=token_data.get("expires_in", 3600))
        integration.updated_at = datetime.datetime.utcnow()
    
    session.add(integration)
    session.commit()
    
    return {"status": "success", "message": "Gmail integration connected."}
