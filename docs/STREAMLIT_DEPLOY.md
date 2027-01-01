# Streamlit Deployment: Neat Standard

## What to upload to GitHub

Upload the full revised folder. Streamlit only needs these at minimum:

```text
streamlit_app.py
requirements.txt
.streamlit/config.toml
streamlit_web/local_api.js
frontend/
backend/app/seed_data.py
```

Keeping `backend/` also preserves normal web app mode.

## Local test first

Windows PowerShell:

```powershell
cd cluck-and-crust-streamlit-webapp
python -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Mac or Linux:

```bash
cd cluck-and-crust-streamlit-webapp
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Test checklist:

- Home page images load.
- Menu search and filters work.
- Add to cart, checkout with COD.
- Checkout with UPI sandbox.
- Track order code.
- Login as admin and advance kitchen order.
- Reserve a table.
- Backend Console test buttons return JSON.

## GitHub push

```bash
git init
git add .
git status
git commit -m "Cluck and Crust Streamlit web app"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/cluck-and-crust-streamlit.git
git push -u origin main
```

Check `git status` before commit. `.streamlit/secrets.toml` must not be committed.

## Streamlit Community Cloud

1. Open `share.streamlit.io`.
2. Sign in with GitHub.
3. Click **Create app**.
4. Repository: `YOUR_USERNAME/cluck-and-crust-streamlit`.
5. Branch: `main`.
6. Main file path: `streamlit_app.py`.
7. Advanced settings: Python `3.11` or `3.12`.
8. Secrets: leave empty for demo mode.
9. Click **Deploy**.

## Optional real backend mode

Deploy backend on Render or Railway first. Then Streamlit Cloud **Settings > Secrets**:

```toml
API_BASE_URL = "https://your-backend.onrender.com"
```

Reboot the Streamlit app after saving secrets.

## Troubleshooting

| Problem | Fix |
|---|---|
| Blank page | Main file path must be `streamlit_app.py`, not `backend/run.py` |
| Module not found | Check `requirements.txt` has `streamlit` and `Pillow`, then reboot |
| Images missing | Keep `frontend/assets/img/*.jpg` in GitHub, or set `IMAGE_BASE_URL` |
| Old menu showing | Sidebar **Clear bundle cache**, then refresh |
| Demo data messy | Sidebar **Reset demo data** |
| Orders not shared between phones | Local mode is per browser. Use `API_BASE_URL` real backend mode |
| Razorpay webhook | Webhook goes to backend deployment, never to Streamlit |
