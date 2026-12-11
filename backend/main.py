import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from starlette.responses import Response
from dotenv import load_dotenv
import httpx
load_dotenv()

try:
    from .auth import get_user_id
    from .invoice_service import InvoiceService
    from .models import InvoiceIn
    from .pdf import generate_pdf
    from .mcp_server import mcp, oauth_provider
except ImportError:
    from auth import get_user_id
    from invoice_service import InvoiceService
    from models import InvoiceIn
    from pdf import generate_pdf
    from mcp_server import mcp, oauth_provider

frontends=[origin.strip() for origin in os.getenv("FRONTEND_URL","http://localhost:5173").split(",") if origin.strip()]
mcp_app=mcp.http_app(path="/",stateless_http=True)

@asynccontextmanager
async def lifespan(app:FastAPI):
    async with mcp_app.lifespan(app):
        yield

app=FastAPI(title="InvoiceFlow API",version="1.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=frontends,allow_origin_regex=r"^https://([a-z0-9-]+\.)*vercel\.app$",allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
service=InvoiceService()

@app.get("/health")
async def health():
    result={"status":"healthy","service":"InvoiceFlow API","database_configured":False,"database_api_key_valid":False}
    supabase_url=os.getenv("SUPABASE_URL","")
    service_key=os.getenv("SUPABASE_SERVICE_ROLE_KEY","")
    if supabase_url and service_key:
        result["database_configured"] = True
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(f"{supabase_url}/rest/v1/invoices?select=id&limit=1",headers={"apikey":service_key,"Authorization":f"Bearer {service_key}"})
            result["database_api_key_valid"] = response.status_code == 200
        except Exception:
            result["database_api_key_valid"] = False
    return result

@app.get("/api/dashboard")
async def dashboard(user_id:str=Depends(get_user_id)):
    invoices=await service.list(user_id)
    def num(v):
        try:return float(v or 0)
        except:return 0
    total=sum(num(i["total_amount"] ) for i in invoices)
    paid=sum(num(i["total_amount"] ) for i in invoices if i["status"]=="Paid")
    return {"total_invoiced":total,"total_paid":paid,"outstanding":total-paid,"total_invoices":len(invoices),"recent":invoices[:10]}

@app.get("/api/invoices")
async def list_invoices(status:str|None=None,user_id:str=Depends(get_user_id)):
    return await service.list(user_id,status)

@app.post("/api/invoices")
async def create_invoice(data:InvoiceIn,user_id:str=Depends(get_user_id)):
    try:return await service.create(user_id,data)
    except Exception as exc: raise HTTPException(400,str(exc))

@app.get("/api/invoices/{invoice_id}")
async def get_invoice(invoice_id:str,user_id:str=Depends(get_user_id)):
    invoice=await service.get(user_id,invoice_id)
    if not invoice: raise HTTPException(404,"Invoice not found")
    return invoice

@app.put("/api/invoices/{invoice_id}")
async def update_invoice(invoice_id:str,data:InvoiceIn,user_id:str=Depends(get_user_id)):
    try:return await service.update(user_id,invoice_id,data)
    except KeyError as exc: raise HTTPException(404,str(exc))
    except Exception as exc: raise HTTPException(400,str(exc))

@app.delete("/api/invoices/{invoice_id}",status_code=204)
async def delete_invoice(invoice_id:str,user_id:str=Depends(get_user_id)):
    try:await service.delete(user_id,invoice_id)
    except KeyError as exc: raise HTTPException(404,str(exc))
    return Response(status_code=204)

@app.post("/api/invoices/{invoice_id}/publish")
async def publish_invoice(invoice_id:str,user_id:str=Depends(get_user_id)):
    try:
        invoice=await service.publish(user_id,invoice_id)
        public_url=f"{os.getenv('PUBLIC_APP_URL','http://localhost:5173')}/i/{invoice['public_token']}"
        return {"invoice":invoice,"public_url":public_url}
    except KeyError as exc: raise HTTPException(404,str(exc))

@app.post("/api/invoices/{invoice_id}/paid")
async def mark_paid(invoice_id:str,user_id:str=Depends(get_user_id)):
    try:return await service.mark_paid(user_id,invoice_id)
    except KeyError as exc: raise HTTPException(404,str(exc))

@app.post("/api/invoices/{invoice_id}/duplicate")
async def duplicate_invoice(invoice_id:str,user_id:str=Depends(get_user_id)):
    source=await service.get(user_id,invoice_id)
    if not source: raise HTTPException(404,"Invoice not found")
    payload=InvoiceIn(client={"name":source["clients"]["name"],"email":source["clients"].get("email")},invoice_number=None,issue_date=source["issue_date"],due_date=source["due_date"],currency=source["currency"],line_items=[{"description":i["description"],"quantity":float(i["quantity"]),"unit_price":float(i["unit_price"])} for i in source["invoice_line_items"]],tax_percent=float(source["tax_percent"]),discount_amount=float(source["discount_amount"]),notes=source.get("notes"),payment_instructions=source.get("payment_instructions"))
    return await service.create(user_id,payload)

@app.get("/api/public/invoices/{token}")
async def public_invoice(token:str):
    invoice=await service.public_get(token)
    if not invoice: raise HTTPException(404,"Published invoice not found")
    return invoice

@app.get("/api/public/invoices/{token}/pdf")
async def public_pdf(token:str):
    invoice=await service.public_get(token)
    if not invoice: raise HTTPException(404,"Published invoice not found")
    pdf=generate_pdf(invoice)
    return StreamingResponse(iter([pdf]),media_type="application/pdf",headers={"Content-Disposition":f"inline; filename={invoice['invoice_number']}.pdf"})

@app.get("/api/invoices/{invoice_id}/pdf")
async def private_pdf(invoice_id:str,user_id:str=Depends(get_user_id)):
    invoice=await service.get(user_id,invoice_id)
    if not invoice: raise HTTPException(404,"Invoice not found")
    pdf=generate_pdf(invoice)
    return StreamingResponse(iter([pdf]),media_type="application/pdf",headers={"Content-Disposition":f"attachment; filename={invoice['invoice_number']}.pdf"})

@app.post("/oauth/authorize/complete")
async def complete_oauth_authorization(state: str, user_id: str = Depends(get_user_id)):
    if oauth_provider is None:
        raise HTTPException(503,"OAuth is not configured")
    try:
        redirect_uri = await oauth_provider.complete_authorization(state, user_id)
        return {"redirect_uri": redirect_uri}
    except ValueError as exc:
        raise HTTPException(400,str(exc))

@app.get("/.well-known/oauth-authorization-server")
@app.get("/.well-known/oauth-authorization-server/mcp")
@app.get("/mcp/.well-known/oauth-authorization-server")
async def oauth_authorization_metadata():
    mcp_url=os.getenv("MCP_PUBLIC_URL","https://invoiceflow-28ev.onrender.com/mcp").rstrip("/")
    return {
        "issuer":mcp_url,
        "authorization_endpoint":f"{mcp_url}/authorize",
        "token_endpoint":f"{mcp_url}/token",
        "registration_endpoint":f"{mcp_url}/register",
        "revocation_endpoint":f"{mcp_url}/revoke",
        "response_types_supported":["code"],
        "grant_types_supported":["authorization_code","refresh_token"],
        "token_endpoint_auth_methods_supported":["none","client_secret_post"],
        "code_challenge_methods_supported":["S256"],
        "scopes_supported":["read","write"],
    }

@app.get("/.well-known/oauth-protected-resource")
@app.get("/.well-known/oauth-protected-resource/mcp")
@app.get("/.well-known/oauth-protected-resource/mcp/")
@app.get("/mcp/.well-known/oauth-protected-resource")
@app.get("/mcp/.well-known/oauth-protected-resource/mcp")
@app.get("/mcp/.well-known/oauth-protected-resource/mcp/")
async def oauth_protected_resource_metadata():
    mcp_url=os.getenv("MCP_PUBLIC_URL","https://invoiceflow-28ev.onrender.com/mcp").rstrip("/")
    return {"resource":mcp_url+"/","authorization_servers":[mcp_url],"scopes_supported":["read","write"],"bearer_methods_supported":["header"]}

app.mount("/mcp",mcp_app)
