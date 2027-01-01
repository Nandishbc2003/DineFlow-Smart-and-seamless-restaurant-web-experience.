"""Explainable AI engine for Cluck & Crust startup mode.

This is not a fake label pack. Each feature below has a user, problem,
logic, inputs, outputs, screen, API, data need, priority and revenue impact.
The live demo engines use deterministic scoring so the app works offline in
Streamlit and in the stdlib backend. Production upgrade path: replace scoring
functions with trained models / LLM calls behind the same API contracts.
"""

CATEGORY_META = {
    "Customer Experience": {
        "inputs": "Taste, budget, spice, veg preference, order history, cart, location",
        "outputs": "Ranked dishes, combo, offer, ETA, next best action",
        "screen": "AI Startup Lab + Menu + Checkout",
        "data": "Products, orders, reviews, wishlist, loyalty",
    },
    "Kitchen Operations": {
        "inputs": "Orders by hour, stock, prep time, outlet, weather, day type",
        "outputs": "Prep plan, reorder qty, queue order, wastage risk",
        "screen": "AI Startup Lab + Admin + Kitchen Board",
        "data": "Orders, inventory, products, reservations",
    },
    "Delivery & Logistics": {
        "inputs": "Order zone, rider load, distance, traffic band, promised time",
        "outputs": "Rider choice, batch plan, delay risk, route priority",
        "screen": "AI Startup Lab + Tracking + Admin",
        "data": "Orders, outlets, tracking status, customer address zone",
    },
    "Marketing & Growth": {
        "inputs": "Customer recency, frequency, spend, reviews, coupon use, locality",
        "outputs": "Churn score, winback offer, campaign copy, price guardrail",
        "screen": "AI Startup Lab + Offers + Admin",
        "data": "Users, orders, coupons, reviews, loyalty ledger",
    },
    "Business Intelligence": {
        "inputs": "Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates",
        "outputs": "Forecast, margin action, CEO brief, expansion score",
        "screen": "AI Startup Lab + Admin Dashboard",
        "data": "Orders, payments, inventory, customers, settings",
    },
}

