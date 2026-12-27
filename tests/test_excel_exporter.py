import pytest
from openpyxl import load_workbook

from tests.test_validator import make_invoice
from excel_exporter import save_record, DuplicateInvoice

def test_records_are_appended(tmp_path):
    path = tmp_path / "invoices.xlsx"
    save_record(make_invoice(), path)
    save_record(make_invoice(invoice_number="INV-2"), path)
    assert load_workbook(path).active.max_row == 3

def test_duplicate_is_rejected(tmp_path):
    path = tmp_path / "invoices.xlsx"
    save_record(make_invoice(), path)
    with pytest.raises(DuplicateInvoice):
        save_record(make_invoice(invoice_number=" inv-2026-001 "), path)

def test_text_is_not_run_as_formula(tmp_path):
    path = tmp_path / "invoices.xlsx"
    save_record(make_invoice(client_name="=1+1"), path)
    assert load_workbook(path).active["B2"].data_type == "s"