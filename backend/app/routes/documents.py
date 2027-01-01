"""Invoice, credit memo, menu, locations and admin report PDF downloads."""
import json
from ..pdf import make_pdf
from ..router import ApiError
from ..services import get_settings, order_view
from ..utils import one, rows, now, code, current_user, audit, notify
from ..realtime import hub

def money(n):
    return f"Rs.{float(n or 0):,.2f}"

def pdf_response(filename, title, lines, subtitle="Cluck & Crust, Bengaluru"):
    return 200, {"_binary": make_pdf(title, lines, subtitle),
                 "_filename": filename, "_content_type": "application/pdf"}

def get_order(ctx, order_code):
    order = one(ctx.db.execute("SELECT * FROM orders WHERE code=?",
                               (str(order_code).upper(),)))
    if not order:
        raise ApiError(404, "not_found", "Order not found")
    return order_view(order)

def invoice_data(ctx, order):
    settings = get_settings(ctx.db)
    gst = float(order.get("gst") or 0)
    return {
        "invoice_no": "INV-" + order["code"],
        "order_code": order["code"],
        "date": order.get("created_at", ""),
        "customer_name": order.get("customer_name", ""),
        "phone": order.get("phone", ""), "email": order.get("email", ""),
        "address": order.get("address", ""), "outlet": order.get("outlet", ""),
        "fulfilment": order.get("fulfilment", ""),
        "items": order.get("items", []),
        "subtotal": order.get("subtotal", 0), "discount": order.get("discount", 0),
        "points_redeemed": order.get("points_redeemed", 0),
        "taxable": round(float(order.get("subtotal") or 0)
                         - float(order.get("discount") or 0)
                         - float(order.get("points_redeemed") or 0), 2),
        "cgst": round(gst / 2, 2), "sgst": round(gst - gst / 2, 2), "gst": gst,
        "delivery_fee": order.get("delivery_fee", 0), "total": order.get("total", 0),
        "coupon": order.get("coupon", ""),
        "payment_method": order.get("payment_method", ""),
        "payment_status": order.get("payment_status", ""),
        "status": order.get("status", ""),
        "gstin": settings.get("gstin", ""), "fssai": settings.get("fssai", ""),
    }

def invoice_lines(inv):
    lines = ["## TAX INVOICE", f"Invoice No: {inv['invoice_no']}",
             f"Order Code: {inv['order_code']}", f"Date: {inv['date']}",
             f"Outlet: {inv['outlet']}  |  Fulfilment: {inv['fulfilment']}",
             f"GSTIN: {inv['gstin']}", f"FSSAI: {inv['fssai']}", "--",
             "## Billed To", inv["customer_name"],
             f"Phone: {inv['phone']}  Email: {inv['email']}",
             f"Address: {inv['address'] or '-'}", "--", "## Items"]
    for i in inv["items"]:
        addons = ", ".join(a.get("name", "") for a in i.get("addons", []))
        lines.append(f"{i.get('qty', 1)} x {i.get('name', '')} "
                     f"({i.get('portion', 'regular')})"
                     + (f" + {addons}" if addons else "")
                     + f"  @ {money(i.get('unit_price'))}  =  {money(i.get('line_total'))}")
    lines += ["--", f"Subtotal: {money(inv['subtotal'])}",
              f"Discount: -{money(inv['discount'])}"
              + (f"  (Coupon {inv['coupon']})" if inv["coupon"] else ""),
              f"Loyalty points redeemed: -{money(inv['points_redeemed'])}",
              f"Taxable value: {money(inv['taxable'])}",
              f"CGST (2.5%): {money(inv['cgst'])}",
              f"SGST (2.5%): {money(inv['sgst'])}",
              f"Delivery fee: {money(inv['delivery_fee'])}", "--",
              f"## Grand Total: {money(inv['total'])}",
              f"Payment: {inv['payment_method']} / {inv['payment_status']}",
              f"Order status: {inv['status']}", "",
              "Thank you for ordering from Cluck & Crust.",
              "This is a computer-generated invoice."]
    return lines

def invoice_json(ctx):
    return 200, {"invoice": invoice_data(ctx, get_order(ctx, ctx.params["code"]))}