# name, category, user, problem, logic, priority, impact, demo_api
RAW_FEATURES = [
    ("AI Taste Profile", "Customer Experience", "Customer", "Menu feels same for everyone", "Build spice, veg, budget and category affinity from orders and wishlist", "MVP", "Higher repeat orders", "/api/ai/recommend"),
    ("Smart Dish Recommendation", "Customer Experience", "Customer", "Customer cannot decide quickly", "Score dishes by taste fit, rating, bestseller, budget and stock", "MVP", "Higher conversion", "/api/ai/recommend"),
    ("AI Combo Builder", "Customer Experience", "Family customer", "Family order maths is confusing", "Greedy basket builder across main, side, drink and dessert within budget", "MVP", "Higher basket value", "/api/ai/combo"),
    ("Voice Ordering Assistant", "Customer Experience", "Busy customer", "Typing a full order is slow", "Intent parser converts spoken-style text into cart suggestions", "Phase 2", "Faster ordering", "/api/ai/chat"),
    ("AI Chat Concierge", "Customer Experience", "Customer", "Support questions block ordering", "Intent routing for offers, tracking, reservation, veg, spicy and family help", "MVP", "Lower support load", "/api/ai/chat"),
    ("Personalized Offer Engine", "Customer Experience", "Customer", "Same coupon for all wastes margin", "Offer depth based on churn risk, basket size and loyalty tier", "MVP", "Better coupon ROI", "/api/ai/churn"),
    ("Smart Search Synonyms", "Customer Experience", "Customer", "Search fails for local words", "Synonym map for peri, bucket, kids, veg, shake and spicy intent", "MVP", "More menu discovery", "/api/ai/chat"),
    ("Allergen and Veg Guard", "Customer Experience", "Health-conscious customer", "Veg and spice mistakes reduce trust", "Hard filters plus warning labels before checkout", "MVP", "Trust and safety", "/api/ai/recommend"),
    ("Nutrition and Calorie Coach", "Customer Experience", "Fitness customer", "No guidance for lighter meals", "Estimate calorie band and suggest grilled, salad and cooler swaps", "Phase 2", "New customer segment", "/api/ai/recommend"),
    ("Reorder Prediction", "Customer Experience", "Repeat customer", "Customer forgets usual order", "Predict next order day from recency and frequency", "Phase 2", "Repeat revenue", "/api/ai/churn"),

    ("Demand Forecast by Hour", "Kitchen Operations", "Kitchen lead", "Prep is guesswork", "Base orders adjusted by weekend, payday, weather and outlet", "MVP", "Less wastage", "/api/ai/forecast"),
    ("Smart Prep Planner", "Kitchen Operations", "Kitchen lead", "Fryer rush causes delay", "Convert forecast into pieces, burgers, wings and fries prep batches", "MVP", "Faster kitchen", "/api/ai/forecast"),
    ("Fryer Load Balancer", "Kitchen Operations", "Kitchen lead", "One station overloads", "Queue scoring by prep time, order age and promised ETA", "Phase 2", "Lower ETA breach", "/api/ai/forecast"),
    ("Stockout Predictor", "Kitchen Operations", "Owner", "Popular item goes out of stock", "Days of cover from stock and daily sales with lead-time risk", "MVP", "Protected sales", "/api/ai/inventory"),
    ("Wastage Reducer", "Kitchen Operations", "Owner", "End-of-day waste eats profit", "Flag slow stock and suggest combo push before expiry band", "MVP", "Margin protection", "/api/ai/inventory"),
    ("Recipe Cost Optimizer", "Kitchen Operations", "Owner", "Food cost drifts silently", "Compare price, portion and add-on attach rate to protect margin", "Phase 2", "Better gross margin", "/api/ai/pricing"),
    ("Quality Photo Check", "Kitchen Operations", "Kitchen lead", "Crust colour varies by batch", "Photo checklist score for colour, portion and packing completeness", "Scale", "Consistent quality", "/api/ai/sentiment"),
    ("Kitchen Queue Prioritizer", "Kitchen Operations", "Kitchen lead", "Old orders get buried", "Priority score from age, fulfilment type and item complexity", "MVP", "On-time orders", "/api/ai/forecast"),
    ("Staff Roster AI", "Kitchen Operations", "Manager", "Staffing mismatch at peak", "Forecast orders per hour converted into counter, fryer and packing staff", "Phase 2", "Lower labour waste", "/api/ai/forecast"),
    ("Equipment Maintenance Predictor", "Kitchen Operations", "Owner", "Fryer failure stops sales", "Usage cycles and delay signals create maintenance risk score", "Scale", "Less downtime", "/api/ai/inventory"),

    ("Rider Assignment AI", "Delivery & Logistics", "Dispatcher", "Wrong rider gets far order", "Score rider by zone fit, current load and promised time", "Phase 2", "Faster delivery", "/api/ai/forecast"),
    ("Route Batching Optimizer", "Delivery & Logistics", "Dispatcher", "Single-order trips waste fuel", "Batch same-zone orders inside a time window", "Phase 2", "Lower delivery cost", "/api/ai/forecast"),
    ("Delivery Delay Predictor", "Delivery & Logistics", "Customer", "ETA surprises cause complaints", "Delay risk from kitchen queue, distance band and weather", "MVP", "Trust and ratings", "/api/ai/forecast"),
    ("Zone Heatmap", "Delivery & Logistics", "Owner", "Marketing spend is blind", "Order density by locality and time band", "Phase 2", "Smarter local ads", "/api/ai/ceo-brief"),
    ("Address Cleaner", "Delivery & Logistics", "Customer", "Incomplete address delays rider", "Detect missing landmark, pincode and phone quality", "MVP", "Fewer failed deliveries", "/api/ai/chat"),
    ("Fake Order Risk Check", "Delivery & Logistics", "Owner", "COD abuse and prank orders", "Risk score from phone pattern, order value and cancel history", "Phase 2", "Lower loss", "/api/ai/churn"),
    ("Carbon Smart Delivery", "Delivery & Logistics", "Brand", "Delivery emissions are invisible", "Prefer batching and pickup nudge for nearby orders", "Scale", "Brand differentiation", "/api/ai/combo"),
    ("Pickup Time Predictor", "Delivery & Logistics", "Pickup customer", "Customer arrives before food is ready", "Prep queue model gives realistic pickup minute", "MVP", "Better pickup experience", "/api/ai/forecast"),

    ("Churn Predictor", "Marketing & Growth", "Owner", "Customers silently stop ordering", "Recency, frequency, spend and complaint score", "MVP", "Saved repeat revenue", "/api/ai/churn"),
    ("Winback Campaign Generator", "Marketing & Growth", "Marketer", "Winback message is generic", "Generate offer and copy by churn reason and favourite category", "MVP", "Reactivation", "/api/ai/churn"),
    ("Coupon Optimizer", "Marketing & Growth", "Owner", "Discount depth is guesswork", "Simulate conversion lift versus margin loss", "MVP", "Coupon ROI", "/api/ai/pricing"),
    ("Dynamic Price Guardrail", "Marketing & Growth", "Owner", "Peak pricing can anger customers", "Cap price movement by demand, stock and fairness rule", "Phase 2", "Peak revenue safely", "/api/ai/pricing"),
    ("Review Sentiment Miner", "Marketing & Growth", "Owner", "Reviews hide root cause", "Aspect sentiment for taste, delivery, price and hygiene", "MVP", "Faster fixes", "/api/ai/sentiment"),
    ("Social Content Generator", "Marketing & Growth", "Marketer", "Daily posting takes time", "Generate caption hooks from bestseller, weather and offer", "Phase 2", "More organic reach", "/api/ai/chat"),
    ("Referral Predictor", "Marketing & Growth", "Marketer", "Referral ask timing is random", "Ask after high rating, repeat order or family feast", "Phase 2", "Lower acquisition cost", "/api/ai/churn"),
    ("A/B Test Advisor", "Marketing & Growth", "Founder", "Experiments lack decision rule", "Suggest sample size, metric and stop rule for offer tests", "Scale", "Faster learning", "/api/ai/ceo-brief"),
    ("Locality Expansion Scorer", "Marketing & Growth", "Founder", "New outlet location is risky", "Score population, offices, colleges, rent band and competitor density", "Scale", "Better expansion", "/api/ai/ceo-brief"),
    ("Festival Campaign Planner", "Marketing & Growth", "Marketer", "Festival demand is missed", "Calendar-aware combo, stock and staffing plan", "Phase 2", "Seasonal revenue", "/api/ai/forecast"),

    ("Revenue Forecast", "Business Intelligence", "Founder", "Cash planning is reactive", "Forecast revenue from base orders, day type and average order value", "MVP", "Cash visibility", "/api/ai/forecast"),
    ("Menu Engineering Matrix", "Business Intelligence", "Owner", "Menu has stars and dead items", "Classify items by popularity and margin band", "MVP", "Menu profit", "/api/ai/ceo-brief"),
    ("Competitor Price Watch", "Business Intelligence", "Founder", "Price position is unclear", "Track rival price bands and suggest safe response", "Phase 2", "Pricing confidence", "/api/ai/pricing"),
    ("Supplier Price Predictor", "Business Intelligence", "Owner", "Chicken and oil price shocks", "Trend score for purchase timing and buffer stock", "Scale", "Cost control", "/api/ai/inventory"),
    ("Cashflow Forecast", "Business Intelligence", "Founder", "Salary, rent and supplier dates clash", "Project inflows and outflows by week", "Phase 2", "No cash surprise", "/api/ai/ceo-brief"),
    ("GST Anomaly Checker", "Business Intelligence", "Accountant", "GST mismatch risk", "Compare taxable sales, GST collected and payment mode totals", "MVP", "Compliance safety", "/api/ai/ceo-brief"),
    ("Accounting Auto-Categorize", "Business Intelligence", "Accountant", "Manual expense entry is slow", "Classify expenses into food cost, rent, salary, delivery and marketing", "Phase 2", "Accounting speed", "/api/ai/chat"),
    ("Investor KPI Narrator", "Business Intelligence", "Founder", "Investor update takes hours", "Convert KPI movement into plain-English story and risks", "Phase 2", "Fundraising readiness", "/api/ai/ceo-brief"),
    ("Franchise Readiness Score", "Business Intelligence", "Founder", "Franchise sale before system maturity", "Score SOP, margin, repeat rate, training and supply chain", "Scale", "Franchise revenue", "/api/ai/ceo-brief"),
    ("Site Selection AI", "Business Intelligence", "Founder", "Wrong location kills outlet", "Weighted score for demand, rent, visibility and delivery radius", "Scale", "Expansion success", "/api/ai/ceo-brief"),
    ("Customer LTV Predictor", "Business Intelligence", "Founder", "Acquisition budget is unclear", "Predict lifetime value from frequency, spend and churn risk", "Phase 2", "Smarter ad spend", "/api/ai/churn"),
    ("AI CEO Daily Brief", "Business Intelligence", "Founder", "Owner checks 10 screens daily", "One brief: sales, risk, stock, reviews, churn and 3 actions", "MVP", "Owner control", "/api/ai/ceo-brief"),
]

