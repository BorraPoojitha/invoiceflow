import asyncio
import httpx

async def main():
    async with httpx.AsyncClient(timeout=30) as client:
        discovery = await client.get("http://localhost:8000/mcp/.well-known/oauth-authorization-server")
        print("Discovery:", discovery.status_code, discovery.json())
        registration = await client.post("http://localhost:8000/mcp/register", json={
            "redirect_uris": ["http://127.0.0.1:6274/callback"],
            "token_endpoint_auth_method": "none",
            "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"],
            "client_name": "Claude test",
            "scope": "read write",
        })
        print("Registration:", registration.status_code, registration.text)
        registered = registration.json()
        authorize = await client.get("http://localhost:8000/mcp/authorize", params={
            "response_type": "code",
            "client_id": registered["client_id"],
            "redirect_uri": "http://127.0.0.1:6274/callback",
            "state": "oauth-test-state",
            "code_challenge": "dGVzdC1jaGFsbGVuZ2U",
            "code_challenge_method": "S256",
            "scope": "read write",
        }, follow_redirects=False)
        print("Authorize:", authorize.status_code, authorize.headers.get("location"))

asyncio.run(main())
