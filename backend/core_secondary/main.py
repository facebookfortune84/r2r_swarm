from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.shared.config.settings import settings
from backend.core_primary.api.v1 import auth, roles, swarm, voice, outreach, affiliates, tools, docs, rag, integrations, billing, webhooks, legal
from backend.core_primary.api import redirects
import logging

logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger("core_secondary")

app = FastAPI(title=settings.PRODUCT_NAME + " (Secondary)", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Reuse routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(roles.router, prefix="/api/v1/roles", tags=["roles"])
app.include_router(swarm.router, prefix="/api/v1/swarm", tags=["swarm"])
app.include_router(tools.router, prefix="/api/v1/tools", tags=["tools"])
app.include_router(docs.router, prefix="/api/v1/docs", tags=["docs"])
app.include_router(rag.router, prefix="/api/v1/rag", tags=["rag"])
app.include_router(integrations.router, prefix="/api/v1/integrations", tags=["integrations"])
app.include_router(voice.router, prefix="/api/v1/voice", tags=["voice"])
app.include_router(outreach.router, prefix="/api/v1/outreach", tags=["outreach"])
app.include_router(billing.router, prefix="/api/v1/billing", tags=["billing"])
app.include_router(webhooks.router, prefix="/api/webhooks", tags=["webhooks"])
app.include_router(legal.router, prefix="/api/v1/legal", tags=["legal"])
app.include_router(affiliates.router, prefix="/api/v1/affiliates", tags=["affiliates"])
app.include_router(redirects.router, prefix="/a", tags=["redirects"])

@app.on_event("startup")
def on_startup():
    logger.info("Core Secondary Started")

@app.get("/health")
def health_check():
    return {"status": "ok", "core": "secondary"}