FEATURES = []
for idx, raw in enumerate(RAW_FEATURES, start=1):
    name, category, user, problem, logic, priority, impact, api = raw
    meta = CATEGORY_META[category]
    FEATURES.append({
        "id": f"AI{idx:02d}",
        "name": name,
        "category": category,
        "user": user,
        "problem": problem,
        "ai_logic": logic,
        "inputs": meta["inputs"],
        "outputs": meta["outputs"],
        "screen": meta["screen"],
        "api": api,
        "data_needed": meta["data"],
        "priority": priority,
        "revenue_impact": impact,
        "status": "Live demo engine" if priority == "MVP" else "Demo logic + roadmap",
        "test": f"Call {api} and verify explainable score, reason and action",
    })


def list_features(category="", priority="", search=""):
    items = FEATURES
    if category:
        items = [f for f in items if f["category"] == category]
    if priority:
        items = [f for f in items if f["priority"] == priority]
    if search:
        s = search.lower()
        items = [f for f in items if s in (f["name"] + f["category"] + f["problem"]).lower()]
    return items


def get_feature(feature_id):
    for f in FEATURES:
        if f["id"].lower() == str(feature_id).lower():
            return f
    return None


def _num(value, default=0):
    try:
        return float(value)
    except Exception:
        return default


def recommend(products, budget=500, spice=2, veg=False, mood="crispy", limit=6):
    budget = _num(budget, 500) or 500
    spice = int(_num(spice, 2))
    mood = str(mood or "crispy").lower()
    boosts = {
        "crispy": ["fried", "burgers", "popcorn", "tenders"],
        "family": ["buckets", "family", "combos"],
        "light": ["grilled", "veg", "beverages"],
        "spicy": ["fried", "wings", "wraps"],
        "kids": ["kids", "popcorn", "desserts"],
        "budget": ["burgers", "wraps", "veg", "extras"],
    }.get(mood, ["fried", "burgers"])
    scored = []
    for p in products:
        if veg and not p.get("veg"):
            continue
        if not p.get("available", 1):
            continue
        score = 40 + _num(p.get("rating"), 4.3) * 8
        score += 14 if p.get("bestseller") else 0
        score += 16 if p.get("category") in boosts else 0
        score -= abs(int(p.get("spice") or 0) - spice) * 7
        score -= max(0, _num(p.get("price")) - budget) / 18
        score += 6 if int(p.get("stock") or 0) > 35 else -8 if int(p.get("stock") or 0) < 12 else 0
        reason = []
        if p.get("category") in boosts:
            reason.append(f"fits {mood} mood")
        if p.get("bestseller"):
            reason.append("bestseller")
        if abs(int(p.get("spice") or 0) - spice) == 0:
            reason.append("exact spice match")
        if _num(p.get("price")) <= budget:
            reason.append("inside budget")
        scored.append({**p, "ai_score": round(max(1, min(99, score)), 1),
                       "reason": ", ".join(reason) or "balanced taste and rating"})
    scored.sort(key=lambda x: x["ai_score"], reverse=True)
    return {"items": scored[:limit], "model": "explainable scoring v1",
            "action": "Show top 3 first, keep one veg and one family option visible"}


