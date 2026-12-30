# Invoice Process Automation

Extracts data from PDF invoices with Gemini, lets a person review it, and saves approved records to Excel. Invoices can be uploaded by hand or received by email through n8n.

## Features

- PDF extraction with a fixed data schema
- Validation of required fields, dates and totals
- Manual review and approval before saving
- Excel export with duplicate detection
- Email automation with success and failure notifications

## Architecture

```mermaid
flowchart LR
    A[Email inbox] --> B[n8n]
    B -->|POST /process| C[FastAPI]
    C --> D[Gemini API]
    C --> E[(Pending folder)]
    E --> F[Streamlit review]
    G[Manual upload] --> F
    F --> D
    F -->|after approval| H[(Excel)]
    B --> I[Notification email]
```

The API never approves anything: it only creates pending records. Only a person can approve them.

## Project structure

| File                   | Role                               |
| ---------------------- | ---------------------------------- |
| `models.py`            | Invoice data schema                |
| `invoice_extractor.py` | Gemini call, with a fallback model |
| `validator.py`         | Validation rules                   |
| `store.py`             | Invoices waiting for review        |
| `excel_exporter.py`    | Excel export                       |
| `api.py`               | HTTP endpoint used by n8n          |
| `app.py`               | Streamlit review screen            |
| `n8n/workflow.json`    | Exported n8n workflow              |
| `docker-compose.yml`   | Runs n8n                           |

## Setup

Requires Python 3.10+, Docker and a Gemini API key.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env           # then fill in your keys
```

## Run

```bash
uvicorn api:app --host 0.0.0.0 --port 8000   # terminal 1
streamlit run app.py                         # terminal 2
docker compose up -d                         # n8n on http://localhost:5678
```

`0.0.0.0` lets the n8n container reach the API. It also exposes the API to your local network, so use a strong key and avoid public networks.

## Email automation

1. In n8n, import `n8n/workflow.json`.
2. Create the credentials: IMAP and SMTP (a test Gmail account with an app password), and Header Auth (`X-API-Key` set to your `APP_API_KEY`).
3. Select them in the matching nodes and set the notification address.
4. Activate the workflow.

Flow: new email → keep PDF attachments → send to the API → success or failure email.

## Tests

```bash
python -m pytest -q
```

## Limitations

- AI extraction can be wrong: always compare with the document.
- PDF only, up to 10 MB.
- Local, single-user use: no login on the review screen.
- Use fake invoices. Documents are sent to Google's API.
