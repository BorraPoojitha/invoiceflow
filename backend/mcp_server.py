import os
from fastmcp import FastMCP, Context
from fastmcp.server.auth.providers.jwt import JWTVerifier, StaticTokenVerifier
from fastmcp.server.auth import TokenVerifier, AccessToken

try:
    from .models import InvoiceIn
    from .invoice_service import InvoiceService
except ImportError:
    from models import InvoiceIn
    from invoice_service import InvoiceService

MCP_AUTH_TOKEN=os.getenv("MCP_AUTH_TOKEN")
JWKS=os.getenv("MCP_JWKS_URI")
DEV_USER_ID=os.getenv("DEV_USER_ID","00000000-0000-0000-0000-000000000001")

class InvoiceFlowTokenVerifier(TokenVerifier):
    def __init__(self, static_token: str | None, jwks_uri: str | None, issuer: str | None, audience: str):
        super().__init__(required_scopes=["read"])
        self.static_token = static_token
        self.jwt_verifier = JWTVerifier(jwks_uri=jwks_uri, issuer=issuer, audience=audience, algorithm="ES256") if jwks_uri else None

    async def verify_token(self, token: str) -> AccessToken | None:
        if self.static_token and token == self.static_token:
            return AccessToken(token=token, client_id=DEV_USER_ID, scopes=["read", "write"], claims={"sub": DEV_USER_ID})
        if self.jwt_verifier:
            return await self.jwt_verifier.verify_token(token)
        return None

if JWKS or MCP_AUTH_TOKEN:
    auth = InvoiceFlowTokenVerifier(MCP_AUTH_TOKEN, JWKS, os.getenv("MCP_JWT_ISSUER"), os.getenv("MCP_JWT_AUDIENCE", "authenticated"))
else:
    auth = None

mcp=FastMCP("InvoiceFlow",auth=auth)
service=InvoiceService()

async def get_user_id(ctx: Context) -> str:
    try:
        request=ctx.get_http_request()
        authz=request.headers.get("authorization") if request else None
        if authz and authz.startswith("Bearer "):
            token=authz.split(" ",1)[1]
            if MCP_AUTH_TOKEN and token==MCP_AUTH_TOKEN:
                return DEV_USER_ID
            parts=token.split(".")
            if len(parts)==3:
                import base64, json
                payload=parts[1]+"="*(-len(parts[1])%4)
                claims=json.loads(base64.urlsafe_b64decode(payload).decode("utf-8"))
                subject=claims.get("sub")
                if subject:
                    return subject
        access=getattr(ctx,"access_token",None)
        subject=getattr(access,"subject",None) or getattr(access,"sub",None)
        if subject:
            return subject
    except Exception:
        pass
    raise PermissionError("Authenticated user identity was unavailable")

@mcp.tool
async def create_invoice(ctx: Context, data: InvoiceIn) -> dict:
    """Create and store a draft invoice. Totals are recalculated by the backend."""
    user_id = await get_user_id(ctx)
    try:
        invoice = await service.create(user_id, data)
        return {"id": invoice["id"], "invoice_number": invoice["invoice_number"], "total_amount": invoice["total_amount"], "status": invoice["status"], "dashboard_url": f"{os.getenv('PUBLIC_APP_URL', 'http://localhost:5173')}/dashboard"}
    except Exception as exc:
        return {"error": str(exc)}

@mcp.tool
async def list_invoices(ctx: Context, status: str | None = None) -> dict:
    """List invoices owned by the authenticated user, optionally filtered by status."""
    user_id = await get_user_id(ctx)
    try:
        rows = await service.list(user_id, status)
        return {"count": len(rows), "invoices": rows}
    except Exception as exc:
        return {"error": str(exc)}

@mcp.tool
async def get_invoice(ctx: Context, invoice_id: str) -> dict:
    """Retrieve one owned invoice and its line items."""
    user_id = await get_user_id(ctx)
    invoice = await service.get(user_id, invoice_id)
    return invoice or {"error": "Invoice not found"}

@mcp.tool
async def update_invoice(ctx: Context, invoice_id: str, data: InvoiceIn) -> dict:
    """Replace an owned invoice and recalculate all totals in the backend."""
    user_id = await get_user_id(ctx)
    try:
        return await service.update(user_id, invoice_id, data)
    except KeyError as exc:
        return {"error": str(exc)}
    except Exception as exc:
        return {"error": str(exc)}

@mcp.tool
async def publish_invoice(ctx: Context, invoice_id: str) -> dict:
    """Publish an owned invoice and return a secure public URL."""
    user_id = await get_user_id(ctx)
    try:
        invoice = await service.publish(user_id, invoice_id)
        public_url = f"{os.getenv('PUBLIC_APP_URL', 'http://localhost:5173')}/i/{invoice['public_token']}"
        return {"id": invoice["id"], "status": invoice["status"], "public_url": public_url}
    except KeyError as exc:
        return {"error": str(exc)}

@mcp.tool
async def mark_invoice_paid(ctx: Context, invoice_id: str) -> dict:
    """Mark an owned invoice as paid."""
    user_id = await get_user_id(ctx)
    try:
        invoice = await service.mark_paid(user_id, invoice_id)
        return {"id": invoice["id"], "status": invoice["status"]}
    except KeyError as exc:
        return {"error": str(exc)}
