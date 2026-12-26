import pytest

from models import Invoice
from validator import validate, can_approve

def make_invoice(**changes) -> Invoice:
    data = dict(
        invoice_number="INV-2026-001", client_name="ABC Company",
        supplier_name="Example Services", invoice_date="2026-12-10",
        due_date=None, subtotal=1000.0, vat=200.0, total=1200.0, currency="MAD",
    )
    
    return Invoice(**(data | changes))

def test_valid_invoice_has_no_issues():
    assert validate(make_invoice()) == []
    
@pytest.mark.parametrize("changes, field, level", [
    ({"invoice_number": None}, "invoice_number", "error"),
    ({"total": None}, "total", "error"),
    ({"invoice_date": "2026-02-30"}, "invoice_date", "error"),
    ({"due_date": "2026-12-01"}, "due_date", "warning"),
    ({"total": 1300.0}, "total", "warning"),
])
def test_problem_is_flagged(changes, field, level):
    issues = validate(make_invoice(**changes))
    assert [(i.field, i.level) for i in issues] == [(field, level)]
    
def test_errors_block_approval_but_warnings_do_not():
    assert not can_approve(validate(make_invoice(total=None)))
    assert can_approve(validate(make_invoice(total=1300.0)))