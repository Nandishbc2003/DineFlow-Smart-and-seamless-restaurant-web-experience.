"""Business rules: pricing, coupons, GST, delivery, loyalty. Server is source of truth."""
import json
from .router import ApiError
from .utils import one, rows

ADDONS = {"cheese": ("Extra Cheese", 39), "dip": ("Garlic Mayo Dip", 29),
          "fries": ("Peri Peri Fries", 99), "drink": ("Iced Cola", 79),
          "sauce": ("Cheese Dip", 49)}
PORTIONS = {"regular": 0, "large": 80, "family": 160}

def get_settings(db):
    return {r["key"]: r["value"] for r in rows(db.execute("SELECT * FROM settings"))}

def quote(db, items, coupon_code="", points=0, fulfilment="delivery", user=None):
    if not items:
        raise ApiError(422, "empty_cart", "Cart is empty")
    lines, subtotal = [], 0.0
    for item in items:
        pid = item.get("product_id") or item.get("id")
        qty = max(1, min(20, int(item.get("qty", 1))))
        p = one(db.execute("SELECT * FROM products WHERE id=?", (pid,)))
        if not p:
            raise ApiError(404, "product_not_found", f"Product {pid} not found")
        if not p["available"]:
            raise ApiError(409, "unavailable", f"{p['name']} is unavailable")
        portion = item.get("portion", "regular")
        unit = p["price"] + PORTIONS.get(portion, 0)
        chosen = []
        for key in item.get("addons", []):
            if key in ADDONS:
                chosen.append({"key": key, "name": ADDONS[key][0], "price": ADDONS[key][1]})
                unit += ADDONS[key][1]
        line_total = unit * qty
        subtotal += line_total
        lines.append({"product_id": p["id"], "name": p["name"], "image": p["image"],
                      "category": p["category"], "qty": qty, "portion": portion,
                      "addons": chosen, "unit_price": unit, "line_total": line_total,
                      "note": item.get("note", "")})
    settings = get_settings(db)
    discount, coupon, free_ship = 0.0, None, False
    if coupon_code:
        coupon = one(db.execute("SELECT * FROM coupons WHERE code=? AND active=1",
                                (coupon_code.upper(),)))
        if not coupon:
            raise ApiError(422, "invalid_coupon", "Coupon not found or inactive")
        if subtotal < coupon["min_order"]:
            raise ApiError(422, "coupon_min_order",
                           f"{coupon['code']} needs Rs.{coupon['min_order']:.0f}+")
        if coupon["kind"] == "percent":
            discount = min(subtotal * coupon["value"] / 100, coupon["max_discount"])
        elif coupon["kind"] == "flat":
            discount = coupon["value"]
        elif coupon["kind"] == "freeship":
            free_ship = True
    max_points = int((user or {}).get("loyalty_points", 0))
    points = max(0, min(int(points or 0), max_points, int(subtotal - discount)))
    taxable = subtotal - discount - points
    gst = round(taxable * float(settings.get("gst_percent", 5)) / 100, 2)
    fee = float(settings.get("delivery_fee", 49))
    free_above = float(settings.get("free_delivery_above", 499))
    delivery = 0 if (fulfilment != "delivery" or free_ship or taxable >= free_above) else fee
    total = round(taxable + gst + delivery, 2)
    return {"items": lines, "subtotal": round(subtotal, 2), "discount": round(discount, 2),
            "coupon": coupon["code"] if coupon else "", "points_redeemed": points,
            "gst": gst, "delivery_fee": delivery, "total": total,
            "savings": round(discount + points + (fee - delivery if delivery == 0 else 0), 2),
            "points_to_earn": int(total // 10), "free_delivery_above": free_above}

def order_view(row):
    if not row: return None
    data = dict(row)
    data["items"] = json.loads(data.pop("items_json") or "[]")
    stages = ["confirmed", "preparing", "ready", "picked_up", "delivered"]
    data["stage_index"] = stages.index(data["status"]) if data["status"] in stages else -1
    data["stages"] = stages
    return data
