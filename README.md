# CovenantAI

**Extraction-as-a-Service (EaaS)** — Convert credit agreements and SME financial statements (PDFs) into structured, audit-ready data.

## Tech stack

- **Frontend:** Next.js (App Router), TypeScript, Tailwind CSS, react-pdf
- **Backend:** Python, FastAPI, PostgreSQL (pgvector-ready), Celery/Redis (optional)
- **AI / Parsing:** OCR + layout-aware parsing (Unstructured.io / LlamaParse integration-ready), embeddings + RAG pipeline, agentic retrieval workflow

## Features

- **Auth:** JWT-based login/signup, role-based access (Admin, Analyst, Reviewer)
- **Document ingestion:** Drag-and-drop PDF upload, progress, metadata (entity name, uploader)
- **Processing pipeline:** OCR + layout parsing → agentic clause extraction (Negative Covenants, EBITDA Definition, Total Debt, Interest Coverage Ratio, Lien Restrictions) → financial validation → confidence scoring (Green/Amber)
- **Split-view dashboard:** Left = interactive PDF viewer; Right = structured table. Click row → scroll PDF to page and highlight.
- **Audit trail:** Per-field source paragraph, extraction timestamp, model, reviewer, before/after edits
- **Human-in-the-loop:** Inline editing for low-confidence extractions, reviewer logging
- **Natural language search:** Portfolio search over documents (pgvector-ready)
- **Export:** Excel covenant sheet, REST `GET /documents/{id}/structured-data`, JSON export
- **vLEI placeholder:** Entity profile with Verifiable Legal Entity Identifier field (integration-ready)

## Quick start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15
- Redis (optional, for Celery)

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

Copy env and set database URL:

```bash
cp .env.example .env
# Edit .env: DATABASE_URL, SECRET_KEY, etc.
```

Create the database and run migrations (tables):

```bash
python init_db.py
python seed.py   # demo user: demo@covenantai.com / demo1234, plus sample document
```

Start API:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). Sign up or use **demo@covenantai.com** / **demo1234** after running the seed.

### 3. Sample credit agreement

- After `seed.py`, a sample document **sample_credit_agreement.pdf** (minimal placeholder PDF) and extracted clauses are available in the dashboard.
- To test with a real multi-page PDF, use the dashboard upload (drag-and-drop). The pipeline will run and populate the split-view.

## Project structure

```
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app, CORS, routes
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── auth.py           # JWT, bcrypt
│   │   ├── dependencies.py   # get_current_user, require_role
│   │   ├── models/           # User, Document, ExtractedClause, FinancialMetric, AuditLog, Embedding
│   │   ├── schemas/
│   │   ├── routes/           # auth, documents, clauses, search, export, entity_profile
│   │   └── services/         # user, document, extraction (mock + RAG-ready), audit, search
│   ├── init_db.py
│   ├── seed.py
│   └── requirements.txt
├── frontend/
│   ├── app/                  # App Router pages (login, signup, dashboard, dashboard/[id], search)
│   ├── components/           # Layout, PdfViewer, StatusBadge, ConfidenceBadge, UploadZone, modals
│   ├── contexts/             # AuthContext
│   └── lib/api.ts
└── README.md
```

## API overview

| Method | Path | Description |
|--------|------|-------------|
| POST | /api/auth/signup | Register |
| POST | /api/auth/login | Login (JWT) |
| POST | /api/documents/upload | Upload PDF (multipart) |
| GET | /api/documents | List documents |
| GET | /api/documents/{id} | Document detail |
| GET | /api/documents/{id}/file | PDF file (stream) |
| GET | /api/documents/{id}/structured-data | Clauses + financial metrics (JSON) |
| GET | /api/clauses?document_id= | List clauses |
| PATCH | /api/clauses/{id} | Human-in-the-loop edit |
| GET | /api/clauses/{id}/audit-trail | Audit entries for clause |
| POST | /api/search | NL portfolio search |
| GET | /api/export/documents/{id}/excel | Excel export |
| GET | /api/export/documents/{id}/json | JSON export |
| GET/PATCH | /api/entity-profile/{document_id} | Entity profile & vLEI placeholder |

## Configuration

- **Backend:** `.env` (or env vars): `DATABASE_URL`, `SECRET_KEY`, `UPLOAD_DIR`, `REDIS_URL`, `UNSTRUCTURED_API_KEY` / `LLAMA_PARSE_API_KEY` (optional).
- **Frontend:** `NEXT_PUBLIC_API_URL` (default `http://localhost:8000/api`).

## Security

- Passwords hashed with bcrypt; JWT for sessions.
- Use HTTPS and strong `SECRET_KEY` in production.
- Encrypted DB connection (e.g. `sslmode=require`) and secure file storage recommended.

## License

MIT.
