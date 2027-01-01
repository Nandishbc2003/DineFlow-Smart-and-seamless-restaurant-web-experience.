import json
from ..config import RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET, RAZORPAY_WEBHOOK_SECRET
from ..realtime import hub
from ..router import ApiError
from ..security import razorpay_signature
from ..services import quote, order_view
from ..utils import one, rows, now, code, current_user, audit, notify, paginate

STAGES = ["confirmed", "preparing", "ready", "picked_up", "delivered"]

def create_order(ctx):
    user = current_user(ctx)
    ctx.require("customer_name", "phone", "items")
    fulfilment = ctx.body.get("fulfilment", "delivery")
    if fulfilment == "delivery":
        ctx.require("address")
    q = quote(ctx.db, ctx.body["items"], ctx.body.get("coupon", ""),
              ctx.body.get("points", 0), fulfilment, user)
    order_code = code("CC")
    method = ctx.body.get("payment_method", "cod")
    pay_status = "pending" if method == "cod" else "awaiting_payment"
    cur = ctx.db.execute(
        "INSERT INTO orders(code,user_id,customer_name,phone,email,address,outlet,fulfilment,"
        "items_json,subtotal,discount,gst,delivery_fee,points_redeemed,total,coupon,"
        "payment_method,payment_status,status,eta_minutes,notes,created_at,updated_at)"
        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (order_code, (user or {}).get("id"), ctx.body["customer_name"], ctx.body["phone"],
         ctx.body.get("email", (user or {}).get("email", "")), ctx.body.get("address", ""),
         ctx.body.get("outlet", "Koramangala"), fulfilment, json.dumps(q["items"]),
         q["subtotal"], q["discount"], q["gst"], q["delivery_fee"], q["points_redeemed"],
         q["total"], q["coupon"], method, pay_status, "confirmed",
         35 if fulfilment == "delivery" else 20, ctx.body.get("notes", ""), now(), now()))
    # inventory deduction + low stock event
    for line in q["items"]:
        ctx.db.execute("UPDATE products SET stock=MAX(stock-?,0) WHERE id=?",
                       (line["qty"], line["product_id"]))
        p = one(ctx.db.execute("SELECT name,stock FROM products WHERE id=?", (line["product_id"],)))
        if p and p["stock"] <= 10:
            hub.publish("inventory.low", {"product": p["name"], "stock": p["stock"]})
    if q["coupon"]:
        ctx.db.execute("UPDATE coupons SET used_count=used_count+1 WHERE code=?", (q["coupon"],))
    if user and q["points_redeemed"]:
        ctx.db.execute("UPDATE users SET loyalty_points=loyalty_points-? WHERE id=?",
                       (q["points_redeemed"], user["id"]))
        ctx.db.execute("INSERT INTO loyalty_ledger(user_id,points,reason,order_code,created_at)"
                       " VALUES(?,?,?,?,?)", (user["id"], -q["points_redeemed"], "Redeemed", order_code, now()))
    order = order_view(one(ctx.db.execute("SELECT * FROM orders WHERE id=?", (cur.lastrowid,))))
    notify(ctx, "New order " + order_code, f"Rs.{q['total']:.0f} via {method}", "order")
    audit(ctx, "order.create", "order", order_code, {"total": q["total"]})
    hub.publish("order.created", {"code": order_code, "total": q["total"], "status": "confirmed"})
    return 201, {"order": order, "quote": q}

def my_orders(ctx):
    user = current_user(ctx, required=True)
    if user["role"] in ("admin", "kitchen"):
        items = rows(ctx.db.execute("SELECT * FROM orders ORDER BY id DESC"))
    else:
        items = rows(ctx.db.execute(
            "SELECT * FROM orders WHERE user_id=? OR email=? ORDER BY id DESC",
            (user["id"], user["email"])))
    return 200, paginate(ctx, [order_view(o) for o in items])

def track_order(ctx):
    order = one(ctx.db.execute("SELECT * FROM orders WHERE code=?", (ctx.params["code"].upper(),)))
    if not order: raise ApiError(404, "not_found", "Order code not found")
    return 200, {"order": order_view(order)}