def invoice_pdf(ctx):
    inv = invoice_data(ctx, get_order(ctx, ctx.params["code"]))
    return pdf_response(f"invoice-{inv['order_code']}.pdf",
                        "CLUCK & CRUST", invoice_lines(inv))

def credit_memo_view(row):
    return dict(row) if row else None

def can_access_memo(user, memo):
    if not user:
        return False
    if user["role"] in ("admin", "kitchen"):
        return True
    return (memo.get("user_id") == user["id"]
            or (memo.get("email") and memo["email"] == user["email"]))

def create_credit_memo(ctx):
    user = current_user(ctx, required=True, roles=["admin"])
    ctx.require("order_code", "amount")
    order = get_order(ctx, ctx.body["order_code"])
    amount = round(float(ctx.body["amount"]), 2)
    if amount <= 0:
        raise ApiError(422, "bad_amount", "Credit memo amount must be above zero")
    issued = ctx.db.execute(
        "SELECT COALESCE(SUM(amount),0) s FROM credit_memos "
        "WHERE order_code=? AND status='issued'", (order["code"],)).fetchone()["s"]
    if amount > float(order["total"]) - float(issued) + 0.001:
        raise ApiError(422, "amount_too_high",
                       f"Only {money(float(order['total']) - float(issued))} "
                       "remains creditable on this order")
    memo_code = code("CM")
    ctx.db.execute(
        "INSERT INTO credit_memos(code,order_code,user_id,customer_name,email,phone,"
        "amount,reason,status,issued_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        (memo_code, order["code"], order.get("user_id"), order.get("customer_name", ""),
         order.get("email", ""), order.get("phone", ""), amount,
         ctx.body.get("reason") or "Goodwill / refund adjustment", "issued",
         user["email"], now()))
    audit(ctx, "credit_memo.create", "credit_memo", memo_code,
          {"order_code": order["code"], "amount": amount})
    notify(ctx, "Credit memo " + memo_code,
           f"{money(amount)} against {order['code']}", "credit_memo",
           order.get("user_id"))
    hub.publish("credit_memo.created", {"code": memo_code, "order_code": order["code"]})
    memo = one(ctx.db.execute("SELECT * FROM credit_memos WHERE code=?", (memo_code,)))
    return 201, {"credit_memo": credit_memo_view(memo)}

def list_credit_memos(ctx):
    user = current_user(ctx, required=True)
    if user["role"] in ("admin", "kitchen"):
        items = rows(ctx.db.execute("SELECT * FROM credit_memos ORDER BY id DESC"))
    else:
        items = rows(ctx.db.execute(
            "SELECT * FROM credit_memos WHERE user_id=? OR email=? ORDER BY id DESC",
            (user["id"], user["email"])))
    return 200, {"items": items, "total": len(items)}

def get_credit_memo(ctx):
    user = current_user(ctx, required=True)
    memo = one(ctx.db.execute("SELECT * FROM credit_memos WHERE code=?",
                              (ctx.params["code"].upper(),)))
    if not memo:
        raise ApiError(404, "not_found", "Credit memo not found")
    if not can_access_memo(user, memo):
        raise ApiError(403, "forbidden", "Not your credit memo")
    return 200, {"credit_memo": memo}

def credit_memo_pdf(ctx):
    user = current_user(ctx, required=True)
    memo = one(ctx.db.execute("SELECT * FROM credit_memos WHERE code=?",
                              (ctx.params["code"].upper(),)))
    if not memo:
        raise ApiError(404, "not_found", "Credit memo not found")
    if not can_access_memo(user, memo):
        raise ApiError(403, "forbidden", "Not your credit memo")
    settings = get_settings(ctx.db)
    lines = ["## CREDIT MEMO", f"Credit Memo No: {memo['code']}",
             f"Against Invoice: INV-{memo['order_code']}",
             f"Order Code: {memo['order_code']}", f"Date: {memo['created_at']}",
             f"GSTIN: {settings.get('gstin', '')}", "--", "## Issued To",
             memo["customer_name"],
             f"Phone: {memo['phone']}  Email: {memo['email']}", "--",
             f"Reason: {memo['reason']}", f"Status: {memo['status']}",
             f"Issued by: {memo['issued_by']}", "--",
             f"## Credit Amount: {money(memo['amount'])}", "",
             "This amount will be refunded to the original payment method "
             "or adjusted against a future order, as applicable.",
             "This is a computer-generated credit memo."]
    return pdf_response(f"credit-memo-{memo['code']}.pdf", "CLUCK & CRUST", lines)

