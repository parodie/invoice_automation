import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()
MODEL = "gemini-3.8-flash"

class Invoice(BaseModel):
    invoice_number: str
    client_name: str | None
    supplier_name: str | None
    invoice_date: str | None
    due_date: str | None
    subtotal: float | None
    vat: float | None
    total: float | None
    currency: str | None
    
PROMPT = """Extract the data from this invoice.
Use null for anything missing or unclear. Never guess or calculate values.
Dates must be YYYY-MM-DD. Currency must be an ISO code such as MAD or EUR."""

def extract(pdf_path: str) -> Invoice:
    client = genai.Client()
    pdf = types.Part.from_bytes(
        data=Path(pdf_path).read_bytes(),
        mime_type="application/pdf"
    )
    response = client.models.generate_content(
        model=MODEL,
        contents=[pdf, PROMPT],
        config={
            "response_mime_type": "application/json",
            "response_schema": Invoice
        },
    )

    if response.parsed is None:
        raise ValueError("The model did not return a valid invoice.")
    return response.parsed

if __name__ == "__main__":
    print(extract(sys.argv[1]).model_dump_json(indent=2))