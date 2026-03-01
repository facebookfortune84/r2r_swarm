from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from backend.shared.config.settings import settings
from backend.shared.db.session import init_db
from backend.core_primary.api.v1 import auth, roles, swarm, voice, outreach, affiliates, tools, docs, rag, integrations, billing, webhooks, legal, blog
from backend.core_primary.api import redirects

# Initialize logging
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger("core_primary")

app = FastAPI(title=settings.PRODUCT_NAME, version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In prod, restricted
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(roles.router, prefix="/api/v1/roles", tags=["roles"])
app.include_router(swarm.router, prefix="/api/v1/swarm", tags=["swarm"])
app.include_router(tools.router, prefix="/api/v1/tools", tags=["tools"])
app.include_router(docs.router, prefix="/api/v1/docs", tags=["docs"])
app.include_router(rag.router, prefix="/api/v1/rag", tags=["rag"])
app.include_router(integrations.router, prefix="/api/v1/integrations", tags=["integrations"])
app.include_router(voice.router, prefix="/api/v1/voice", tags=["voice"]) # Unified prefix
app.include_router(outreach.router, prefix="/api/v1/outreach", tags=["outreach"])
app.include_router(billing.router, prefix="/api/v1/billing", tags=["billing"])
app.include_router(webhooks.router, prefix="/api/webhooks", tags=["webhooks"])
app.include_router(legal.router, prefix="/api/v1/legal", tags=["legal"])
app.include_router(blog.router, prefix="/api/v1/blog", tags=["blog"])
app.include_router(affiliates.router, prefix="/api/v1/affiliates", tags=["affiliates"])
app.include_router(redirects.router, prefix="/a", tags=["redirects"])

from backend.shared.roles.seeder import RoleSeeder

@app.on_event("startup")
def on_startup():
    init_db()
    RoleSeeder.seed(user_id=1) # Default admin/system user seeding
    logger.info("Core Primary Started with seeded roles")

@app.get("/health")
def health_check():
    return {"status": "ok", "core": "primary"}

@app.get("/api/integrations/status")
def integration_status():
    return {
        "groq": "configured" if settings.GROQ_API_KEY else "missing",
        "elevenlabs": "configured" if settings.ELEVENLABS_API_KEY else "missing",
        "gmail": "configured" if settings.GMAIL_CLIENT_ID else "missing",
        "stripe": "configured" if settings.STRIPE_API_KEY else "missing"
    }
