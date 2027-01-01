# Cluck & Crust update: 448 dishes, 40 locations, invoice + credit memo PDFs

## What changed
- Menu: 48 base dishes + 400 expansion dishes = 448 items (`backend/app/menu_expansion.py`)
- Locations: 40 Bengaluru outlets with area, zone, pincode, landmark, website and Google Maps directions links (`backend/app/locations.py`)
- PDF engine with no extra packages (`backend/app/pdf.py`)
- Invoice PDF per order, credit memo issue/list/download, menu PDF, locations PDF, admin report PDF (`backend/app/routes/documents.py`)
- Existing databases auto-sync on boot: new dishes/outlets are added, orders/users are kept
- Frontend + Streamlit local mode both get download buttons and credit memo screens

## Important file names (Linux is case-sensitive)
Correct: `locations.py`, `menu_expansion.py`, `pdf.py`, `seed_data.py`
Wrong: `Locations.py`, `Menu-Expansion.py`, `Pdf.py`, `Seed-Data.py` (delete these if uploaded)

## Apply in GitHub Codespaces
Drag the zip into the repo root in Explorer (same level as `streamlit_app.py`), then run:

```bash
cd /workspaces/DineFlow-Smart-and-seamless-restaurant-web-experience.
git pull --rebase origin main
ls *.zip
unzip -o cluck-crust-448-menu-40-locations-invoice-credit-memo-update.zip -d .
rm cluck-crust-448-menu-40-locations-invoice-credit-memo-update.zip
git rm --ignore-unmatch backend/app/Locations.py backend/app/Menu-Expansion.py backend/app/Pdf.py backend/app/Seed-Data.py
python3 -B tests/test_api.py
git status --short
git add backend/app/menu_expansion.py backend/app/locations.py backend/app/pdf.py backend/app/seed_data.py backend/app/database.py backend/app/main.py backend/app/utils.py backend/app/routes/documents.py backend/app/routes/orders.py backend/app/routes/reservations.py backend/app/routes/admin.py backend/app/routes/system.py frontend/js/api.js frontend/js/app.js streamlit_web/local_api.js streamlit_app.py tests/test_api.py database/schema.sql UPDATE_NOTES.md
git commit -m "Add 448 dishes, 40 Bengaluru locations, invoice and credit memo PDFs"
git push origin main
```

If push is rejected again (remote moved), run:

```bash
git pull --rebase origin main
git push origin main
```

Do not paste file paths alone in terminal. Every line must start with a command
like `git`, `unzip`, `python3`, `ls`, `cd` or `rm`.
