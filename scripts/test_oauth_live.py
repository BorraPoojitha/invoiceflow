import asyncio
import httpx

async def main():
    async with httpx.AsyncClient(timeout=30) as client:
        registration = await client.post("https://invoiceflow-28ev.onrender.com/mcp/register", json={
            "redirect_uris": ["https://claude.ai/api/mcp/auth_callback"],
            "token_endpoint_auth_method": "none",
            "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"],
            "client_name": "Claude",
            "scope": "read write",
        })
        print("DCR:", registration.status_code, registration.text)
        if registration.status_code == 201:
            registered = registration.json()
            authorize = await client.get("https://invoiceflow-28ev.onrender.com/mcp/authorize", params={
                "response_type": "code",
                "client_id": registered["client_id"],
                "redirect_uri": "https://claude.ai/api/mcp/auth_callback",
                "state": "claude-live-test-state",
                "code_challenge": "dGVzdC1jaGFsbGVuZ2U",
                "code_challenge_method": "S256",
                "scope": "read write",
            }, follow_redirects=False)
            print("Authorize:", authorize.status_code, authorize.headers.get("location"))

asyncio.run(main())
