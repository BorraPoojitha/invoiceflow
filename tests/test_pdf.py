import pytest
from reportlab import rl_config
from reportlab.pdfbase import pdfmetrics

from backend.pdf import generate_pdf

@pytest.mark.parametrize("currency,symbol", [
    ("INR", "\u20b9"), ("USD", "$"), ("EUR", "\u20ac"), ("GBP", "\xa3"),
])
def test_generate_pdf(monkeypatch, currency, symbol):
    # Leave the embedded font subsets' ToUnicode maps readable in the test.
    monkeypatch.setattr(rl_config, "pageCompression", 0)
    invoice={"invoice_number":"INV-1001","issue_date":"2026-12-11","due_date":"2026-12-26","currency":currency,"tax_percent":"18","discount_amount":"0","subtotal":"35000","tax_amount":"6300","total_amount":"41300","notes":"Thank you","payment_instructions":"Pay by due date","clients":{"name":"ABC Technologies","email":"billing@abc.test"},"invoice_line_items":[{"description":"UI design","quantity":"1","unit_price":"10000","line_total":"10000","sort_order":0}]}
    pdf=generate_pdf(invoice)
    assert pdf.startswith(b"%PDF-")
    assert len(pdf)>1000

    for font in ("Lato-Regular", "Lato-Bold"):
        assert pdfmetrics.getFont(font).face.charToGlyph.get(ord(symbol))
        assert font.encode() in pdf
    assert pdf.count(b"/FontFile2") == 2
    assert pdf.count(f"<{ord(symbol):04X}>".encode()) >= 2
