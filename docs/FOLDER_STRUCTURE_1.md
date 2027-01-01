# Folder Structure

```text
cluck-and-crust-streamlit-webapp/
├── streamlit_app.py           <- STREAMLIT ENTRY: streamlit run streamlit_app.py
├── requirements.txt           <- streamlit + Pillow
├── .streamlit/
│   ├── config.toml            <- Streamlit theme
│   └── secrets.toml.example   <- optional API_BASE_URL / IMAGE_BASE_URL
├── streamlit_web/
│   └── local_api.js           <- browser API engine inside Streamlit
├── README.md                  <- start here, both run modes
├── docs/STREAMLIT_DEPLOY.md   <- Streamlit Cloud step-by-step
├── DEPLOYMENT.md              <- normal backend deploy guide
├── API.md                     <- backend API catalogue
├── .env.example               <- backend env template
├── Dockerfile / render.yaml   <- normal backend deployment
├── backend/
│   ├── run.py                 <- NORMAL WEB APP: python backend/run.py
│   └── app/                   <- APIs, SQLite, auth, pricing, realtime
├── frontend/
│   ├── index.html             <- shell, nav, footer, 40 pages linked
│   ├── css/styles.css         <- brand palette, dark mode, mobile nav
│   ├── js/api.js              <- normal backend API client
│   ├── js/app.js              <- 40-page SPA + admin + backend console
│   └── assets/img/            <- 28 food photos
├── database/schema.sql
├── scripts/
│   ├── start.bat / start.sh                 <- normal backend mode
│   └── start_streamlit.bat / .sh            <- Streamlit mode
└── tests/test_api.py          <- backend end-to-end test
```

Rule of thumb: Streamlit rendering lives in `streamlit_app.py`, Streamlit local API logic in `streamlit_web/local_api.js`, real business rules in `backend/app/services.py`, screens in `frontend/js/app.js`, menu seed in `backend/app/seed_data.py`.
