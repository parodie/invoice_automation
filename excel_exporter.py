from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

from models import Invoice
from validator import parse_date


COLUMNS = list(Invoice.model_fields)
DATE_COLUMNS = {"invoice_date", "due_date"}
AMOUNT_COLUMNS = {"subtotal", "vat", "total"}

class DuplicateInvoice(Exception):
    pass

def _key(supplier, number) -> tuple[str, str]:
    return (str(supplier or "").strip().lower(), str(number or "").strip().lower())

def save_record(invoice: Invoice, path: Path) -> None:
    if path.exists():
        workbook = load_workbook(path)
        sheet = workbook.active
    else:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Invoices"
        sheet.append(COLUMNS)
        for cell in sheet[1]:
            cell.font = Font(bold=True)
            sheet.column_dimensions[cell.column_letter].width = 20
        sheet.freeze_panes = "A2"
    
    new_key = _key(invoice.supplier_name, invoice.invoice_number)
    for row in sheet.iter_rows(min_row=2, values_only=True):
        record = dict(zip(COLUMNS, row))
        if _key(record["supplier_name"], record["invoice_number"]) == new_key:
            raise DuplicateInvoice("Invoice already exists.")
    
    data = invoice.model_dump()
    row_number = sheet.max_row + 1
    for column_number, name in enumerate(COLUMNS, start=1):
        value = data[name]
        if name in DATE_COLUMNS:
            value = parse_date(value)
        cell = sheet.cell(row=row_number, column=column_number, value=value)
        if name in DATE_COLUMNS:
            cell.number_format = "yyyy-mm-dd"
        elif name in AMOUNT_COLUMNS:
            cell.number_format = "#,##0.00"
        elif isinstance(value, str):
            cell.data_type = "s"
            
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)