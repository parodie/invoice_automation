from pydantic import BaseModel

class Invoice(BaseModel):
    invoice_number: str | None
    client_name: str | None
    supplier_name: str | None
    invoice_date: str | None
    due_date: str | None
    subtotal: float | None
    vat: float | None
    total: float | None
    currency: str | None