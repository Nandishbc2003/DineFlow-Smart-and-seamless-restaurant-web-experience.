# Architecture

```
Browser (frontend SPA, hash routing, 40 pages)
   |  fetch JSON                ^ EventSource (SSE)
   v                            |
Python HTTP server (backend/app/main.py, ThreadingHTTPServer)
   |-- Router -> routes/*.py handlers (Context: body/query/user/db)
   |-- services.py  pricing engine (single source of truth for money)
   |-- security.py  PBKDF2 password hashing + HS256 JWT
   |-- realtime.py  event hub -> /api/events subscribers
   v
SQLite (database/cluck_crust.db, WAL mode, auto-seeded)
```

Design choices:
- **Server-priced cart**: frontend never decides totals; `/api/cart/quote`
  and order creation recompute from DB prices.
- **Roles**: customer / kitchen / admin enforced per endpoint.
- **Audit + notifications**: important actions write audit_log and notifications.
- **Real-time**: SSE is one-way server to browser, exactly what order
  tracking and kitchen boards need, and it auto-reconnects.
- **Scale path**: SQLite handles a single restaurant easily. For multi-outlet
  high volume, move to PostgreSQL behind Nginx, or port routes 1:1 to FastAPI.
