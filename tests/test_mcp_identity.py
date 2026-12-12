import base64
import hashlib
import json
import secrets
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

CALLBACK = "https://example.com/callback"
DATA = {"client": {"name": "OAuth regression test"}, "issue_date": "2026-12-11",
        "due_date": "2026-12-26", "line_items": [
            {"description": "Test", "quantity": 1, "unit_price": 1}]}


def register(http):
    return http.post("/mcp/register", json={
        "redirect_uris": [CALLBACK], "token_endpoint_auth_method": "none",
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"], "scope": "read write",
    }).raise_for_status().json()["client_id"]


def exchange(http, client, login):
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    response = http.get("/mcp/authorize", follow_redirects=False, params={
        "client_id": client, "redirect_uri": CALLBACK, "response_type": "code",
        "state": secrets.token_hex(16), "scope": "read write",
        "code_challenge": challenge, "code_challenge_method": "S256",
    })
    state = parse_qs(urlsplit(response.headers["location"]).query)["oauth_state"][0]
    callback = http.post("/oauth/authorize/complete", params={"state": state},
                         headers={"Authorization": f"Bearer {login}"}).raise_for_status().json()["redirect_uri"]
    code = parse_qs(urlsplit(callback).query)["code"][0]
    return http.post("/mcp/token", data={
        "grant_type": "authorization_code", "code": code, "client_id": client,
        "redirect_uri": CALLBACK, "code_verifier": verifier,
    }).raise_for_status().json()


def call(http, token, name, **arguments):
    response = http.post("/mcp/", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/json, text/event-stream",
    }, json={"jsonrpc": "2.0", "id": 1, "method": "tools/call",
             "params": {"name": name, "arguments": arguments}})
    response.raise_for_status()
    message = next(line[6:] for line in response.text.splitlines() if line.startswith("data: "))
    result = json.loads(message)["result"]
    assert not result.get("isError"), result["content"]
    return result["structuredContent"]


def test_oauth_tool_owners(monkeypatch):
    monkeypatch.setenv("MCP_JWKS_URI", "https://example.invalid/jwks")
    monkeypatch.setenv("MCP_AUTH_TOKEN", "")
    from backend import main, mcp_server

    owner, other = str(uuid4()), str(uuid4())
    identity = AsyncMock(side_effect=[owner, other])
    async def authenticated_user():
        return await identity()

    monkeypatch.setitem(main.app.dependency_overrides, main.get_user_id, authenticated_user)
    service = AsyncMock()
    monkeypatch.setattr(mcp_server, "service", service)
    invoice = dict(id=str(uuid4()), invoice_number="1", total_amount=1,
                   status="Draft", public_token="test")
    service.create.return_value = invoice
    service.list.side_effect = lambda uid, status: [invoice] if uid == owner else []

    async def owned(uid, invoice_id, *args):
        if uid != owner:
            raise KeyError("Invoice not found")
        return invoice

    service.get.side_effect = lambda uid, key: invoice if uid == owner else None
    for method in (service.update, service.publish, service.mark_paid):
        method.side_effect = owned

    with TestClient(main.app) as http:
        client = register(http)
        first = exchange(http, client, "first")["access_token"]
        second = exchange(http, client, "second")
        grant = dict(grant_type="refresh_token", client_id=client, refresh_token=second["refresh_token"])
        refreshed = http.post("/mcp/token", data=grant).raise_for_status().json()["access_token"]
        assert http.post("/mcp/token", data=grant).status_code == 400
        for token, uid in [(first, owner), (second["access_token"], other), (refreshed, other)]:
            assert call(http, token, "create_invoice", data=DATA)["id"] == invoice["id"]
            assert service.create.await_args.args[0] == uid
            assert call(http, token, "list_invoices")["count"] == int(uid == owner)
            for name in ("get_invoice", "update_invoice", "publish_invoice", "mark_invoice_paid"):
                args = {"data": DATA} if name == "update_invoice" else {}
                result = call(http, token, name, invoice_id=invoice["id"], **args)
                if uid == owner:
                    assert result["id"] == invoice["id"]
                else:
                    assert "Invoice not found" in result["error"]
