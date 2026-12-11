import os, httpx, secrets
from decimal import Decimal, ROUND_HALF_UP
from datetime import date, timedelta

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

def cents(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def calculate_totals(line_items, tax_percent=0, discount_amount=0):
    subtotal = sum((Decimal(str(i["quantity"])) * Decimal(str(i["unit_price"])) for i in line_items), Decimal("0"))
    discount = Decimal(str(discount_amount or 0))
    taxable = max(subtotal - discount, Decimal("0"))
    tax = taxable * Decimal(str(tax_percent or 0)) / Decimal("100")
    total = taxable + tax
    return cents(subtotal), cents(discount), cents(tax), cents(total)

class InvoiceService:
    def __init__(self):
        self.headers = {"apikey": SERVICE_KEY, "Authorization": f"Bearer {SERVICE_KEY}", "Content-Type": "application/json", "Prefer": "return=representation"}

    async def request(self, method: str, path: str, params=None, json=None):
        if not SUPABASE_URL or not SERVICE_KEY:
            raise RuntimeError("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are required")
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.request(method, f"{SUPABASE_URL}/rest/v1/{path}", headers=self.headers, params=params, json=json)
        if response.status_code >= 400:
            raise RuntimeError(response.text)
        if response.status_code == 204:
            return None
        return response.json()

    async def ensure_client(self, user_id: str, client):
        existing = await self.request("GET", "clients", params={"user_id": f"eq.{user_id}", "name": f"eq.{client.name}", "select": "id", "limit": "1"})
        if existing:
            return existing[0]["id"]
        rows = await self.request("POST", "clients", json={"user_id": user_id, "name": client.name, "email": client.email})
        return rows[0]["id"]

    async def next_invoice_number(self, user_id: str):
        rows = await self.request("GET", "invoices", params={"user_id": f"eq.{user_id}", "select":"invoice_number", "order":"created_at.desc", "limit":"1"})
        if not rows:
            return "INV-1001"
        try:
            n = int(rows[0]["invoice_number"].split("-")[-1]) + 1
        except Exception:
            n = 1001
        return f"INV-{n}"

    async def create(self, user_id: str, data):
        client_id = await self.ensure_client(user_id, data.client)
        number = data.invoice_number or await self.next_invoice_number(user_id)
        items = [{"description": i.description, "quantity": str(i.quantity), "unit_price": str(i.unit_price)} for i in data.line_items]
        subtotal, discount, tax, total = calculate_totals(items, data.tax_percent, data.discount_amount)
        row = await self.request("POST", "invoices", json={
            "user_id": user_id, "client_id": client_id, "invoice_number": number,
            "issue_date": str(data.issue_date), "due_date": str(data.due_date), "currency": data.currency,
            "status":"Draft", "tax_percent":str(data.tax_percent), "discount_amount":str(discount),
            "subtotal":str(subtotal), "tax_amount":str(tax), "total_amount":str(total),
            "notes":data.notes, "payment_instructions":data.payment_instructions
        })
        invoice = row[0]
        line_rows=[]
        for idx,item in enumerate(items):
            line_total=cents(Decimal(item["quantity"])*Decimal(item["unit_price"]))
            line_rows.append({"invoice_id":invoice["id"],"description":item["description"],"quantity":item["quantity"],"unit_price":item["unit_price"],"line_total":str(line_total),"sort_order":idx})
        await self.request("POST", "invoice_line_items", json=line_rows)
        return await self.get(user_id, invoice["id"])

    async def list(self, user_id: str, status: str | None=None):
        params={"user_id":f"eq.{user_id}","select":"*,clients(name,email)","order":"created_at.desc"}
        if status: params["status"]="eq."+status
        return await self.request("GET","invoices",params=params)

    async def get(self, user_id: str, invoice_id: str):
        rows=await self.request("GET","invoices",params={"id":f"eq.{invoice_id}","user_id":f"eq.{user_id}","select":"*,clients(name,email,address),invoice_line_items(*)","limit":"1"})
        return rows[0] if rows else None

    async def update(self, user_id: str, invoice_id: str, data):
        current=await self.get(user_id,invoice_id)
        if not current: raise KeyError("Invoice not found")
        client_id=await self.ensure_client(user_id,data.client)
        items=[{"description":i.description,"quantity":str(i.quantity),"unit_price":str(i.unit_price)} for i in data.line_items]
        subtotal,discount,tax,total=calculate_totals(items,data.tax_percent,data.discount_amount)
        await self.request("PATCH", "invoices", params={"id":f"eq.{invoice_id}","user_id":f"eq.{user_id}"}, json={
            "client_id":client_id,"invoice_number":data.invoice_number or current["invoice_number"],"issue_date":str(data.issue_date),"due_date":str(data.due_date),
            "currency":data.currency,"tax_percent":str(data.tax_percent),"discount_amount":str(discount),"subtotal":str(subtotal),"tax_amount":str(tax),"total_amount":str(total),"notes":data.notes,"payment_instructions":data.payment_instructions
        })
        await self.request("DELETE","invoice_line_items",params={"invoice_id":f"eq.{invoice_id}"})
        line_rows=[]
        for idx,item in enumerate(items):
            line_total=cents(Decimal(item["quantity"])*Decimal(item["unit_price"]))
            line_rows.append({"invoice_id":invoice_id,"description":item["description"],"quantity":item["quantity"],"unit_price":item["unit_price"],"line_total":str(line_total),"sort_order":idx})
        await self.request("POST","invoice_line_items",json=line_rows)
        return await self.get(user_id,invoice_id)

    async def delete(self,user_id:str,invoice_id:str):
        rows=await self.request("GET","invoices",params={"id":f"eq.{invoice_id}","user_id":f"eq.{user_id}","select":"id","limit":"1"})
        if not rows: raise KeyError("Invoice not found")
        await self.request("DELETE","invoices",params={"id":f"eq.{invoice_id}","user_id":f"eq.{user_id}"})

    async def publish(self,user_id:str,invoice_id:str):
        token=secrets.token_urlsafe(32)
        rows=await self.request("PATCH","invoices",params={"id":f"eq.{invoice_id}","user_id":f"eq.{user_id}"},json={"status":"Unpaid","public_token":token,"published_at":"now()"})
        if not rows: raise KeyError("Invoice not found")
        return rows[0]

    async def mark_paid(self,user_id:str,invoice_id:str):
        rows=await self.request("PATCH","invoices",params={"id":f"eq.{invoice_id}","user_id":f"eq.{user_id}"},json={"status":"Paid"})
        if not rows: raise KeyError("Invoice not found")
        return rows[0]

    async def public_get(self,token:str):
        rows=await self.request("GET","invoices",params={"public_token":f"eq.{token}","status":"neq.Draft","select":"*,clients(name,email,address),invoice_line_items(*)","limit":"1"})
        return rows[0] if rows else None
