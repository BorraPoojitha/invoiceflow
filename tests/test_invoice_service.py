from decimal import Decimal
import pytest
from backend.invoice_service import calculate_totals

def test_invoice_calculation_demo():
    items=[{"quantity":"1","unit_price":"10000"},{"quantity":"1","unit_price":"20000"},{"quantity":"1","unit_price":"5000"}]
    subtotal,discount,tax,total=calculate_totals(items,18,0)
    assert subtotal==Decimal("35000.00")
    assert discount==Decimal("0.00")
    assert tax==Decimal("6300.00")
    assert total==Decimal("41300.00")

def test_discount_and_tax_decimal():
    items=[{"quantity":"2.5","unit_price":"100.25"}]
    subtotal,discount,tax,total=calculate_totals(items,12.5,50)
    assert subtotal==Decimal("250.63")
    assert discount==Decimal("50.00")
    assert tax==Decimal("25.08")
    assert total==Decimal("225.70")
