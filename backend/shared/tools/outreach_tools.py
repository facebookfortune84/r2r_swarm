from typing import List, Optional
from backend.shared.tools.base import Tool
from backend.shared.outreach.gmail_client import GmailClient
from backend.shared.models.integrations import UserIntegration, IntegrationProvider
from backend.shared.models.outreach import Lead
from backend.shared.db.session import get_session
from backend.shared.utils.encryption import decrypt_data
from sqlmodel import select
from pydantic import BaseModel
import json

# --- Models ---

class SendEmailRequest(BaseModel):
    to_email: str
    subject: str
    body_html: str
    lead_id: Optional[int] = None

class CheckUnsubscribeRequest(BaseModel):
    email: str

# --- Handlers ---

async def send_email_handler(to_email: str, subject: str, body_html: str, lead_id: Optional[int] = None):
    # Get current user context (hardcoded to 1 for now)
    user_id = 1
    
    session_gen = get_session()
    session = next(session_gen)
    
    try:
        # Check if lead is unsubscribed
        if lead_id:
            lead = session.get(Lead, lead_id)
            if lead and lead.unsubscribed:
                raise ValueError("Lead is unsubscribed.")

        # Get integration
        statement = select(UserIntegration).where(
            UserIntegration.user_id == user_id, 
            UserIntegration.provider == IntegrationProvider.GMAIL,
            UserIntegration.is_active == True
        )
        integration = session.exec(statement).first()
        
        if not integration:
            raise ValueError("Gmail integration not connected.")
        
        # Decrypt tokens
        token_data = {
            "token": decrypt_data(integration.access_token),
            "refresh_token": decrypt_data(integration.refresh_token) if integration.refresh_token else None,
            "token_uri": "https://oauth2.googleapis.com/token",
            "client_id": "CLIENT_ID_PLACEHOLDER",
            "client_secret": "CLIENT_SECRET_PLACEHOLDER",
            "scopes": ["https://www.googleapis.com/auth/gmail.send"]
        }
        
        client = GmailClient(user_id, token_data)
        
        # Add footer
        unsubscribe_link = f"http://localhost:3000/unsubscribe?email={to_email}"
        footer = f"""
        <br><br>
        <hr>
        <p style="font-size: 10px; color: #666;">
        You are receiving this email because we believe it is relevant to your business.<br>
        <a href="{unsubscribe_link}">Unsubscribe</a> | <a href="#">Privacy Policy</a>
        </p>
        """
        full_body = body_html + footer
        
        client.send_email(to_email, subject, full_body)
        return {"status": "sent", "to": to_email}

    finally:
        session.close()


async def check_unsubscribe_handler(email: str):
    session_gen = get_session()
    session = next(session_gen)
    try:
        statement = select(Lead).where(Lead.email == email, Lead.unsubscribed == True)
        lead = session.exec(statement).first()
        return {"unsubscribed": bool(lead)}
    finally:
        session.close()

# --- Tool Definitions ---

outreach_tools = [
    Tool(
        id="send_email",
        name="Send Email via Gmail",
        description="Sends an email using the connected Gmail account, adding a compliant footer.",
        input_schema=SendEmailRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=send_email_handler,
        tags=["outreach", "email"]
    ),
    Tool(
        id="check_unsubscribe",
        name="Check Unsubscribe Status",
        description="Checks if an email is in the suppression list.",
        input_schema=CheckUnsubscribeRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=check_unsubscribe_handler,
        tags=["outreach", "compliance"]
    )
]
