import os
import asyncio
import pathlib
import httpx
from fastmcp import Client
from fastmcp.client.auth import BearerAuth

ROOT = pathlib.Path(__file__).resolve().parents[1]
vals = {}
for line in (ROOT / "backend" / ".env").read_text().splitlines():
    if "=" in line:
        key, value = line.split("=", 1)
        vals[key] = value.strip()

async def main():
    async with httpx.AsyncClient(timeout=30) as http:
        email = os.environ["INVOICEFLOW_TEST_EMAIL"]
        password = os.environ["INVOICEFLOW_TEST_PASSWORD"]
        login = await http.post(
            f"{vals['SUPABASE_URL']}/auth/v1/token?grant_type=password",
            headers={"apikey": vals["SUPABASE_ANON_KEY"]},
            json={"email": email, "password": password},
        )
        if login.status_code >= 400:
            admin = await http.post(
                f"{vals['SUPABASE_URL']}/auth/v1/admin/users",
                headers={"apikey": vals["SUPABASE_SERVICE_ROLE_KEY"], "Authorization": f"Bearer {vals['SUPABASE_SERVICE_ROLE_KEY']}"},
                json={"email": email, "password": password, "email_confirm": True, "user_metadata": {"full_name": "InvoiceFlow Final Test", "business_name": "InvoiceFlow Demo"}},
            )
            print("Create reviewer:", admin.status_code)
            login = await http.post(
                f"{vals['SUPABASE_URL']}/auth/v1/token?grant_type=password",
                headers={"apikey": vals["SUPABASE_ANON_KEY"]},
                json={"email": email, "password": password},
            )
        login.raise_for_status()
        token = login.json()["access_token"]

    async with Client("https://invoiceflow-28ev.onrender.com/mcp", auth=BearerAuth(token)) as client:
        tools = await client.list_tools()
        print("MCP tools:", ", ".join(tool.name for tool in tools))
        created = await client.call_tool("create_invoice", {"data": {
            "client": {"name": "Claude End-to-End Verification", "email": "e2e@example.com"},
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
            "notes": "Thank you for your business.",
            "payment_instructions": "Please pay by the due date."
        }})
        print("MCP create:", created.data)

asyncio.run(main())
