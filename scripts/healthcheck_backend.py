import httpx
import asyncio
import sys
import os

URLS = [
    "http://localhost:8001/health", # Primary
    "http://localhost:8002/health", # Secondary
    "http://localhost:80/health",   # Proxy
    "http://localhost:80/api/integrations/status", # Integrations check
    "http://localhost:80/api/v1/swarm/agents/health" # Agents health check
]

async def check_health():
    async with httpx.AsyncClient() as client:
        for url in URLS:
            try:
                resp = await client.get(url, timeout=5)
                if resp.status_code == 200:
                    print(f"[OK] {url}: {resp.json()}")
                else:
                    print(f"[FAIL] {url}: {resp.status_code}")
            except Exception as e:
                print(f"[ERROR] {url}: {e}")

if __name__ == "__main__":
    asyncio.run(check_health())
