import os
import logging
import secrets

from fastapi import FastAPI, Header, HTTPException, UploadFile

from invoice_extractor import extract
from store import document_id, is_pending, save_pending
from validator import validate

MAX_SIZE = 10 * 1024 * 1024  # 10 MB
app = FastAPI(title="AI Invoice Processor API")

@app.post("/process")
def receive_invoice(file: UploadFile, x_api_key: str = Header(default="")):
    expected = os.getenv("APP_API_KEY", "")
    if not expected or not secrets.compare_digest(x_api_key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid API key")

    pdf_bytes = file.file.read(MAX_SIZE + 1)
    if len(pdf_bytes) > MAX_SIZE:
        raise HTTPException(413, "File is larger than 10 MB")
    if not pdf_bytes.startswith(b"%PDF"):
        raise HTTPException(415, "Only PDF files are supported")

    doc_id = document_id(pdf_bytes)
    if is_pending(doc_id):
        return {"id": doc_id, "status": "already_pending"}

    try:
        invoice = extract(pdf_bytes)
    except Exception as error:
        logging.error("Extraction failed: %s", type(error).__name__)
        raise HTTPException(502, "Extraction failed")

    save_pending(pdf_bytes, invoice, file.filename or "unnamed.pdf")
    return {
        "id": doc_id,
        "status": "pending_review",
        "invoice_number": invoice.invoice_number,
        "issues": [f"{i.field}: {i.message}" for i in validate(invoice)],
    }