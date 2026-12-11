import os
import secrets
import time
import base64
from pathlib import Path
from dotenv import load_dotenv
from fastmcp import FastMCP, Context
from fastmcp.server.auth import TokenVerifier
from fastmcp.server.auth.auth import OAuthProvider, ClientRegistrationOptions, RevocationOptions
from mcp.server.auth.provider import AccessToken, AuthorizationCode, AuthorizationParams, AuthorizeError, RefreshToken, TokenError, construct_redirect_uri
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken
from mcp.server.auth.middleware.auth_context import get_access_token
from fastmcp.server.auth.providers.jwt import JWTVerifier, StaticTokenVerifier

load_dotenv(Path(__file__).with_name('.env'))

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

class InvoiceFlowOAuthProvider(OAuthProvider):
    def __init__(self, base_url: str, static_token: str | None, jwks_uri: str | None, issuer: str | None, audience: str):
        super().__init__(
            base_url=base_url,
            issuer_url=base_url,
            service_documentation_url=os.getenv("PUBLIC_APP_URL", "http://localhost:5173"),
            client_registration_options=ClientRegistrationOptions(enabled=True, valid_scopes=["read", "write"], default_scopes=["read"]),
            revocation_options=RevocationOptions(enabled=True),
            required_scopes=["read"],
        )
        self.static_token = static_token
        self.jwt_verifier = JWTVerifier(jwks_uri=jwks_uri, issuer=issuer, audience=audience, algorithm="ES256") if jwks_uri else None
        self.clients: dict[str, OAuthClientInformationFull] = {}
        self.pending: dict[str, tuple[OAuthClientInformationFull, AuthorizationParams]] = {}
        self.auth_codes: dict[str, AuthorizationCode] = {}
        self.auth_code_users: dict[str, str] = {}
        self.access_tokens: dict[str, AccessToken] = {}
        self.refresh_tokens: dict[str, RefreshToken] = {}

    async def get_client(self, client_id: str):
        return self.clients.get(client_id)

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        if client_info.client_id is None:
            client_info.client_id = f"claude-{secrets.token_hex(16)}"
        if client_info.scope:
            requested = set(client_info.scope.split())
            invalid = requested - {"read", "write"}
            if invalid:
                raise ValueError("Requested OAuth scope is not supported")
        self.clients[client_info.client_id] = client_info

    async def authorize(self, client: OAuthClientInformationFull, params: AuthorizationParams) -> str:
        if client.client_id is None:
            raise AuthorizeError(error="invalid_client", error_description="Client ID is required")
        if client.redirect_uris and params.redirect_uri not in client.redirect_uris:
            raise AuthorizeError(error="invalid_request", error_description="Invalid redirect_uri")
        state = params.state or secrets.token_urlsafe(24)
        self.pending[state] = (client, params)
        frontend = os.getenv("PUBLIC_APP_URL", "http://localhost:5173").rstrip("/")
        return f"{frontend}/login?oauth_state={state}"

    async def complete_authorization(self, state: str, user_id: str) -> str:
        pending = self.pending.pop(state, None)
        if pending is None:
            raise ValueError("Authorization request expired or is invalid")
        client, params = pending
        if client.client_id is None:
            raise ValueError("OAuth client ID is missing")
        scopes = params.scopes or ["read"]
        scopes = [scope for scope in scopes if scope in {"read", "write"}] or ["read"]
        code = secrets.token_urlsafe(32)
        auth_code = AuthorizationCode(
            code=code,
            scopes=scopes,
            expires_at=time.time() + 300,
            client_id=client.client_id,
            code_challenge=params.code_challenge,
            redirect_uri=params.redirect_uri,
            redirect_uri_provided_explicitly=params.redirect_uri_provided_explicitly,
            resource=params.resource,
        )
        self.auth_codes[code] = auth_code
        self.auth_code_users[code] = user_id
        return construct_redirect_uri(str(params.redirect_uri), code=code, state=state)

    async def load_authorization_code(self, client: OAuthClientInformationFull, authorization_code: str):
        code = self.auth_codes.get(authorization_code)
        if code is None or code.client_id != client.client_id or code.expires_at < time.time():
            return None
        return code

    async def exchange_authorization_code(self, client: OAuthClientInformationFull, authorization_code: AuthorizationCode) -> OAuthToken:
        if authorization_code.code not in self.auth_codes:
            raise TokenError("invalid_grant", "Authorization code not found or already used")
        del self.auth_codes[authorization_code.code]
        user_id = self.auth_code_users.pop(authorization_code.code, None)
        if user_id is None:
            raise TokenError("invalid_grant", "Authorization code is missing user identity")
        access_token = f"oauth.{base64.urlsafe_b64encode(user_id.encode('utf-8')).decode('ascii').rstrip('=')}.{secrets.token_urlsafe(48)}"
        refresh_token = secrets.token_urlsafe(48)
        expires_at = int(time.time() + 3600)
        self.access_tokens[access_token] = AccessToken(
            token=access_token,
            client_id=client.client_id or "",
            scopes=authorization_code.scopes,
            expires_at=expires_at,
            claims={"sub": user_id},
        )
        self.refresh_tokens[refresh_token] = RefreshToken(token=refresh_token, client_id=client.client_id or "", scopes=authorization_code.scopes, expires_at=None)
        return OAuthToken(access_token=access_token, token_type="Bearer", expires_in=3600, refresh_token=refresh_token, scope=" ".join(authorization_code.scopes))

    async def load_refresh_token(self, client: OAuthClientInformationFull, refresh_token: str):
        token = self.refresh_tokens.get(refresh_token)
        if token and token.client_id == client.client_id:
            return token
        return None

    async def exchange_refresh_token(self, client: OAuthClientInformationFull, refresh_token: RefreshToken, scopes: list[str]) -> OAuthToken:
        if not set(scopes).issubset(set(refresh_token.scopes)):
            raise TokenError("invalid_scope", "Requested scopes exceed the authorized scopes")
        self.refresh_tokens.pop(refresh_token.token, None)
        access_token = secrets.token_urlsafe(48)
        new_refresh_token = secrets.token_urlsafe(48)
        expires_at = int(time.time() + 3600)
        user_id = next((token.claims.get("sub") for token in self.access_tokens.values() if token.client_id == client.client_id), DEV_USER_ID)
        self.access_tokens[access_token] = AccessToken(token=access_token, client_id=client.client_id or "", scopes=scopes, expires_at=expires_at, claims={"sub": user_id})
        self.refresh_tokens[new_refresh_token] = RefreshToken(token=new_refresh_token, client_id=client.client_id or "", scopes=scopes, expires_at=None)
        return OAuthToken(access_token=access_token, token_type="Bearer", expires_in=3600, refresh_token=new_refresh_token, scope=" ".join(scopes))

    async def load_access_token(self, token: str):
        if self.static_token and token == self.static_token:
            return AccessToken(token=token, client_id=DEV_USER_ID, scopes=["read", "write"], claims={"sub": DEV_USER_ID})
        access = self.access_tokens.get(token)
        if access:
            if access.expires_at is not None and access.expires_at < time.time():
                self.access_tokens.pop(token, None)
                return None
            return access
        if self.jwt_verifier:
            return await self.jwt_verifier.verify_token(token)
        return None

    async def revoke_token(self, token):
        self.access_tokens.pop(getattr(token, "token", ""), None)
        self.refresh_tokens.pop(getattr(token, "token", ""), None)

