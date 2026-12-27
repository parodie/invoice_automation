import hashlib
import streamlit as st

from pathlib import Path

from models import Invoice
from invoice_extractor import extract
from validator import validate, can_approve
from excel_exporter import save_record, DuplicateInvoice

# SETUP
MAX_SIZE = 10 * 1024 * 1024  # 10 MB
TEXT_FIELDS = ["invoice_number", "client_name", "supplier_name",
               "invoice_date", "due_date", "currency"]
AMOUNT_FIELDS = ["subtotal", "vat", "total"]

EXPORT_PATH = Path("output/invoices.xlsx")

st.set_page_config(page_title="AI Invoice Processor", layout="wide")
st.title("AI Invoice Processor")
st.caption("Upload a PDF, process it, check every value, then approve.")

st.session_state.setdefault("extracted", {})
st.session_state.setdefault("approved", {})

# UPLOAD & PROCESS PDF
file = st.file_uploader("Invoice (PDF)", type="pdf", max_upload_size=10)
if file is None:
    st.stop()
    
pdf_bytes = file.getvalue()
if len(pdf_bytes) > MAX_SIZE:
    st.error("File is larger than 10 MB.")
    st.stop()
    
doc_id = hashlib.sha256(pdf_bytes).hexdigest()

if st.button("Process Invoice", type="primary"):
    try:
        with st.spinner("Reading the invoice..."):
            st.session_state.extracted[doc_id] = extract(pdf_bytes)
    except Exception as e:
        st.error(f"Extraction failed ({type(e).__name__}: {e}). "
                 "Check your API key, quota and file, then try again.")

# REVIEW & APPROVE
source, review = st.columns(2)

with source:
    st.pdf(pdf_bytes, height=700)

with review:
    extracted = st.session_state.extracted.get(doc_id)
    
    if extracted is None:
        st.info("Click Process invoice to extract the fields.")
        st.stop()
    
    values = {}
    for name in TEXT_FIELDS:
        text = st.text_input(name.replace("_", " ").capitalize(),
                                     value=getattr(extracted, name) or "",
                                     key=f"{doc_id}-{name}")
        values[name] = text.strip() or None
    
    for name in AMOUNT_FIELDS:
        values[name] = st.number_input(name.capitalize(),
                                       value=getattr(extracted, name),
                                       format="%.2f",
                                       key=f"{doc_id}-{name}")
    
    invoice = Invoice(**values)
    issues = validate(invoice)
    
    for issue in issues:
        show = st.error if issue.level == "error" else st.warning
        show(f"{issue.field.capitalize()}: {issue.message}")
    
    # An edit after approval cancels the approval
    if st.session_state.approved.get(doc_id) != invoice:
        st.session_state.approved.pop(doc_id, None)
        
    confirmed = st.checkbox("I checked these values against the document",
                            key=f"confirm-{invoice.model_dump_json()}")
    
    if st.button("Approve", disabled=not (confirmed and can_approve(issues))):
        st.session_state.approved[doc_id] = invoice

    if doc_id in st.session_state.approved:
        st.success("Approved")
        if st.button("Export to Excel"):
            try:
                save_record(invoice, EXPORT_PATH)
                st.success(f"Saved to {EXPORT_PATH}")
            except DuplicateInvoice:
                st.warning("This supplier and invoice number are already saved.")
            except PermissionError:
                st.error("Close the Excel file, then try again.")

if EXPORT_PATH.exists():
    st.sidebar.download_button("Download Excel", EXPORT_PATH.read_bytes(),
                               file_name="invoices.xlsx")