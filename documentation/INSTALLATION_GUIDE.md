# Installation Guide (Windows 11)

## Prerequisites
- **Python 3.11 – 3.14** (tested locally on Python `3.14.0` 64-bit)
- **Node.js 18+** and **npm** (tested locally on Node.js `v24.11.1`, npm `11.6.2`)
- **Git** (tested on `2.51.2.windows.1`)
- *(Optional)* **PostgreSQL** — if not installed/running, StartupIQ automatically uses SQLite fallback.
- *(Optional)* **Gemini or OpenAI-compatible API key** — for live LLM idea critique (`LLM_PROVIDER` in `.env`).

## Step-by-Step Setup
```powershell
# 1. Create and activate a dedicated Python virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install backend dependencies
pip install -r requirements.txt

# 3. Create environment file
Copy-Item .env.example .env

# 4. Install frontend dependencies
npm.cmd --prefix frontend install

# 5. Initialize database
python -m database.init_db

# 6. Download Crunchbase dataset, preprocess, generate EDA, and train ML models
python -m dataset.acquire
python -m dataset.preprocess
python -m dataset.eda
python -m machine_learning.train
```

## Notes
- **Port 8000 already in use:** If `uvicorn` reports `[Errno 10048]` on port `8000`, run backend on `--port 8001` and set `$env:VITE_API_BASE_URL='http://127.0.0.1:8001'` before `npm.cmd --prefix frontend run dev`.
- **GPU / CUDA:** Training runs cleanly on CPU in ~40 seconds. No CUDA setup is required for Scikit-learn/XGBoost training on `6,295` rows.
- **Never commit `.env`:** Secrets remain excluded by `.gitignore`.
