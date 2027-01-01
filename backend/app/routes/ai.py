"""AI Startup Lab APIs: 50 features plus live demo engines."""
from .. import ai_engine as ai
from ..router import ApiError
from ..utils import rows, one


def products(ctx):
    return rows(ctx.db.execute(
        "SELECT * FROM products WHERE available=1 ORDER BY bestseller DESC, rating DESC"))


def features(ctx):
    items = ai.list_features(ctx.query.get("category", ""), ctx.query.get("priority", ""),
                             ctx.query.get("search", ""))
    cats = {}
    for f in ai.FEATURES:
        cats[f["category"]] = cats.get(f["category"], 0) + 1
    return 200, {"total": len(items), "all_total": len(ai.FEATURES),
                 "categories": cats, "items": items}


def feature_detail(ctx):
    item = ai.get_feature(ctx.params["feature_id"])
    if not item:
        raise ApiError(404, "not_found", "AI feature not found")
    return 200, {"item": item}


def recommend(ctx):
    b = ctx.body
    return 200, ai.recommend(products(ctx), b.get("budget", 500), b.get("spice", 2),
                             bool(b.get("veg")), b.get("mood", "crispy"), int(b.get("limit", 6)))


def combo(ctx):
    b = ctx.body
    return 200, ai.combo(products(ctx), b.get("budget", 999), b.get("people", 4), bool(b.get("veg")))


def forecast(ctx):
    b = ctx.body
    return 200, ai.forecast(b.get("outlet", "Koramangala"), b.get("day_type", "weekday"),
                            b.get("weather", "clear"), b.get("base_orders", 120))


def pricing(ctx):
    b = ctx.body
    return 200, ai.dynamic_pricing(b.get("product", "Signature Crispy Fried Chicken"),
                                   b.get("price", 249), b.get("demand_score", 70),
                                   b.get("stock", 40), b.get("hour", 20))


def sentiment(ctx):
    return 200, ai.sentiment(ctx.body.get("text", ""))


def chat(ctx):
    return 200, ai.chat(ctx.body.get("message", ""), products(ctx))


def inventory(ctx):
    b = ctx.body
    return 200, ai.inventory(b.get("product", "Chicken"), b.get("stock", 40),
                             b.get("daily_sales", 18), b.get("lead_days", 2))


def churn(ctx):
    b = ctx.body
    return 200, ai.churn(b.get("days_since_order", 21), b.get("orders", 3),
                         b.get("avg_spend", 450), b.get("complaints", 0))


def ceo_brief(ctx):
    stats = one(ctx.db.execute(
        "SELECT COUNT(*) orders, COALESCE(SUM(total),0) revenue FROM orders "
        "WHERE status != 'cancelled'")) or {}
    pending = one(ctx.db.execute(
        "SELECT COUNT(*) n FROM orders WHERE status IN ('placed','preparing','ready')")) or {}
    low = rows(ctx.db.execute(
        "SELECT name, stock FROM products WHERE stock < 20 ORDER BY stock LIMIT 8"))
    return 200, ai.ceo_brief({**stats, "pending_orders": pending.get("n", 0), "low_stock": low})


def register_routes(r):
    r.get("/api/ai/features", features, "AI 50 startup features catalogue")
    r.get("/api/ai/features/{feature_id}", feature_detail, "One AI feature detail")
    r.post("/api/ai/recommend", recommend, "AI dish recommendation")
    r.post("/api/ai/combo", combo, "AI combo builder by budget and people")
    r.post("/api/ai/forecast", forecast, "AI demand, prep and staff forecast")
    r.post("/api/ai/pricing", pricing, "AI dynamic pricing guardrail")
    r.post("/api/ai/sentiment", sentiment, "AI review sentiment miner")
    r.post("/api/ai/chat", chat, "AI chat concierge")
    r.post("/api/ai/inventory", inventory, "AI stockout and reorder predictor")
    r.post("/api/ai/churn", churn, "AI churn, winback and LTV predictor")
    r.get("/api/ai/ceo-brief", ceo_brief, "AI CEO daily brief")
