from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Literal
from datetime import date

class LineItemIn(BaseModel):
    description: str = Field(min_length=1, max_length=500)
    quantity: float = Field(gt=0)
    unit_price: float = Field(ge=0)

class ClientIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    email: Optional[str] = None

class InvoiceIn(BaseModel):
    client: ClientIn
    invoice_number: Optional[str] = None
    issue_date: date
    due_date: date
    currency: str = Field(default="INR", min_length=3, max_length=3)
    line_items: list[LineItemIn] = Field(min_length=1)
    tax_percent: float = Field(default=0, ge=0, le=100)
    discount_amount: float = Field(default=0, ge=0)
    notes: Optional[str] = None
    payment_instructions: Optional[str] = None
