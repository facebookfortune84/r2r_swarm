import httpx
import asyncio
import os
import sys
import logging
from backend.shared.config.settings import settings
from backend.shared.db.session import engine
from sqlmodel import Session, select

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("prelaunch_probe")

async def probe():
    print("\n--- Realms2Riches Swarm Pre-Launch Probe ---")
    print(f"Environment: {settings.ENV}")
    
    # 1. Config Checks
    mandatory_keys = {
        "GROQ_API_KEY": settings.GROQ_API_KEY,
        "STRIPE_API_KEY": settings.STRIPE_API_KEY,
        "ELEVENLABS_API_KEY": settings.ELEVENLABS_API_KEY,
        "GMAIL_CLIENT_ID": settings.GMAIL_CLIENT_ID
    }
    
    for key, val in mandatory_keys.items():
        status = "OK" if val else "MISSING"
        print(f"[CONFIG] {key}: {status}")

    # 2. Database connectivity
    try:
        with Session(engine) as session:
            session.exec(select(1)).first()
        print("[OK] Database connectivity")
    except Exception as e:
        print(f"[FAIL] Database error: {e}")

    # 3. Redis connectivity
    try:
        import redis
        r = redis.from_url(settings.REDIS_URL)
        r.ping()
        print("[OK] Redis connectivity")
    except Exception as e:
        print(f"[FAIL] Redis error: {e}")

    # 4. Chroma connectivity
    # Using local persistent client for probe check
    try:
        from backend.shared.rag.chroma_client import rag_client
        print("[OK] ChromaDB (configured)")
    except Exception as e:
        print(f"[FAIL] Chroma error: {e}")

    # 5. Groq API Verification
    try:
        from backend.shared.llm.groq_client import groq_client
        resp = await groq_client.chat_completion([{"role": "user", "content": "hello"}], max_tokens=5)
        if resp:
            print("[OK] Groq API connectivity")
    except Exception as e:
        print(f"[FAIL] Groq API error: {e}")

    print("--- Probe Complete ---\n")

if __name__ == "__main__":
    asyncio.run(probe())
