import sys
import base64
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

load_dotenv()
MODEL = "gemini-3.8-flash"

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
    
PROMPT = """Extract the data from this invoice.
Use null for anything missing or unclear. Never guess or calculate values.
Dates must be YYYY-MM-DD. Currency must be an ISO code such as MAD or EUR."""

def extract(pdf_path: str) -> Invoice:
    client = genai.Client()
    pdf_bytes = Path(pdf_path).read_bytes()
    pdf_base64 = base64.b64encode(pdf_bytes).decode("utf-8")
    
    interaction = client.interactions.create(
        model=MODEL,
        store=False,
        input=[
            {
                "type": "document",
                "mime_type": "application/pdf",
                "data": pdf_base64,
            },
            {
                "type": "text",
                "text": PROMPT,
            },
        ],
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": Invoice.model_json_schema()
        },
    )

    return Invoice.model_validate_json(interaction.output_text)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python main.py sample.pdf")
    print(extract(sys.argv[1]).model_dump_json(indent=2))