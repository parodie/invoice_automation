from decimal import Decimal
from dataclasses import dataclass
from datetime import date

from models import Invoice

TOLERANCE = Decimal("0.01")

@dataclass
class Issue:
    level: str
    field: str
    message: str
    
def parse_date(value: str | None) -> date | None:
    try:
        return date.fromisoformat(value) if value else None
    except ValueError:
        return None
    
def validate(invoice: Invoice) -> list[Issue]:
    issues = []
    
    # 1. Required fields
    for field in ("invoice_number", "total"):
        if getattr(invoice, field) in (None, ""):
            issues.append(Issue("error", field, "Missing required value"))
            
    # 2. Dates
    for field in ("invoice_date", "due_date"):
        value = getattr(invoice, field)
        if value and not parse_date(value):
            issues.append(Issue("error", field, "Expected a real date as YYYY-MM-DD"))
    
    issued, due = (parse_date(getattr(invoice, field)) for field in ("invoice_date", "due_date"))
    if issued and due and issued > due:
        issues.append(Issue("warning", "due_date", "Due date is before invoice date"))
            
    # 3. Arithmetic
    amounts = (invoice.subtotal, invoice.vat, invoice.total)
    if all(a is not None for a in amounts):
        subtotal, vat, total = (Decimal(str(a)) for a in amounts)
        if abs(subtotal + vat - total) > TOLERANCE:
            issues.append(Issue("warning", "total", "Total does not match subtotal + VAT"))
        
    return issues

def can_approve(issues: list[Issue]) -> bool:
    return not any(issue.level == "error" for issue in issues)