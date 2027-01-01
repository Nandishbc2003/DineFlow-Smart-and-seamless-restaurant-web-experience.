import json
from ..realtime import hub
from ..router import ApiError
from ..services import get_settings, order_view
from ..utils import one, rows, now, current_user, audit

def admin(ctx):
    return current_user(ctx, required=True, roles=["admin", "kitchen"])

def dashboard(ctx):
    admin(ctx)
    db = ctx.db
    def scalar(sql, args=()):
        return db.execute(sql, args).fetchone()[0] or 0
    revenue = scalar("SELECT SUM(total) FROM orders WHERE status!='cancelled'")
    today = scalar("SELECT SUM(total) FROM orders WHERE date(created_at)=date('now') AND status!='cancelled'")
    by_status = {r["status"]: r["n"] for r in rows(db.execute(
        "SELECT status, COUNT(*) n FROM orders GROUP BY status"))}
    by_day = rows(db.execute(
        "SELECT date(created_at) day, COUNT(*) orders, SUM(total) revenue FROM orders"
        " WHERE status!='cancelled' GROUP BY day ORDER BY day DESC LIMIT 7"))[::-1]
    top = {}
    for o in rows(db.execute("SELECT items_json FROM orders WHERE status!='cancelled'")):
        for line in json.loads(o["items_json"] or "[]"):
            top[line["name"]] = top.get(line["name"], 0) + line["qty"]
    top_products = sorted(({"name": k, "qty": v} for k, v in top.items()),
                          key=lambda x: -x["qty"])[:5]
    return 200, {
        "revenue": round(revenue, 2), "revenue_today": round(today, 2),
        "orders": scalar("SELECT COUNT(*) FROM orders"),
        "pending_orders": scalar("SELECT COUNT(*) FROM orders WHERE status IN ('confirmed','preparing')"),
        "customers": scalar("SELECT COUNT(*) FROM users WHERE role='customer'"),
        "products": scalar("SELECT COUNT(*) FROM products"),
        "outlets": scalar("SELECT COUNT(*) FROM outlets"),
        "credit_memos": scalar("SELECT COUNT(*) FROM credit_memos"),
        "reservations": scalar("SELECT COUNT(*) FROM reservations WHERE status='confirmed'"),
        "avg_order_value": round(revenue / max(1, scalar(
            "SELECT COUNT(*) FROM orders WHERE status!='cancelled'")), 2),
        "orders_by_status": by_status, "revenue_by_day": by_day,
        "top_products": top_products,
        "low_stock": rows(db.execute("SELECT id,name,stock FROM products WHERE stock<=15 ORDER BY stock")),
        "recent_orders": [order_view(o) for o in rows(db.execute(
            "SELECT * FROM orders ORDER BY id DESC LIMIT 8"))],
        "live_connections": hub.online,
    }

def customers(ctx):
    admin(ctx)
    items = rows(ctx.db.execute(
        "SELECT u.id,u.name,u.email,u.phone,u.role,u.loyalty_points,u.created_at,"
        " COUNT(o.id) orders, COALESCE(SUM(o.total),0) spent FROM users u"
        " LEFT JOIN orders o ON o.user_id=u.id GROUP BY u.id ORDER BY spent DESC"))
    return 200, {"items": items}

def inventory(ctx):
    admin(ctx)
    return 200, {"items": rows(ctx.db.execute(
        "SELECT id,name,category,stock,available,price FROM products ORDER BY stock ASC"))}

def inventory_adjust(ctx):
    admin(ctx)
    ctx.require("delta")
    ctx.db.execute("UPDATE products SET stock=MAX(stock+?,0) WHERE id=?",
                   (int(ctx.body["delta"]), ctx.params["id"]))
    p = one(ctx.db.execute("SELECT id,name,stock FROM products WHERE id=?", (ctx.params["id"],)))
    audit(ctx, "inventory.adjust", "product", ctx.params["id"], ctx.body)
    hub.publish("inventory.updated", p)
    return 200, {"product": p}

def coupon_create(ctx):
    current_user(ctx, required=True, roles=["admin"])
    ctx.require("code", "kind", "value")
    ctx.db.execute(
        "INSERT OR REPLACE INTO coupons(code,kind,value,max_discount,min_order,description,active)"
        " VALUES(?,?,?,?,?,?,1)",
        (ctx.body["code"].upper(), ctx.body["kind"], ctx.body["value"],
         ctx.body.get("max_discount", ctx.body["value"]), ctx.body.get("min_order", 0),
         ctx.body.get("description", "")))
    audit(ctx, "coupon.create", "coupon", ctx.body["code"])
    return 201, {"message": "Coupon saved"}

def coupon_delete(ctx):
    current_user(ctx, required=True, roles=["admin"])
    ctx.db.execute("UPDATE coupons SET active=0 WHERE code=?", (ctx.params["code"].upper(),))
    return 200, {"message": "Coupon deactivated"}

def settings_get(ctx):
    return 200, {"settings": get_settings(ctx.db)}

def settings_update(ctx):
    current_user(ctx, required=True, roles=["admin"])
    for key, value in ctx.body.items():
        ctx.db.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (key, str(value)))
    audit(ctx, "settings.update", "settings", "", ctx.body)
    hub.publish("settings.updated", ctx.body)
    return 200, {"settings": get_settings(ctx.db)}

def notifications(ctx):
    admin(ctx)
    return 200, {"items": rows(ctx.db.execute(
        "SELECT * FROM notifications ORDER BY id DESC LIMIT 50")),
        "unread": ctx.db.execute("SELECT COUNT(*) n FROM notifications WHERE is_read=0").fetchone()["n"]}

def notification_read(ctx):
    admin(ctx)
    ctx.db.execute("UPDATE notifications SET is_read=1 WHERE id=?", (ctx.params["id"],))
    return 200, {"message": "Marked read"}

def audit_log(ctx):
    current_user(ctx, required=True, roles=["admin"])
    return 200, {"items": rows(ctx.db.execute(
        "SELECT * FROM audit_log ORDER BY id DESC LIMIT 100"))}

def payments(ctx):
    current_user(ctx, required=True, roles=["admin"])
    return 200, {"items": rows(ctx.db.execute("SELECT * FROM payments ORDER BY id DESC LIMIT 100"))}

def register_routes(r):
    r.get("/api/admin/dashboard", dashboard, "KPIs, revenue chart data, top products, low stock")
    r.get("/api/admin/customers", customers, "Customers with orders/spend/loyalty")
    r.get("/api/admin/inventory", inventory, "Stock levels")
    r.patch("/api/admin/inventory/{id}", inventory_adjust, "Adjust stock by delta")
    r.post("/api/admin/coupons", coupon_create, "Create/update coupon")
    r.delete("/api/admin/coupons/{code}", coupon_delete, "Deactivate coupon")
    r.get("/api/settings", settings_get, "Public site settings")
    r.patch("/api/admin/settings", settings_update, "Admin: announcement/fees/GST")
    r.get("/api/admin/notifications", notifications, "Admin notification centre")
    r.patch("/api/admin/notifications/{id}/read", notification_read, "Mark notification read")
    r.get("/api/admin/audit-log", audit_log, "Who did what, when")
    r.get("/api/admin/payments", payments, "Payment transactions ledger")
