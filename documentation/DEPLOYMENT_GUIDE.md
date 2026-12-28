# Deployment & Setup Guide

## 1. Local Windows Development Setup

### Backend & ML Environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

### Database Configuration
- **PostgreSQL (Recommended for Production):**
  1. Start PostgreSQL and create database `startup_validation_db`.
  2. Set `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB` in `.env`.
  3. Initialize tables: `python -m database.init_db` (or run `database/schema.sql`).
- **SQLite Fallback (Zero-Setup Local Dev):**
  Keep `ALLOW_SQLITE_FALLBACK=true` in `.env`; if PostgreSQL is unreachable, SQLAlchemy automatically initializes `database/local_startup_validation.db`.

### Dataset & ML Pipeline (Reproducible)
```powershell
python -m dataset.acquire
python -m dataset.preprocess
python -m dataset.eda
python -m machine_learning.train
```

### Frontend Environment
```powershell
npm.cmd --prefix frontend install
```

### Run Locally
Terminal 1 (FastAPI):
```powershell
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```
Terminal 2 (React + Vite):
```powershell
npm.cmd --prefix frontend run dev
```

## 2. Production Cloud Deployment Notes
- **Frontend:** Build static assets (`npm.cmd --prefix frontend run build`) and serve `frontend/dist` via Vercel, Netlify, Cloudflare Pages, or Nginx, setting `VITE_API_BASE_URL` to your deployed FastAPI URL.
- **Backend:** Run `uvicorn backend.main:app --host 0.0.0.0 --port $PORT --workers 2` behind HTTPS reverse proxy (Render, Railway, AWS ECS, or Fly.io) connected to managed PostgreSQL (`DATABASE_URL`) and `ALLOW_SQLITE_FALLBACK=false`.