def menu_pdf(ctx):
    cats = rows(ctx.db.execute("SELECT * FROM categories ORDER BY sort"))
    lines = ["## Full Menu (448 dishes)"]
    total = 0
    for cat in cats:
        items = rows(ctx.db.execute(
            "SELECT * FROM products WHERE category=? ORDER BY name", (cat["slug"],)))
        if not items:
            continue
        lines += ["", f"## {cat['name']} ({len(items)})"]
        for p in items:
            total += 1
            lines.append(f"{p['name']} - {money(p['price'])}"
                         + (" [VEG]" if p["veg"] else "")
                         + (" [BESTSELLER]" if p["bestseller"] else ""))
    lines.insert(1, f"Total dishes: {total}. Prices in INR, GST extra as applicable.")
    return pdf_response("cluck-and-crust-menu.pdf", "CLUCK & CRUST MENU", lines)

def locations_pdf(ctx):
    outlets = rows(ctx.db.execute("SELECT * FROM outlets ORDER BY id"))
    lines = [f"## {len(outlets)} Bengaluru Locations", ""]
    for o in outlets:
        lines += [f"## {o['name']} ({o.get('zone', '')})", o["address"],
                  f"Landmark: {o.get('landmark', '')}  Pincode: {o.get('pincode', '')}",
                  f"Phone: {o['phone']}  Hours: {o['hours']}  Status: {o.get('status', 'Open')}",
                  f"Website: {o.get('website_url', '')}",
                  f"Directions: {o.get('maps_url', '')}", ""]
    return pdf_response("cluck-and-crust-locations.pdf",
                        "CLUCK & CRUST LOCATIONS", lines)

def admin_report_pdf(ctx):
    current_user(ctx, required=True, roles=["admin", "kitchen"])
    def scalar(sql):
        return ctx.db.execute(sql).fetchone()[0] or 0
    revenue = scalar("SELECT COALESCE(SUM(total),0) FROM orders WHERE status != 'cancelled'")
    lines = ["## Admin Report", f"Generated: {now()}",
             f"Products: {scalar('SELECT COUNT(*) FROM products')}",
             f"Outlets: {scalar('SELECT COUNT(*) FROM outlets')}",
             f"Orders: {scalar('SELECT COUNT(*) FROM orders')}",
             f"Revenue: {money(revenue)}",
             f"Credit memos: {scalar('SELECT COUNT(*) FROM credit_memos')} "
             f"({money(scalar('SELECT COALESCE(SUM(amount),0) FROM credit_memos'))})",
             "", "## Recent Orders"]
    for o in rows(ctx.db.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 30")):
        lines.append(f"{o['code']} | {o['customer_name']} | {o['outlet']} | "
                     f"{money(o['total'])} | {o['status']} | {o['payment_status']}")
    lines += ["", "## Credit Memos"]
    for m in rows(ctx.db.execute("SELECT * FROM credit_memos ORDER BY id DESC LIMIT 30")):
        lines.append(f"{m['code']} | Order {m['order_code']} | {money(m['amount'])} | {m['reason']}")
    return pdf_response("cluck-and-crust-admin-report.pdf",
                        "CLUCK & CRUST REPORT", lines)

def register_routes(r):
    r.get("/api/orders/{code}/invoice", invoice_json, "Invoice data for an order")
    r.get("/api/orders/{code}/invoice.pdf", invoice_pdf, "Download invoice PDF")
    r.post("/api/admin/credit-memos", create_credit_memo, "Admin: issue credit memo")
    r.get("/api/credit-memos", list_credit_memos, "My credit memos (admin: all)")
    r.get("/api/admin/credit-memos", list_credit_memos, "Admin: all credit memos")
    r.get("/api/credit-memos/{code}.pdf", credit_memo_pdf, "Download credit memo PDF")
    r.get("/api/credit-memos/{code}", get_credit_memo, "Credit memo detail")
    r.get("/api/menu.pdf", menu_pdf, "Download full menu PDF (448 dishes)")
    r.get("/api/locations.pdf", locations_pdf, "Download 40 locations PDF")
    r.get("/api/admin/report.pdf", admin_report_pdf, "Admin: download report PDF")
