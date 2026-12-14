# Resume Analyzer + Job Matcher

A full-stack FastAPI + Vanilla JS application structured with a **4-Layer Architecture (`Router → Controller → Service → Repository`)** that extracts text from PDF resumes, evaluates ATS readiness with a detailed 100-point breakdown, identifies skills across 9 categories, and matches resumes against job descriptions using weighted skill coverage and pure-Python TF-IDF cosine similarity.

## Architecture (4 Layers)

```text
app/
├── routers/          # Layer 1: FastAPI APIRouters & DI wiring (pages, resumes, matching)
├── controllers/      # Layer 2: HTTP orchestration & AppError -> HTTPException mapping
├── services/         # Layer 3: Business logic, PDF extraction, ATS analyzer, JD matcher
├── repositories/     # Layer 4: SQLite persistence & local PDF file storage
├── data/             # Static skills taxonomy, action verbs, role profiles, sample JDs
├── config.py         # Environment & Render/Vercel storage config
├── exceptions.py     # Framework-agnostic domain/application exceptions
├── schemas.py        # Pydantic DTOs
└── main.py           # FastAPI app bootstrap, CORS, static mount, lifespan startup
frontend/             # Single-source Web UI (served by FastAPI or deployed statically on Vercel)
api/index.py          # Vercel serverless Python entrypoint
render.yaml           # Render Blueprint config
vercel.json           # Vercel root deployment rewrites
```

## Quick Start (Local)

```powershell
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

Open **http://127.0.0.1:8000** (UI) or **http://127.0.0.1:8000/docs** (Swagger API docs).

## Running Tests

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

---

## Deploying to Render + Vercel

### Option A: Backend on Render + Frontend on Vercel (Recommended Split Setup)

1. **Push project to GitHub**:
   ```powershell
   git init
   git add .
   git commit -m "Initial commit: Resume Analyzer + Job Matcher"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```
2. **Deploy Backend on Render**:
   - Go to [Render Dashboard](https://dashboard.render.com/) → **New +** → **Blueprint** (or **Web Service**).
   - Connect your GitHub repo. `render.yaml` automatically configures:
     - Build: `pip install -r requirements.txt`
     - Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
     - Health check: `/health`
   - Copy your Render URL, e.g. `https://resume-analyzer-api.onrender.com`.
   - *(Optional)* Set `CORS_ORIGINS` on Render to your Vercel domain once deployed.
3. **Deploy Frontend on Vercel**:
   - Go to [Vercel Dashboard](https://vercel.com/) → **Add New Project** → import the same GitHub repo.
   - Set **Root Directory** to `frontend` and **Framework Preset** to `Other` → **Deploy**.
   - Either set `window.API_BASE_URL = "https://resume-analyzer-api.onrender.com";` in `frontend/config.js`, **or** click the **API URL** button in the top-right corner of the live site and paste your Render URL.

### Option B: Full-Stack Serverless Deployment on Vercel Only

- Import the GitHub repo into Vercel with **Root Directory** left as `.` (repo root).
- Vercel uses `vercel.json` + `api/index.py` automatically, and `app/config.py` switches SQLite/PDF storage to `/tmp/resume-analyzer` on Vercel (note: `/tmp` is ephemeral on serverless cold starts, and Vercel limits request bodies to ~4.5 MB).
