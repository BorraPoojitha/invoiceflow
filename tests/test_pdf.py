from backend.pdf import generate_pdf

def test_generate_pdf():
    invoice={"invoice_number":"INV-1001","issue_date":"2026-12-11","due_date":"2026-12-26","currency":"INR","tax_percent":"18","discount_amount":"0","subtotal":"35000","tax_amount":"6300","total_amount":"41300","notes":"Thank you","payment_instructions":"Pay by due date","clients":{"name":"ABC Technologies","email":"billing@abc.test"},"invoice_line_items":[{"description":"UI design","quantity":"1","unit_price":"10000","line_total":"10000","sort_order":0}]}
    pdf=generate_pdf(invoice)
    assert pdf.startswith(b"%PDF-")
    assert len(pdf)>1000
