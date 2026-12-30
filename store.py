import hashlib
from pathlib import Path

from models import Invoice

PENDING_DIR = Path("output/pending")

def document_id(pdf_bytes: bytes) -> str:
    """Generate a unique ID for the document based on its content."""
    return hashlib.sha256(pdf_bytes).hexdigest()

def is_pending(doc_id: str) -> bool:
    """Check if the document is pending for approval."""
    return (PENDING_DIR / f"{doc_id}.json").exists()

def save_pending(pdf_bytes: bytes, invoice: Invoice, filename: str) -> str:
    doc_id = document_id(pdf_bytes)
    PENDING_DIR.mkdir(parents=True, exist_ok=True)
    (PENDING_DIR / f"{doc_id}.pdf").write_bytes(pdf_bytes)
    (PENDING_DIR / f"{doc_id}.name").write_text(filename, encoding="utf-8")
    # JSON is written last: it marks the record as complete
    (PENDING_DIR / f"{doc_id}.json").write_text(invoice.model_dump_json(), encoding="utf-8")
    return doc_id

def pending_label(doc_id: str) -> str:
    path = PENDING_DIR / f"{doc_id}.name"
    name = path.read_text(encoding="utf-8") if path.exists() else doc_id
    number = load_pending(doc_id)[1].invoice_number
    return f"{name} ({number})" if number else name

def list_pending() -> list[str]:
    return sorted(p.stem for p in PENDING_DIR.glob("*.json"))

def load_pending(doc_id: str) -> tuple[bytes, Invoice]:
    pdf_bytes = (PENDING_DIR / f"{doc_id}.pdf").read_bytes()
    text = (PENDING_DIR / f"{doc_id}.json").read_text(encoding="utf-8")
    return pdf_bytes, Invoice.model_validate_json(text)

def remove_pending(doc_id: str) -> None:
    for suffix in (".json", ".pdf", ".name"):
        (PENDING_DIR / f"{doc_id}{suffix}").unlink(missing_ok=True)
    