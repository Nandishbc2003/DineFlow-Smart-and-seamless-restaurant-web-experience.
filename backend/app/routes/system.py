import time
from ..config import APP_NAME, APP_VERSION
from ..realtime import hub
from ..utils import rows

START = time.time()
ROUTER = None  # injected by main.py

def health(ctx):
    db_ok = True
    try:
        ctx.db.execute("SELECT 1")
    except Exception:
        db_ok = False
    return 200, {"status": "ok" if db_ok else "degraded", "app": APP_NAME,
                 "version": APP_VERSION, "database": "sqlite" if db_ok else "error",
                 "uptime_seconds": int(time.time() - START),
                 "live_connections": hub.online,
                 "products": ctx.db.execute("SELECT COUNT(*) n FROM products").fetchone()["n"],
                 "outlets": ctx.db.execute("SELECT COUNT(*) n FROM outlets").fetchone()["n"],
                 "credit_memos": ctx.db.execute("SELECT COUNT(*) n FROM credit_memos").fetchone()["n"],
                 "orders": ctx.db.execute("SELECT COUNT(*) n FROM orders").fetchone()["n"]}

def api_index(ctx):
    return 200, {"app": APP_NAME, "version": APP_VERSION,
                 "realtime": "GET /api/events (Server-Sent Events)",
                 "auth": "Authorization: Bearer <JWT from /api/auth/login>",
                 "endpoints": ROUTER.catalogue() if ROUTER else []}

def openapi(ctx):
    paths = {}
    for e in (ROUTER.catalogue() if ROUTER else []):
        paths.setdefault(e["path"], {})[e["method"].lower()] = {
            "summary": e["summary"], "responses": {"200": {"description": "OK"}}}
    return 200, {"openapi": "3.0.0",
                 "info": {"title": APP_NAME, "version": APP_VERSION}, "paths": paths}

def events_history(ctx):
    return 200, {"items": hub.history[-30:], "live_connections": hub.online}

def register_routes(r):
    r.get("/api/health", health, "Health check for Render/Railway/Docker")
    r.get("/api/docs", api_index, "Machine-readable API catalogue")
    r.get("/api/openapi.json", openapi, "OpenAPI 3.0 description")
    r.get("/api/events/history", events_history, "Recent real-time events")
