from ..router import ApiError
from ..security import hash_password, verify_password, create_token
from ..utils import one, now, public_user, current_user, audit

def register(ctx):
    ctx.require("name", "email", "password")
    if len(ctx.body["password"]) < 6:
        raise ApiError(422, "weak_password", "Password must be at least 6 characters")
    email = ctx.body["email"].strip().lower()
    if one(ctx.db.execute("SELECT id FROM users WHERE email=?", (email,))):
        raise ApiError(409, "email_exists", "Account already exists. Please login.")
    cur = ctx.db.execute(
        "INSERT INTO users(name,email,phone,password_hash,role,loyalty_points,created_at)"
        " VALUES(?,?,?,?,?,?,?)",
        (ctx.body["name"], email, ctx.body.get("phone", ""),
         hash_password(ctx.body["password"]), "customer", 50, now()))
    user = one(ctx.db.execute("SELECT * FROM users WHERE id=?", (cur.lastrowid,)))
    ctx.db.execute("INSERT INTO loyalty_ledger(user_id,points,reason,created_at) VALUES(?,?,?,?)",
                   (user["id"], 50, "Welcome bonus", now()))
    ctx.user = user; audit(ctx, "auth.register", "user", user["id"])
    return 201, {"token": create_token(user), "user": public_user(user)}

def login(ctx):
    ctx.require("email", "password")
    user = one(ctx.db.execute("SELECT * FROM users WHERE email=?",
                              (ctx.body["email"].strip().lower(),)))
    if not user or not verify_password(ctx.body["password"], user["password_hash"]):
        raise ApiError(401, "bad_credentials", "Invalid email or password")
    ctx.user = user; audit(ctx, "auth.login", "user", user["id"])
    return 200, {"token": create_token(user), "user": public_user(user)}

def me(ctx):
    return 200, {"user": public_user(current_user(ctx, required=True))}

def update_profile(ctx):
    user = current_user(ctx, required=True)
    for field in ("name", "phone", "address"):
        if field in ctx.body:
            ctx.db.execute(f"UPDATE users SET {field}=? WHERE id=?", (ctx.body[field], user["id"]))
    return 200, {"user": public_user(one(ctx.db.execute("SELECT * FROM users WHERE id=?", (user["id"],))))}

def change_password(ctx):
    user = current_user(ctx, required=True)
    ctx.require("current_password", "new_password")
    if not verify_password(ctx.body["current_password"], user["password_hash"]):
        raise ApiError(401, "bad_credentials", "Current password is wrong")
    ctx.db.execute("UPDATE users SET password_hash=? WHERE id=?",
                   (hash_password(ctx.body["new_password"]), user["id"]))
    return 200, {"message": "Password updated"}

def wishlist_list(ctx):
    user = current_user(ctx, required=True)
    items = ctx.db.execute(
        "SELECT p.* FROM wishlist w JOIN products p ON p.id=w.product_id WHERE w.user_id=?",
        (user["id"],)).fetchall()
    return 200, {"items": [dict(r) for r in items]}

def wishlist_add(ctx):
    user = current_user(ctx, required=True); ctx.require("product_id")
    ctx.db.execute("INSERT OR IGNORE INTO wishlist VALUES(?,?)", (user["id"], ctx.body["product_id"]))
    return 201, {"message": "Added to wishlist"}

def wishlist_remove(ctx):
    user = current_user(ctx, required=True)
    ctx.db.execute("DELETE FROM wishlist WHERE user_id=? AND product_id=?",
                   (user["id"], ctx.params["product_id"]))
    return 200, {"message": "Removed from wishlist"}

def loyalty(ctx):
    user = current_user(ctx, required=True)
    ledger = [dict(r) for r in ctx.db.execute(
        "SELECT * FROM loyalty_ledger WHERE user_id=? ORDER BY id DESC LIMIT 50", (user["id"],))]
    pts = user["loyalty_points"]
    tier = "Gold" if pts >= 1000 else "Silver" if pts >= 400 else "Bronze"
    return 200, {"points": pts, "tier": tier, "rupee_value": pts, "ledger": ledger}

def register_routes(r):
    r.post("/api/auth/register", register, "Create customer account (+50 welcome points)")
    r.post("/api/auth/login", login, "Login, returns JWT")
    r.get("/api/auth/me", me, "Current user from JWT")
    r.patch("/api/auth/profile", update_profile, "Update name/phone/address")
    r.post("/api/auth/change-password", change_password, "Change password")
    r.get("/api/wishlist", wishlist_list, "My wishlist")
    r.post("/api/wishlist", wishlist_add, "Add product to wishlist")
    r.delete("/api/wishlist/{product_id}", wishlist_remove, "Remove from wishlist")
    r.get("/api/loyalty", loyalty, "Points, tier and ledger")
