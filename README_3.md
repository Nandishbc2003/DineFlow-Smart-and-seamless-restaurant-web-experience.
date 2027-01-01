# Cluck & Crust AI Startup Ready: Streamlit + Normal Web App + 50 AI Features

Revised build with **PDF docs restored**, **50 advanced AI restaurant features**, and **two run modes from the same zip**.

## Mode 1: Streamlit web app, recommended for Streamlit Cloud

The normal 41-page web app renders inside Python. Page 41 is **AI Startup Lab** at `#/ai-lab`.

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open `http://localhost:8501`.

How it works:

- `streamlit_app.py` reads `frontend/index.html`, `frontend/css/styles.css` and `frontend/js/app.js`.
- Python inlines CSS and JavaScript into one HTML bundle.
- Python embeds optimized images from `frontend/assets/img/` as data URIs.
- `streamlit_web/local_api.js` answers the same `/api/...` calls inside the browser.
- Menu, cart, checkout, tracking, reservations, loyalty, reviews, admin and kitchen board work in Streamlit local demo mode.
- Demo data saves in browser `localStorage`. Use sidebar **Reset demo data** for a fresh seed.

Demo logins:

| Role | Email | Password |
|---|---|---|
| Customer | demo@cluckandcrust.in | demo123 |
| Admin | admin@cluckandcrust.in | admin123 |
| Kitchen | kitchen@cluckandcrust.in | kitchen123 |

## Mode 2: Normal full-stack web app

Original backend mode is unchanged.

```bash
python backend/run.py
```

Open `http://localhost:8000`.

This mode uses:

- `frontend/js/api.js` with real HTTP calls
- `backend/` Python API server
- SQLite database at `database/cluck_crust.db`
- Server-Sent Events at `/api/events`
- Razorpay sandbox, or live keys from environment variables

## Deploy on Streamlit Community Cloud

1. Push this folder to GitHub.
2. Open `share.streamlit.io` and sign in with GitHub.
3. Create app.
4. Repository: your repo.
5. Branch: `main`.
6. Main file path: `streamlit_app.py`.
7. Python version: `3.11` or `3.12`.
8. Deploy.

No secrets are required for local demo mode.

## Optional: Streamlit + real backend

Deploy `backend/` separately on Render or Railway, then add this in Streamlit Cloud **Settings > Secrets**:

```toml
API_BASE_URL = "https://your-backend.onrender.com"
```

Then the same web app inside Streamlit calls real backend APIs and real-time events. Use this for real orders, shared admin data and Razorpay webhooks.

Optional image CDN or GitHub raw base:

```toml
IMAGE_BASE_URL = "https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/frontend/assets/img/"
```

Leave `IMAGE_BASE_URL` empty to embed images automatically.

## Folder map

```text
streamlit_app.py              Streamlit entry file, deploy this
requirements.txt              streamlit + Pillow
.streamlit/config.toml        Streamlit theme
.streamlit/secrets.toml.example
streamlit_web/local_api.js    Browser API engine for Streamlit mode
frontend/                     Normal web app UI, 40 pages
backend/                      Normal Python backend APIs
database/schema.sql           SQLite schema reference
tests/test_api.py             Backend API tests
docs/STREAMLIT_DEPLOY.md      Step-by-step Streamlit deployment
API.md                        Backend API catalogue
DEPLOYMENT.md                 Normal backend deployment notes
```

## Important truth

Streamlit local mode is perfect for demo, portfolio and owner preview. It is not a shared production database: each browser has its own local data. For real restaurant operations, use Mode 2 backend, or Streamlit with `API_BASE_URL` pointing to the deployed backend.


## AI Startup Lab: 50 advanced features

Open `#/ai-lab` in either mode.

- Customer AI: taste profile, recommendation, combo builder, chat concierge, veg guard.
- Kitchen AI: demand forecast, prep planner, stockout predictor, wastage reducer.
- Delivery AI: delay predictor, batching, address cleaner, pickup predictor.
- Growth AI: churn, winback, coupon optimizer, sentiment miner, dynamic price guardrail.
- Founder AI: revenue forecast, menu engineering, GST anomaly checker, CEO daily brief.

Docs:

- `docs/pdfs/` - 22 PDFs: original 20 detailed PDFs plus AI 50 and startup pitch PDFs.
- `docs/PDF_INDEX.md` - PDF index with page counts.
- `docs/AI_50_FEATURES_STARTUP_READY.md` - full 50-feature blueprint.
- `docs/AI_50_Features_Tracker.xlsx` - tracker, 90-day roadmap and KPI dashboard.
- `scripts/generate_ai_docs.py` - regenerate AI docs from `backend/app/ai_engine.py`.

AI APIs: `/api/ai/features`, `/api/ai/recommend`, `/api/ai/combo`,
`/api/ai/forecast`, `/api/ai/pricing`, `/api/ai/sentiment`, `/api/ai/chat`,
`/api/ai/inventory`, `/api/ai/churn`, `/api/ai/ceo-brief`.


## Audit fix: buttons + backend + neumorphism

- Read `docs/AUDIT_FIX_REPORT.md` for the full aspect-by-aspect audit.
- Streamlit local backend works without secret keys.
- Safe storage, hash-click delegation, explicit button handlers and seed fallback fix dead buttons inside the Streamlit iframe.
- UI follows neumorphism Soft UI standard: same surface/background, dual shadows, inset inputs and pressed states.
