import asyncio
import base64
import hashlib
import secrets
import pathlib
import httpx
from fastmcp import Client
from fastmcp.client.auth import BearerAuth

ROOT = pathlib.Path(r"C:\Users\borra\OneDrive\Desktop\Voloplay")
vals = {}
for line in (ROOT / "backend" / ".env").read_text().splitlines():
    if "=" in line:
        key, value = line.split("=", 1)
        vals[key] = value.strip()

async def main():
    async with httpx.AsyncClient(timeout=45, follow_redirects=False) as http:
        registration = await http.post("https://invoiceflow-28ev.onrender.com/mcp/register", json={
            "redirect_uris": ["https://claude.ai/api/mcp/auth_callback"],
            "token_endpoint_auth_method": "none",
            "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"],
            "client_name": "Claude end-to-end test",
            "scope": "read write",
        })
        registration.raise_for_status()
        registered = registration.json()

        verifier = secrets.token_urlsafe(64)[:128]
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
        authorize = await http.get("https://invoiceflow-28ev.onrender.com/mcp/authorize", params={
            "response_type": "code",
            "client_id": registered["client_id"],
            "redirect_uri": "https://claude.ai/api/mcp/auth_callback",
            "state": "claude-e2e-state",
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "scope": "read write",
        })
        location = authorize.headers["location"]
        state = location.split("oauth_state=", 1)[1]

        email = "invoiceflow-oauth-final@example.com"
        password = "InvoiceFlow-OAuth-Final-2026!"
        login = await http.post(
            f"{vals['SUPABASE_URL']}/auth/v1/token?grant_type=password",
            headers={"apikey": vals["SUPABASE_ANON_KEY"]},
            json={"email": email, "password": password},
        )
        if login.status_code >= 400:
            await http.post(
                f"{vals['SUPABASE_URL']}/auth/v1/admin/users",
                headers={"apikey": vals["SUPABASE_SERVICE_ROLE_KEY"], "Authorization": f"Bearer {vals['SUPABASE_SERVICE_ROLE_KEY']}"},
                json={"email": email, "password": password, "email_confirm": True, "user_metadata": {"full_name": "Claude OAuth Reviewer", "business_name": "InvoiceFlow OAuth Demo"}},
            )
            login = await http.post(
                f"{vals['SUPABASE_URL']}/auth/v1/token?grant_type=password",
                headers={"apikey": vals["SUPABASE_ANON_KEY"]},
                json={"email": email, "password": password},
            )
        login.raise_for_status()
        supabase_token = login.json()["access_token"]

        complete = await http.post(
            "https://invoiceflow-28ev.onrender.com/oauth/authorize/complete",
            params={"state": state},
            headers={"Authorization": f"Bearer {supabase_token}"},
        )
        print("OAuth complete:", complete.status_code)
        complete.raise_for_status()
        callback = complete.json()["redirect_uri"]
        code = callback.split("code=", 1)[1].split("&", 1)[0]

        token_response = await http.post("https://invoiceflow-28ev.onrender.com/mcp/token", data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": "https://claude.ai/api/mcp/auth_callback",
            "client_id": registered["client_id"],
            "code_verifier": verifier,
        })
        print("OAuth token:", token_response.status_code, token_response.text)
        token_response.raise_for_status()
        mcp_token = token_response.json()["access_token"]

    async with Client("https://invoiceflow-28ev.onrender.com/mcp", auth=BearerAuth(mcp_token)) as mcp:
        tools = await mcp.list_tools()
        print("OAuth MCP tools:", ", ".join(tool.name for tool in tools))
        created = await mcp.call_tool("create_invoice", {"data": {
            "client": {"name": "Claude OAuth Invoice", "email": "oauth@example.com"},
            "issue_date": "2026-12-11",
            "due_date": "2026-12-26",
            "currency": "INR",
            "line_items": [
                {"description": "UI design", "quantity": 1, "unit_price": 10000},
                {"description": "Frontend development", "quantity": 1, "unit_price": 20000},
                {"description": "Deployment", "quantity": 1, "unit_price": 5000}
            ],
            "tax_percent": 18,
            "discount_amount": 0,
            "notes": "Created through Claude-compatible OAuth MCP.",
            "payment_instructions": "Please pay by the due date.",
        }})
        print("OAuth MCP create:", created.data)

asyncio.run(main())
