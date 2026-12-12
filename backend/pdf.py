from io import BytesIO
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

FONT_DIR = Path(__file__).with_name("fonts")
for weight in ("Regular", "Bold"):
    name = f"Lato-{weight}"
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / f"{name}.ttf")))

CURRENCIES={"INR":"₹","USD":"$","EUR":"€","GBP":"£"}

def generate_pdf(invoice: dict, business: dict | None = None) -> bytes:
    buf=BytesIO(); c=canvas.Canvas(buf,pagesize=A4); w,h=A4
    business=business or {"business_name":"My Business"}
    symbol=CURRENCIES.get(invoice.get("currency","INR"),invoice.get("currency","INR")+" ")
    c.setFillColorRGB(.08,.12,.22); c.setFont("Lato-Bold",22); c.drawString(20*mm,h-25*mm,business.get("business_name","My Business") or "My Business")
    c.setFont("Lato-Bold",18); c.drawRightString(w-20*mm,h-25*mm,"INVOICE")
    c.setFillColorRGB(.35,.39,.48); c.setFont("Lato-Regular",9)
    c.drawString(20*mm,h-34*mm,business.get("address","") or "")
    c.drawRightString(w-20*mm,h-34*mm,f"Invoice {invoice['invoice_number']}")
    c.drawRightString(w-20*mm,h-39*mm,f"Issue: {invoice['issue_date']}  Due: {invoice['due_date']}")
    client=invoice.get("clients") or {}
    c.setFillColorRGB(.08,.12,.22); c.setFont("Lato-Bold",10); c.drawString(20*mm,h-55*mm,"Bill to")
    c.setFont("Lato-Regular",10); c.drawString(20*mm,h-61*mm,client.get("name","Client")); c.drawString(20*mm,h-67*mm,client.get("email","") or "")
    y=h-82*mm
    c.setFillColorRGB(.94,.95,.98); c.roundRect(20*mm,y-8*mm,w-40*mm,12*mm,2*mm,fill=1,stroke=0)
    c.setFillColorRGB(.08,.12,.22); c.setFont("Lato-Bold",9)
    c.drawString(24*mm,y-3*mm,"Description"); c.drawRightString(w-68*mm,y-3*mm,"Qty"); c.drawRightString(w-45*mm,y-3*mm,"Price"); c.drawRightString(w-22*mm,y-3*mm,"Amount")
    y-=18*mm; c.setFont("Lato-Regular",9)
    for item in sorted(invoice.get("invoice_line_items",[]),key=lambda x:x.get("sort_order",0)):
        c.drawString(24*mm,y,item["description"][:55]); c.drawRightString(w-68*mm,y,str(item["quantity"])); c.drawRightString(w-45*mm,y,f"{symbol}{float(item['unit_price']):,.2f}"); c.drawRightString(w-22*mm,y,f"{symbol}{float(item['line_total']):,.2f}"); y-=9*mm
    y-=8*mm
    totals=[("Subtotal",invoice["subtotal"]),("Discount",invoice["discount_amount"]),(f"Tax ({invoice['tax_percent']}%)",invoice["tax_amount"]),("Total",invoice["total_amount"])]
    for label,value in totals:
        c.setFont("Lato-Bold" if label=="Total" else "Lato-Regular",10); c.drawRightString(w-55*mm,y,label); c.drawRightString(w-22*mm,y,f"{symbol}{float(value):,.2f}"); y-=8*mm
    c.setFillColorRGB(.35,.39,.48); c.setFont("Lato-Regular",9)
    c.drawString(20*mm,30*mm,"Notes: "+(invoice.get("notes") or "Thank you for your business.")); c.drawString(20*mm,24*mm,"Payment: "+(invoice.get("payment_instructions") or "Please pay by the due date."))
    c.save(); return buf.getvalue()