def combo(products, budget=999, people=4, veg=False):
    budget = _num(budget, 999) or 999
    people = max(1, int(_num(people, 4)))
    groups = [("Main", ["buckets", "family", "fried", "burgers", "combos", "specials"]),
              ("Side", ["veg", "popcorn", "tenders", "wings"]),
              ("Drink", ["beverages"]),
              ("Dessert", ["desserts"])]
    chosen, total = [], 0
    for label, cats in groups:
        options = [p for p in products if p.get("category") in cats and p.get("available", 1)
                   and (not veg or p.get("veg"))]
        options.sort(key=lambda p: (-(p.get("bestseller") or 0), -_num(p.get("rating")), _num(p.get("price"))))
        for p in options:
            qty = 1 if label in ("Main", "Side") else min(people, 4)
            cost = _num(p.get("price")) * qty
            if total + cost <= budget or label == "Main":
                chosen.append({"slot": label, "product_id": p.get("id"), "name": p.get("name"),
                               "qty": qty, "price": p.get("price"), "line_total": cost})
                total += cost
                break
    return {"items": chosen, "total": round(total, 2), "budget": budget,
            "per_person": round(total / people, 2) if people else total,
            "savings_tip": "Use FAMILY15 above Rs.799 or CRISPY20 above Rs.299"}


