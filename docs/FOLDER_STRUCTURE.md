# Folder Structure

```text
cluck-and-crust-ai-startup-ready/
├── streamlit_app.py           <- STREAMLIT ENTRY: streamlit run streamlit_app.py
├── requirements.txt           <- streamlit + Pillow
├── .streamlit/
│   ├── config.toml            <- Streamlit theme
│   └── secrets.toml.example   <- optional API_BASE_URL / IMAGE_BASE_URL
├── streamlit_web/
│   └── local_api.js           <- browser API engine inside Streamlit
├── README.md                  <- start here, both run modes
├── docs/STREAMLIT_DEPLOY.md   <- Streamlit Cloud step-by-step
├── docs/PDF_INDEX.md          <- 22 PDF index
├── docs/pdfs/                 <- 20 detailed PDFs + 2 AI startup PDFs
├── docs/AI_50_FEATURES_STARTUP_READY.md
├── docs/AI_50_Features_Tracker.xlsx
├── DEPLOYMENT.md              <- normal backend deploy guide
├── API.md                     <- backend API catalogue
├── .env.example               <- backend env template
├── Dockerfile / render.yaml   <- normal backend deployment
├── backend/
│   ├── run.py                 <- NORMAL WEB APP: python backend/run.py
│   └── app/                   <- APIs, SQLite, auth, pricing, realtime
│       ├── ai_engine.py       <- 50 AI features + live demo engines
│       └── routes/ai.py       <- /api/ai/* routes
├── frontend/
│   ├── index.html             <- shell, nav, footer, 41 pages linked
│   ├── css/styles.css         <- brand palette, dark mode, mobile nav
│   ├── js/api.js              <- normal backend API client
│   ├── js/app.js              <- 41-page SPA + AI Lab + admin + backend console
│   └── assets/img/            <- 28 food photos
├── database/schema.sql
├── scripts/
│   ├── start.bat / start.sh                 <- normal backend mode
│   └── start_streamlit.bat / .sh            <- Streamlit mode
├── scripts/generate_ai_docs.py <- regenerate AI MD, Excel and PDFs
└── tests/test_api.py          <- backend + AI end-to-end test
```

Rule of thumb: Streamlit rendering lives in `streamlit_app.py`, Streamlit local API logic in `streamlit_web/local_api.js`, real business rules in `backend/app/services.py`, screens in `frontend/js/app.js`, menu seed in `backend/app/seed_data.py`.
