import asyncio
import pathlib
from fastmcp import Client
from fastmcp.client.auth import BearerAuth

values = {}
for line in pathlib.Path(r"C:\Users\borra\OneDrive\Desktop\Voloplay\.invoiceflow-production.env").read_text().splitlines():
    if "=" in line:
        key, value = line.split("=", 1)
        values[key] = value

async def main():
    async with Client("https://invoiceflow-28ev.onrender.com/mcp", auth=BearerAuth(values["TEST_TOKEN"])) as client:
        tools = await client.list_tools()
        print("MCP tools:", ", ".join(tool.name for tool in tools))
        result = await client.call_tool("create_invoice", {"data": {
            "client": {"name": "Claude Production Verification", "email": "claude-production@example.com"},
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
        print("MCP create result:", result.data)

asyncio.run(main())