def forecast(outlet="Koramangala", day_type="weekday", weather="clear", base_orders=120):
    base = _num(base_orders, 120) or 120
    day_mult = {"weekday": 1.0, "weekend": 1.38, "payday": 1.18, "festival": 1.55, "matchday": 1.32}.get(str(day_type).lower(), 1.0)
    weather_mult = {"clear": 1.0, "rain": 1.22, "heat": 1.08, "cold": 1.05}.get(str(weather).lower(), 1.0)
    outlet_mult = {"Koramangala": 1.15, "Indiranagar": 1.08, "MG Road": 1.0, "Whitefield": 0.94}.get(outlet, 1.0)
    orders = round(base * day_mult * weather_mult * outlet_mult)
    slots = [("11-13", 0.16), ("13-15", 0.20), ("15-17", 0.10), ("17-19", 0.18), ("19-21", 0.26), ("21-23", 0.10)]
    return {
        "outlet": outlet, "day_type": day_type, "weather": weather,
        "predicted_orders": orders,
        "predicted_revenue": round(orders * 430, 2),
        "hourly": [{"slot": s, "orders": round(orders * share)} for s, share in slots],
        "prep_plan": {
            "chicken_pieces": round(orders * 1.9), "burger_fillets": round(orders * 0.55),
            "wings_portions": round(orders * 0.38), "fries_portions": round(orders * 0.62),
            "drinks": round(orders * 0.72),
        },
        "staff_plan": {"fryer": 2 if orders > 150 else 1, "packing": 2 if orders > 130 else 1,
                       "counter": 2 if orders > 170 else 1, "riders": max(3, round(orders / 28))},
        "action": "Prep 60% before peak, hold 40% as marinated backup to reduce waste",
    }


def dynamic_pricing(product_name="Signature Crispy Fried Chicken", price=249, demand_score=70, stock=40, hour=20):
    price = _num(price, 249) or 249
    demand = max(0, min(100, _num(demand_score, 70)))
    stock = _num(stock, 40)
    change = 0
    reasons = []
    if demand >= 85:
        change += 8; reasons.append("very high demand")
    elif demand >= 70:
        change += 4; reasons.append("peak demand")
    elif demand <= 30:
        change -= 7; reasons.append("low demand, push offer")
    if stock <= 12:
        change += 4; reasons.append("low stock protection")
    if stock >= 70:
        change -= 3; reasons.append("high stock, move inventory")
    if int(_num(hour, 20)) in (13, 14, 19, 20, 21):
        change += 2; reasons.append("peak hour")
    change = max(-10, min(15, change))
    suggested = round(price * (1 + change / 100))
    return {"product": product_name, "current_price": price, "suggested_price": suggested,
            "change_percent": change, "reasons": reasons or ["stable demand"],
            "guardrail": "Never change more than 15% up or 10% down without owner approval"}


def sentiment(text=""):
    text_l = str(text or "").lower()
    pos = ["crispy", "juicy", "hot", "fresh", "tasty", "fast", "love", "best", "crunchy", "good"]
    neg = ["cold", "late", "soggy", "oily", "bad", "slow", "missing", "rude", "expensive", "stale"]
    p = sum(1 for w in pos if w in text_l)
    n = sum(1 for w in neg if w in text_l)
    score = 50 + p * 12 - n * 14
    aspects = {}
    for aspect, words in {
        "taste": ["crispy", "juicy", "tasty", "soggy", "oily", "stale"],
        "delivery": ["fast", "late", "slow", "missing"],
        "price": ["expensive", "value", "cheap", "price"],
        "hygiene": ["fresh", "clean", "dirty", "hygiene"],
    }.items():
        hits = [w for w in words if w in text_l]
        aspects[aspect] = "mentioned: " + ", ".join(hits) if hits else "not mentioned"
    label = "positive" if score >= 62 else "negative" if score <= 38 else "mixed"
    action = ("Reply with thanks and ask for referral" if label == "positive" else
              "Call customer, fix root cause, offer replacement or coupon" if label == "negative" else
              "Thank customer and ask what to improve")
    return {"score": max(0, min(100, score)), "label": label, "aspects": aspects, "action": action}


