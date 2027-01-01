# Deployment Guide — Cluck & Crust

One rule everywhere: the start command is `python backend/run.py`
and the app reads the `PORT` environment variable. No build step, no pip.

---

## 1. Local computer (after unzipping)

```bash
# 1) Unzip, then enter the folder
cd cluck-and-crust-fullstack

# 2) Check Python (3.9 or newer)
python --version          # Windows
python3 --version         # Mac / Linux

# 3) Run
python backend/run.py     # Windows
python3 backend/run.py    # Mac / Linux

# 4) Open in browser
#    http://localhost:8000            website
#    http://localhost:8000/#/admin    admin (admin@cluckandcrust.in / admin123)
#    http://localhost:8000/#/backend  live API console

# 5) Run the end-to-end test (optional, second terminal)
python tests/test_api.py

# Stop the server: Ctrl + C
# Reset all data: stop server, delete database/cluck_crust.db, start again
```

Custom port:
```bash
PORT=9000 python3 backend/run.py                 # Mac/Linux
set PORT=9000 && python backend\run.py            # Windows CMD
$env:PORT=9000; python backend\run.py            # Windows PowerShell
```

---

## 2. Docker (any server / laptop)

```bash
cd cluck-and-crust-fullstack
docker compose up --build -d
docker compose logs -f
# open http://localhost:8000
docker compose down        # stop (database volume is kept)
```

Plain Docker without compose:
```bash
docker build -t cluck-and-crust .
docker run -d --name cluck -p 8000:8000 -v cluck_data:/data \
  -e SECRET_KEY=your-long-random-secret cluck-and-crust
```

---

## 3. Render (easiest free/cheap hosting)

1. Push this folder to a GitHub repository:
   ```bash
   cd cluck-and-crust-fullstack
   git init && git add . && git commit -m "Cluck and Crust full-stack"
   git branch -M main
   git remote add origin https://github.com/YOURNAME/cluck-and-crust.git
   git push -u origin main
   ```
2. Render dashboard → **New → Blueprint** → pick the repo.
   `render.yaml` in this project creates the web service + 1 GB disk
   automatically (health check `/api/health`, start `python backend/run.py`).
3. Or manually: **New → Web Service** → Build Command: `echo ok` →
   Start Command: `python backend/run.py` → add env `SECRET_KEY`.
4. Add a **Disk** mounted at `/var/data` and env
   `DATABASE_PATH=/var/data/cluck_crust.db` so orders survive restarts.
   (Free tier has no disk: data resets on redeploy — fine for demo.)

---

## 4. Railway

1. Push to GitHub (commands above).
2. Railway → **New Project → Deploy from GitHub repo**.
3. Railway reads `Procfile` (`web: python backend/run.py`) automatically.
4. Variables tab: add `SECRET_KEY`. Add a **Volume** mounted at `/data`
   and set `DATABASE_PATH=/data/cluck_crust.db` for persistent orders.
5. Settings → Networking → **Generate Domain**.

---

## 5. VPS (Ubuntu) with Nginx + systemd

```bash
# On the server
sudo apt update && sudo apt install -y python3 nginx git
git clone https://github.com/YOURNAME/cluck-and-crust.git /opt/cluck
cd /opt/cluck

# systemd service
sudo tee /etc/systemd/system/cluck.service > /dev/null <<'UNIT'
[Unit]
Description=Cluck and Crust
After=network.target
[Service]
WorkingDirectory=/opt/cluck
Environment=PORT=8000
Environment=SECRET_KEY=your-long-random-secret
Environment=DATABASE_PATH=/opt/cluck/database/cluck_crust.db
ExecStart=/usr/bin/python3 backend/run.py
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable --now cluck
curl http://localhost:8000/api/health

# Nginx reverse proxy (SSE needs buffering off)
sudo tee /etc/nginx/sites-available/cluck > /dev/null <<'NGINX'
server {
    listen 80;
    server_name yourdomain.in;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_buffering off;          # required for /api/events live stream
        proxy_read_timeout 3600s;
    }
}
NGINX
sudo ln -s /etc/nginx/sites-available/cluck /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

# Free HTTPS
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.in
```

Update later: `cd /opt/cluck && git pull && sudo systemctl restart cluck`

---

## 6. Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `PORT` | 8000 | Port the platform gives you |
| `HOST` | 0.0.0.0 | Bind address |
| `SECRET_KEY` | dev value | JWT signing — MUST change in production |
| `DATABASE_PATH` | database/cluck_crust.db | Put on persistent disk |
| `RAZORPAY_KEY_ID` | (blank = sandbox) | Live payments |
| `RAZORPAY_KEY_SECRET` | | Signature verification |
| `RAZORPAY_WEBHOOK_SECRET` | | Webhook verification |
| `CORS_ORIGIN` | * | Lock to your domain in production |

---

## 7. Go live with Razorpay payments

1. Razorpay Dashboard → Settings → API Keys → generate **Live** keys.
2. Set `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` in your host's env vars.
3. In `frontend/index.html` add checkout.js and open Razorpay Checkout with
   the `provider_order_id` returned by `POST /api/payments/create`, then send
   `razorpay_payment_id` + `razorpay_signature` to `POST /api/payments/verify`
   (server already verifies the HMAC — see backend/app/routes/orders.py).
4. Razorpay Dashboard → Webhooks → URL `https://yourdomain.in/api/webhooks/razorpay`,
   events: payment.captured, payment.failed. Set `RAZORPAY_WEBHOOK_SECRET`.
   Note: production webhook verification must HMAC the raw request body;
   the receiver endpoint is ready for that upgrade.
5. Test with a real Rs.1 order, then refund it from the Razorpay dashboard.

Until keys are set, payments run in **sandbox mode** and no money moves.

---

## 8. Backups & data

```bash
# Backup (SQLite, safe while running thanks to WAL)
sqlite3 database/cluck_crust.db ".backup backup-$(date +%F).db"
# or simply copy the file while the server is stopped
cp database/cluck_crust.db backup.db

# Inspect
sqlite3 database/cluck_crust.db ".tables"
sqlite3 database/cluck_crust.db "SELECT code,total,status FROM orders;"
```

## 9. Troubleshooting

| Problem | Fix |
|---|---|
| `python: command not found` | Use `python3`, or install from python.org (tick "Add to PATH" on Windows) |
| Port already in use | `PORT=9000 python backend/run.py` |
| Orders disappear after redeploy | Database not on persistent disk — see Render/Railway volume steps |
| Live tracking not updating behind Nginx | Add `proxy_buffering off;` (see VPS config) |
| Admin login fails after data reset | DB re-seeded: admin@cluckandcrust.in / admin123 |
| Want fresh demo data | Stop server, delete `database/cluck_crust.db*`, start again |
