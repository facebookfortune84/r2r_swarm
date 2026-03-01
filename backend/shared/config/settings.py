from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, List, Dict
import os

class Settings(BaseSettings):
    # Core & Brand
    BRAND_NAME: str = "Realms2Riches"
    PRODUCT_NAME: str = "Realms2Riches Swarm"
    ENV: str = "production"
    LOG_LEVEL: str = "INFO"
    GEMINI_SANDBOX: bool = False

    # URLs
    BACKEND_URL: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:3000"
    MARKETING_SITE_URL: str = "http://localhost:3000"
    BLOG_FRONTEND_URL: Optional[str] = None
    WORDPRESS_SITE_URL: Optional[str] = None
    AFFILIATE_SOURCE_SITE: str = "https://www.realmstoriches.xyz"

    # Database & Storage
    DATABASE_URL: str
    POSTGRES_DB: str = "r2r_swarm"
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PASSWORD: str
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    REDIS_URL: str = "redis://redis:6379"
    VECTOR_STORE_PATH: str = "./chroma_db"
    RAG_CHUNK_SIZE: int = 1000
    RAG_CHUNK_OVERLAP: int = 100
    
    # Security
    ENCRYPTION_KEY: str
    ARG_ENCRYPTION_KEY: str
    REALM_FORGE_API_KEY: Optional[str] = None
    REALM_MASTER_KEY: Optional[str] = None
    JWT_SECRET_KEY: str = "CHANGEME_THIS_IS_UNSAFE"
    JWT_ALGORITHM: str = "HS256"
    FRONTEND_SESSION_SECRET: str = "CHANGEME_TOO"

    # LLM (Groq Primary)
    GROQ_API_KEY: str
    LLM_BACKEND: str = "groq"
    # Mapping for requested env vars
    FAST_LLM_MODEL: str = "llama3-8b-8192"
    SMART_LLM_MODEL: str = "llama3-70b-8192"
    LLM_MODEL_FAST: Optional[str] = None
    LLM_MODEL_SMART: Optional[str] = None
    
    @property
    def fast_model(self) -> str:
        return self.LLM_MODEL_FAST or self.FAST_LLM_MODEL

    @property
    def smart_model(self) -> str:
        return self.LLM_MODEL_SMART or self.SMART_LLM_MODEL

    AI_GATEWAY_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None # Present but MUST NOT be used in runtime.


    # Integrations: Stripe
    STRIPE_API_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None

    # Integrations: Email (SMTP & Gmail API)
    SMTP_SERVER: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASS: Optional[str] = None
    IMAP_SERVER: Optional[str] = None
    IMAP_USER: Optional[str] = None
    IMAP_PASS: Optional[str] = None
    CONTACT_EMAIL: str = "support@example.com"
    SUPPORT_DISPLAY_NAME: str = "Support Team"
    SUPPORT_DISPLAY_EMAIL: str = "support@example.com"
    GMAIL_CLIENT_ID: Optional[str] = None
    GMAIL_CLIENT_SECRET: Optional[str] = None
    GMAIL_REDIRECT_URI: Optional[str] = None

    # Integrations: Voice (ElevenLabs + Nvidia)
    ELEVENLABS_API_KEY: Optional[str] = None
    
    # Integrations: Social / Marketing
    FACEBOOK_APP_ID: Optional[str] = None
    FACEBOOK_APP_SECRET: Optional[str] = None
    FACEBOOK_BUSINESS_ID: Optional[str] = None
    FACEBOOK_CLIENT_ID: Optional[str] = None
    FACEBOOK_PAGE_ID: Optional[str] = None
    FACEBOOK_PAGE_TOKEN: Optional[str] = None
    FACEBOOK_USER_ID: Optional[str] = None
    FACEBOOK_USER_TOKEN: Optional[str] = None
    FACEBOOK_USER_TOKEN_LONG: Optional[str] = None
    LINKEDIN_ACCESS_TOKEN: Optional[str] = None
    LINKEDIN_CLIENT_ID: Optional[str] = None
    LINKEDIN_CLIENT_SECRET: Optional[str] = None
    LINKEDIN_PROFILE_URN: Optional[str] = None
    LINKEDIN_REFRESH_TOKEN: Optional[str] = None
    LINEAR_API_KEY: Optional[str] = None
    SPOTIFY_PIXEL_ID: Optional[str] = None
    SPOTIFY_EVENTS_CONFIG: Optional[str] = "{}"

    # Integrations: Wordpress
    WORDPRESS_APPLICATION_PASSWORD: Optional[str] = None
    WORDPRESS_CLIENT_SECRET: Optional[str] = None
    WORDPRESS_USERNAME: Optional[str] = None

    # Integrations: Google/Github
    GOOGLE_API_KEY: Optional[str] = None
    GITHUB_REPO: Optional[str] = None
    GITHUB_TOKEN: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=".env.prod", 
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
