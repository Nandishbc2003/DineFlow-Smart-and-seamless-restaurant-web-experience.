"""End-to-end API tests. Run:  python -m pytest tests -q   OR   python tests/test_api.py"""
import json, os, sys, tempfile, threading, urllib.request, urllib.error

os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from app.main import make_server

server = make_server("127.0.0.1", 0)
PORT = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{PORT}"

def call(method, path, body=None, token=""):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json",
                 **({"Authorization": "Bearer " + token} if token else {})})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())

def test_full_flow():
    s, health = call("GET", "/api/health"); assert s == 200 and health["products"] == 48
    s, menu = call("GET", "/api/menu/products?search=peri"); assert s == 200 and menu["total"] >= 3
    s, reg = call("POST", "/api/auth/register",
                  {"name": "Test User", "email": "test@example.com", "password": "secret123"})
    assert s == 201; token = reg["token"]
    s, q = call("POST", "/api/cart/quote",
                {"items": [{"product_id": 1, "qty": 2}], "coupon": "CRISPY20"}, token)
    assert s == 200 and q["discount"] > 0 and q["total"] > 0
    s, placed = call("POST", "/api/orders",
        {"customer_name": "Test User", "phone": "9876543210",
         "address": "Koramangala, Bengaluru", "payment_method": "upi",
         "items": [{"product_id": 1, "qty": 2}], "coupon": "CRISPY20"}, token)
    assert s == 201; code = placed["order"]["code"]
    s, pay = call("POST", "/api/payments/create", {"order_code": code, "method": "upi"})
    assert s == 201
    s, ver = call("POST", "/api/payments/verify",
        {"order_code": code, "provider_order_id": pay["provider_order_id"],
         "provider_payment_id": "pay_test_1", "signature": "sandbox"})
    assert s == 200
    s, admin = call("POST", "/api/auth/login",
                    {"email": "admin@cluckandcrust.in", "password": "admin123"})
    assert s == 200; atoken = admin["token"]
    for stage in ["preparing", "ready", "picked_up", "delivered"]:
        s, upd = call("PATCH", f"/api/orders/{code}/status", {"status": stage}, atoken)
        assert s == 200 and upd["order"]["status"] == stage
    s, tracked = call("GET", f"/api/orders/track/{code}")
    assert tracked["order"]["payment_status"] == "paid"
    s, dash = call("GET", "/api/admin/dashboard", token=atoken)
    assert s == 200 and dash["orders"] >= 1 and dash["revenue"] > 0
    s, res = call("POST", "/api/reservations",
        {"name": "Test", "phone": "9876543210", "outlet": "Koramangala",
         "date": "2027-01-10", "time": "19:00", "guests": 4}, token)
    assert s == 201
    s, denied = call("GET", "/api/admin/dashboard", token=token)
    assert s == 403
    print("ALL TESTS PASSED")

if __name__ == "__main__":
    test_full_flow()

    s, ai_features = call("GET", "/api/ai/features")
    assert s == 200 and ai_features["all_total"] == 50 and len(ai_features["items"]) == 50
    s, ai_rec = call("POST", "/api/ai/recommend", {"budget": 500, "spice": 3, "mood": "spicy"})
    assert s == 200 and ai_rec["items"] and ai_rec["items"][0]["ai_score"] > 0
    s, ai_combo = call("POST", "/api/ai/combo", {"budget": 999, "people": 4})
    assert s == 200 and ai_combo["items"] and ai_combo["total"] > 0
    s, ai_fc = call("POST", "/api/ai/forecast", {"day_type": "weekend", "weather": "rain"})
    assert s == 200 and ai_fc["predicted_orders"] > 120 and ai_fc["prep_plan"]["chicken_pieces"] > 0
    s, ai_chat = call("POST", "/api/ai/chat", {"message": "spicy family offer"})
    assert s == 200 and ai_chat["reply"]
    s, ai_ceo = call("GET", "/api/ai/ceo-brief")
    assert s == 200 and ai_ceo["actions"]