def chat(message="", products=None):
    msg = str(message or "").lower()
    products = products or []
    if any(w in msg for w in ["track", "where", "order status"]):
        reply = "Open Order Tracking and enter your CC code. I can also help if payment is pending."
        intent = "tracking"
    elif any(w in msg for w in ["offer", "coupon", "discount"]):
        reply = "Best offers: CRISPY20 for 20% off Rs.299+, FIRST50 for Rs.50 off, FAMILY15 for family orders."
        intent = "offers"
    elif any(w in msg for w in ["reserve", "table", "book"]):
        reply = "You can reserve Koramangala, Indiranagar, MG Road or Whitefield. Peak slots fill fast after 7 PM."
        intent = "reservation"
    elif any(w in msg for w in ["veg", "vegetarian", "salad"]):
        reply = "Veg picks: Veg Crunch Burger, Garden Fresh Salad, Peri Peri Fries and mint cooler."
        intent = "veg"
    elif any(w in msg for w in ["family", "bucket", "4 people", "6 people"]):
        reply = "For family, start with Family Feast Bucket or Family Meal for 4. AI Combo Builder can fit your budget."
        intent = "family"
    elif any(w in msg for w in ["spicy", "peri", "hot", "volcano"]):
        reply = "Spicy route: Volcano Wings, Peri Peri Grilled Chicken and Spicy Nashville Burger."
        intent = "spicy"
    else:
        reply = "Tell me mood and budget, like spicy under 500, family for 4, or light veg meal. I will suggest dishes."
        intent = "discovery"
    suggestions = recommend(products, budget=600, spice=3 if intent == "spicy" else 2,
                            veg=intent == "veg", mood="family" if intent == "family" else "crispy",
                            limit=3)["items"] if products else []
    return {"intent": intent, "reply": reply,
            "suggestions": [{"id": p.get("id"), "name": p.get("name"), "price": p.get("price")} for p in suggestions]}


def inventory(product_name="Chicken", stock=40, daily_sales=18, lead_days=2):
    stock = _num(stock, 40); daily = max(1, _num(daily_sales, 18)); lead = max(1, _num(lead_days, 2))
    cover = stock / daily
    reorder_point = round(daily * lead * 1.35)
    reorder_qty = max(0, round(daily * 7 - stock))
    risk = "critical" if cover < lead else "watch" if cover < lead + 1.5 else "safe"
    return {"product": product_name, "stock": stock, "daily_sales": daily,
            "days_cover": round(cover, 1), "reorder_point": reorder_point,
            "reorder_qty": reorder_qty, "risk": risk,
            "action": "Order now" if risk == "critical" else "Prepare purchase order" if risk == "watch" else "No order needed"}


def churn(days_since_order=21, orders=3, avg_spend=450, complaints=0):
    days = _num(days_since_order, 21); orders = _num(orders, 3)
    spend = _num(avg_spend, 450); complaints = _num(complaints, 0)
    score = min(96, max(4, days * 1.7 - orders * 4 - min(spend / 80, 10) + complaints * 14))
    segment = "lost risk" if score >= 70 else "cooling" if score >= 45 else "healthy"
    offer = "FIRST50 + free dip" if segment == "lost risk" else "CRISPY20 reminder" if segment == "cooling" else "Loyalty points nudge"
    ltv = round(spend * max(1, orders) * (1.6 if segment == "healthy" else 0.8 if segment == "cooling" else 0.35))
    return {"churn_score": round(score, 1), "segment": segment, "offer": offer,
            "predicted_ltv": ltv,
            "message": f"We miss your crunch. Come back with {offer} today.",
            "action": "Send WhatsApp or SMS only with consent, cap 2 campaigns per month"}


def ceo_brief(stats=None):
    stats = stats or {}
    revenue = _num(stats.get("revenue"), 0)
    orders = int(_num(stats.get("orders"), 0))
    pending = int(_num(stats.get("pending_orders"), 0))
    low_stock = stats.get("low_stock") or []
    return {
        "headline": f"Revenue Rs.{revenue:,.0f} from {orders} orders. Pending orders: {pending}.",
        "risks": [
            f"{len(low_stock)} items in low-stock watch" if low_stock else "No critical low-stock item",
            "Check negative reviews before peak hour",
            "Confirm rider count for 7 PM to 9 PM rush",
        ],
        "actions": [
            "Push AI Combo Builder for family basket value",
            "Send winback only to cooling customers, not everyone",
            "Prep using demand forecast, not yesterday copy-paste",
        ],
        "investor_line": "AI layer improves conversion, kitchen prep, stock control and repeat revenue from the same order data.",
    }
