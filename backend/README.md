# Camp Impact Backend

FastAPI backend; all credentials from environment variables only (see project root `.env.example`).

## Setup

1. **Environment file**  
   Copy project root `.env.example` to `.env` (at `D:\upwork\David\.env`) and set at least:
   - `SUPABASE_URL` — Supabase project URL (Project Settings → API)
   - `SUPABASE_KEY` — Supabase anon or service_role key
   - `DATABASE_URL` — Postgres connection string (Supabase → Settings → Database → Connection string)

   Optional for full pipeline: `APIFY_API_KEY`, `OPENROUTER_API_KEY`, `INSTANTLY_API_KEY`.  
   Optional: `BACKEND_PORT=8000`, `FRONTEND_URL=http://localhost:3000`, `LOG_LEVEL=INFO`.

2. **Install dependencies** (from project root or from backend):
   ```bash
   pip install -r requirements.txt
   ```
   If you're in project root: `pip install -r backend/requirements.txt`

3. **Create tables** — choose one:

   **Option A — Build engine (automatic from ORM, recommended for quick Supabase setup):**
   ```bash
   # From project root; PYTHONPATH so backend is importable
   python -m backend.cli create_tables
   ```
   This creates all tables from the ORM models and seeds `city_queue` with 55 Florida cities if empty. Works with Supabase (set `DATABASE_URL` to your Supabase Postgres connection string in `.env`) or SQLite (omit `DATABASE_URL` to use `sqlite:///./camp_impact.db`).

   **Option B — Alembic migrations (versioned, reversible):**
   ```bash
   alembic -c backend/alembic.ini upgrade head
   ```
   Use when you want reversible, versioned schema changes. Requires `DATABASE_URL` in `.env` for Postgres; works with SQLite if no `DATABASE_URL` is set.

## Run (port 8000)

You can run from **inside the backend folder**:

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Or from **project root**:

```bash
# Windows PowerShell
$env:PYTHONPATH = "."
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# Windows CMD
set PYTHONPATH=.
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# Linux/macOS
PYTHONPATH=. uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

API: `http://localhost:8000`  
Docs: `http://localhost:8000/docs`

## Endpoints

- `GET /api/v1/cities/queue` — Geo-Queue (city list)
- `GET /api/v1/organizations` — List organizations (query: search, status, alignment_decision, page, page_size)
- `GET /api/v1/organizations/{id}` — Organization detail
- `POST /api/v1/suppression/manual` — Manual suppression (body: org_id or domain, reason, notes)