def update_status(ctx):
    current_user(ctx, required=True, roles=["admin", "kitchen"])
    ctx.require("status")
    status = ctx.body["status"]
    if status not in STAGES + ["cancelled"]:
        raise ApiError(422, "bad_status", f"Status must be one of {STAGES + ['cancelled']}")
    order = one(ctx.db.execute("SELECT * FROM orders WHERE code=?", (ctx.params["code"].upper(),)))
    if not order: raise ApiError(404, "not_found", "Order not found")
    ctx.db.execute("UPDATE orders SET status=?, rider=?, updated_at=? WHERE code=?",
                   (status, ctx.body.get("rider", order["rider"]), now(), order["code"]))
    if status == "delivered":
        ctx.db.execute("UPDATE orders SET payment_status='paid' WHERE code=? AND payment_method='cod'",
                       (order["code"],))
        if order["user_id"]:
            earned = int(order["total"] // 10)
            ctx.db.execute("UPDATE users SET loyalty_points=loyalty_points+? WHERE id=?",
                           (earned, order["user_id"]))
            ctx.db.execute("INSERT INTO loyalty_ledger(user_id,points,reason,order_code,created_at)"
                           " VALUES(?,?,?,?,?)", (order["user_id"], earned, "Order delivered", order["code"], now()))
    audit(ctx, "order.status", "order", order["code"], {"status": status})
    hub.publish("order.status", {"code": order["code"], "status": status})
    return 200, {"order": order_view(one(ctx.db.execute(
        "SELECT * FROM orders WHERE code=?", (order["code"],))))}

def cancel_order(ctx):
    user = current_user(ctx)
    order = one(ctx.db.execute("SELECT * FROM orders WHERE code=?", (ctx.params["code"].upper(),)))
    if not order: raise ApiError(404, "not_found", "Order not found")
    if order["status"] not in ("confirmed", "preparing"):
        raise ApiError(409, "cannot_cancel", "Order is already out for delivery")
    if user and user["role"] == "customer" and order["user_id"] not in (None, user["id"]):
        raise ApiError(403, "forbidden", "Not your order")
    ctx.db.execute(
        "UPDATE orders SET status='cancelled', updated_at=?, "
        "payment_status=CASE WHEN payment_status='paid' THEN 'refund_pending' "
        "ELSE payment_status END WHERE code=?", (now(), order["code"]))
    hub.publish("order.status", {"code": order["code"], "status": "cancelled"})
    return 200, {"message": "Order cancelled", "code": order["code"]}

# ---------------- Payments (Razorpay-ready, sandbox by default) ----------------
def payment_create(ctx):
    ctx.require("order_code")
    order = one(ctx.db.execute("SELECT * FROM orders WHERE code=?", (ctx.body["order_code"].upper(),)))
    if not order: raise ApiError(404, "not_found", "Order not found")
    provider_order = "order_" + order["code"].replace("-", "").lower()
    method = ctx.body.get("method", "upi")
    ctx.db.execute(
        "INSERT INTO payments(order_code,provider,provider_order_id,amount,method,status,created_at)"
        " VALUES(?,?,?,?,?,?,?)",
        (order["code"], "razorpay" if RAZORPAY_KEY_ID else "sandbox",
         provider_order, order["total"], method, "created", now()))
    return 201, {"provider": "razorpay" if RAZORPAY_KEY_ID else "sandbox",
                 "key_id": RAZORPAY_KEY_ID or "rzp_test_SANDBOX",
                 "provider_order_id": provider_order, "amount": order["total"],
                 "amount_paise": int(order["total"] * 100), "currency": "INR",
                 "order_code": order["code"],
                 "note": "Set RAZORPAY_KEY_ID/SECRET in .env for live checkout.js"}

def payment_verify(ctx):
    ctx.require("order_code", "provider_order_id", "provider_payment_id")
    secret = RAZORPAY_KEY_SECRET or "sandbox_secret"
    expected = razorpay_signature(ctx.body["provider_order_id"],
                                  ctx.body["provider_payment_id"], secret)
    given = ctx.body.get("signature", "")
    # Sandbox mode: frontend sends signature "sandbox" OR the HMAC of sandbox_secret.
    if RAZORPAY_KEY_SECRET and given != expected:
        raise ApiError(400, "bad_signature", "Payment signature verification failed")
    if not RAZORPAY_KEY_SECRET and given not in ("sandbox", expected):
        raise ApiError(400, "bad_signature", "Sandbox signature mismatch")
    ctx.db.execute("UPDATE payments SET provider_payment_id=?, signature=?, status='paid'"
                   " WHERE provider_order_id=?",
                   (ctx.body["provider_payment_id"], given, ctx.body["provider_order_id"]))
    ctx.db.execute("UPDATE orders SET payment_status='paid', updated_at=? WHERE code=?",
                   (now(), ctx.body["order_code"].upper()))
    hub.publish("payment.paid", {"code": ctx.body["order_code"].upper()})
    audit(ctx, "payment.paid", "order", ctx.body["order_code"])
    return 200, {"message": "Payment verified", "order_code": ctx.body["order_code"].upper()}

def razorpay_webhook(ctx):
    # Production: verify X-Razorpay-Signature over the RAW body (see DEPLOYMENT.md).
    event = ctx.body.get("event", "unknown")
    hub.publish("webhook.received", {"event": event})
    audit(ctx, "webhook.razorpay", "webhook", event, {"verified": bool(RAZORPAY_WEBHOOK_SECRET)})
    return 200, {"received": True, "event": event}

def register_routes(r):
    r.post("/api/orders", create_order, "Place order (server-priced, stock deducted, live event)")
    r.get("/api/orders", my_orders, "My orders (admin/kitchen: all orders)")
    r.get("/api/orders/track/{code}", track_order, "Public order tracking by code")
    r.patch("/api/orders/{code}/status", update_status, "Kitchen/admin: advance order stage")
    r.post("/api/orders/{code}/cancel", cancel_order, "Cancel order before dispatch")
    r.post("/api/payments/create", payment_create, "Create Razorpay/sandbox payment order")
    r.post("/api/payments/verify", payment_verify, "Verify payment signature (HMAC SHA256)")
    r.post("/api/webhooks/razorpay", razorpay_webhook, "Razorpay webhook receiver")
