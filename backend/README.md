# Dalil Legal Backend (`dalil-legal-backend`)

Production-ready FastAPI backend for **Dalil Legal** (`https://dalillegal-frontend-two.vercel.app/`), a Moroccan LegalTech intelligence platform.

## Stack
- Python 3.11+ / FastAPI / Uvicorn
- PostgreSQL (Supabase) + SQLAlchemy 2 + Alembic + `pgvector`
- Supabase Auth (JWT / session verification)
- Groq API (`httpx`) for multilingual Moroccan legal assistance (Darija, Arabic, French, English)
- ReportLab for PDF template generation
- Pytest automated test suite

## Quick Start (Local)
```bash
cd dalil-legal-backend
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

Open Swagger UI at `https://dalillegal.vercel.app/docs` and ReDoc at `https://dalillegal.vercel.app/redoc`.

## Database & Supabase Setup
1. Create a Supabase project and copy `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, and `SUPABASE_SECRET_KEY` into `.env`.
2. Run Alembic migrations:
   ```bash
   alembic upgrade head
   ```
3. Apply Row Level Security policies in Supabase SQL Editor using `supabase/rls_policies.sql`.

## Automated Tests
```bash
pytest -v
```

## Render Deployment
`render.yaml` is preconfigured for Render Web Services:
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Health Check Path**: `/api/v1/health`

Set `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SECRET_KEY`, `GROQ_API_KEY`, and `JWT_SECRET_KEY` in Render Dashboard.