MCP_PUBLIC_URL = os.getenv("MCP_PUBLIC_URL", "http://localhost:8000/mcp").rstrip("/")
if JWKS or MCP_AUTH_TOKEN:
    auth = InvoiceFlowOAuthProvider(MCP_PUBLIC_URL, MCP_AUTH_TOKEN, JWKS, os.getenv("MCP_JWT_ISSUER"), os.getenv("MCP_JWT_AUDIENCE", "authenticated"))
else:
    auth = None

mcp=FastMCP("InvoiceFlow",auth=auth)
oauth_provider = auth if isinstance(auth, InvoiceFlowOAuthProvider) else None
service=InvoiceService()

async def get_user_id(ctx: Context) -> str:
    try:
        authenticated_access=get_access_token()
        if authenticated_access:
            subject=(authenticated_access.claims or {}).get("sub")
            if subject:
                return subject
        request=ctx.get_http_request()
        if request:
            scope_user=getattr(request,"scope",{}).get("user")
            scope_access=getattr(scope_user,"access_token",None)
            scope_subject=(getattr(scope_access,"claims",None) or {}).get("sub")
            if scope_subject:
                return scope_subject
        authz=request.headers.get("authorization") if request else None
        if authz and authz.startswith("Bearer "):
            token=authz.split(" ",1)[1]
            if MCP_AUTH_TOKEN and token==MCP_AUTH_TOKEN:
                return DEV_USER_ID
            if token.startswith("oauth."):
                import base64
                parts=token.split(".")
                if len(parts)>=3:
                    encoded=parts[1]+"="*(-len(parts[1])%4)
                    try:
                        subject=base64.urlsafe_b64decode(encoded).decode("utf-8")
                        if subject:
                            return subject
                    except Exception:
                        pass
            if oauth_provider:
                oauth_access=oauth_provider.access_tokens.get(token)
                if oauth_access:
                    subject=(oauth_access.claims or {}).get("sub")
                    if subject:
                        return subject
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
        claims=getattr(access,"claims",None)
        if isinstance(claims,dict) and claims.get("sub"):
            return claims["sub"]
    except Exception:
        pass
    raise PermissionError(f"Authenticated user identity was unavailable (oauth_provider={oauth_provider is not None}, static_token_configured={bool(MCP_AUTH_TOKEN)}, jwks_configured={bool(JWKS)})")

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
