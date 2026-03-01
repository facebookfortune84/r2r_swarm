import base64
import json
import logging
import httpx
from typing import Optional, Dict
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from email.mime.text import MIMEText
from backend.shared.config.settings import settings

logger = logging.getLogger("gmail_client")

# Scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.send', 'https://www.googleapis.com/auth/gmail.readonly']

class GmailClient:
    def __init__(self, user_id: int, token_data: Optional[Dict] = None):
        self.user_id = user_id
        self.creds = None
        self.stt_model = "distil-whisper-large-v3-en"
        if token_data:
            self.creds = Credentials.from_authorized_user_info(token_data, SCOPES)

    def is_authenticated(self) -> bool:
        return self.creds and self.creds.valid

    def get_auth_url(self) -> str:
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": settings.GMAIL_CLIENT_ID,
                    "client_secret": settings.GMAIL_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=SCOPES,
            redirect_uri=settings.GMAIL_REDIRECT_URI
        )
        auth_url, _ = flow.authorization_url(prompt='consent')
        return auth_url

    def exchange_code(self, code: str) -> Dict:
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": settings.GMAIL_CLIENT_ID,
                    "client_secret": settings.GMAIL_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=SCOPES,
            redirect_uri=settings.GMAIL_REDIRECT_URI
        )
        flow.fetch_token(code=code)
        self.creds = flow.credentials
        return json.loads(self.creds.to_json())

    def send_email(self, to: str, subject: str, body_html: str):
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                raise Exception("Gmail credentials invalid or expired.")

        service = build('gmail', 'v1', credentials=self.creds)
        message = MIMEText(body_html, 'html')
        message['to'] = to
        message['subject'] = subject
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        try:
            message = service.users().messages().send(userId='me', body={'raw': raw}).execute()
            logger.info(f"Email sent to {to}, ID: {message['id']}")
            return message
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            raise e
