import os
import httpx
from fastapi import Header, HTTPException

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

async def get_user_id(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    token = authorization.split(" ", 1)[1]
    if os.getenv("ENVIRONMENT", "development") == "development" and token == os.getenv("MCP_AUTH_TOKEN"):
        return os.getenv("DEV_USER_ID", "00000000-0000-0000-0000-000000000001")
    if not SUPABASE_URL:
        raise HTTPException(status_code=503, detail="Supabase is not configured")
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(f"{SUPABASE_URL}/auth/v1/user", headers={"Authorization": f"Bearer {token}", "apikey": os.getenv("SUPABASE_ANON_KEY", "")})
    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid or expired authentication token")
    return response.json()["id"]
