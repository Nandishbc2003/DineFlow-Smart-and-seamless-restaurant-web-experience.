import json, secrets, string, time
from .router import ApiError
from .security import decode_token

def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")

def code(prefix="CC"):
    suffix = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))
    return f"{prefix}-{time.strftime('%Y')}-{suffix}"

def rows(cursor):
    return [dict(r) for r in cursor.fetchall()]

def one(cursor):
    r = cursor.fetchone()
    return dict(r) if r else None

def public_user(u):
    if not u: return None
    return {k: u.get(k) for k in ("id","name","email","phone","role","loyalty_points","created_at")}

def current_user(ctx, required=False, roles=None):
    auth = ctx.headers.get("authorization", "")
    token = auth[7:] if auth.lower().startswith("bearer ") else ""
    payload = decode_token(token) if token else None
    user = None
    if payload:
        user = one(ctx.db.execute("SELECT * FROM users WHERE id=?", (payload["sub"],)))
    ctx.user = user
    if required and not user:
        raise ApiError(401, "unauthorized", "Login required")
    if roles and (not user or user["role"] not in roles):
        raise ApiError(403, "forbidden", f"Requires role: {', '.join(roles)}")
    return user

def audit(ctx, action, entity="", entity_id="", details=None):
    ctx.db.execute(
        "INSERT INTO audit_log(actor,action,entity,entity_id,details,created_at) VALUES(?,?,?,?,?,?)",
        ((ctx.user or {}).get("email","guest"), action, entity, str(entity_id),
         json.dumps(details or {}), now()))

def notify(ctx, title, body, kind="info", user_id=None):
    ctx.db.execute(
        "INSERT INTO notifications(user_id,title,body,kind,created_at) VALUES(?,?,?,?,?)",
        (user_id, title, body, kind, now()))

def paginate(ctx, items):
    try:
        page = max(1, int(ctx.query.get("page", 1)))
        size = min(100, max(1, int(ctx.query.get("page_size", 50))))
    except ValueError:
        page, size = 1, 50
    start = (page - 1) * size
    return {"items": items[start:start+size], "page": page, "page_size": size, "total": len(items)}
