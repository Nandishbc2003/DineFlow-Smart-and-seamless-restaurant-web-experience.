/* Cluck & Crust Streamlit web adapter.
   Normal backend mode uses frontend/js/api.js and real /api routes.
   Streamlit mode injects this file instead: the same 41-page web app runs
   inside Python, and API calls are answered by this local engine
   (browser localStorage) unless CC_API_BASE points to a deployed backend. */
(function () {
  "use strict";

  /* ---------- storage + clipboard fallbacks for Streamlit iframe ---------- */
  function memoryStorage() {
    const data = {};
    return {
      getItem: k => (k in data ? data[k] : null),
      setItem: (k, v) => { data[k] = String(v); },
      removeItem: k => { delete data[k]; },
      clear: () => { Object.keys(data).forEach(k => delete data[k]); }
    };
  }
  ["localStorage", "sessionStorage"].forEach(name => {
    try {
      const s = window[name];
      const t = "__cc_test__";
      s.setItem(t, "1"); s.removeItem(t);
    } catch (e) {
      try { Object.defineProperty(window, name, { value: memoryStorage() }); } catch (_) {}
    }
  });
  const store = {
    get(k){ try { return window.localStorage.getItem(k); } catch(e){ return null; } },
    set(k,v){ try { window.localStorage.setItem(k, v); } catch(e){} },
    remove(k){ try { window.localStorage.removeItem(k); } catch(e){} }
  };
  try {
    if (!navigator.clipboard || !navigator.clipboard.writeText) {
      Object.defineProperty(navigator, "clipboard", {
        value: { writeText: async () => true }
      });
    }
  } catch (e) {}

  const START = Date.now();
  const DB_VERSION = String(window.CC_DB_VERSION || "1");
  const DB_KEY = "cc_streamlit_db_" + DB_VERSION;
  const API_BASE = String(window.CC_API_BASE || "").replace(/\/$/, "");
  const ADDONS = {
    cheese: ["Extra Cheese", 39], dip: ["Garlic Mayo Dip", 29],
    fries: ["Peri Peri Fries", 99], drink: ["Iced Cola", 79],
    sauce: ["Cheese Dip", 49]
  };
  const PORTIONS = { regular: 0, large: 80, family: 160 };
  const SLOTS = ["11:00", "12:00", "13:00", "14:00", "16:00", "17:00",
                 "18:00", "19:00", "20:00", "21:00"];
  const STAGES = ["confirmed", "preparing", "ready", "picked_up", "delivered"];
  const listeners = [];

  const clone = x => JSON.parse(JSON.stringify(x));
  const nowISO = () => new Date().toISOString();
  const todayStr = (offsetDays = 0) => {
    const d = new Date(); d.setDate(d.getDate() + offsetDays);
    return d.toISOString().slice(0, 10);
  };
  const uid = prefix => prefix + Math.random().toString(36).slice(2, 8).toUpperCase();
  const round2 = n => Math.round(Number(n || 0) * 100) / 100;

  /* ---------- seed ---------- */
  function seedDB() {
    const seed = window.CC_SEED || {};
    const categories = (seed.categories || [["fried", "Fried Chicken"], ["burgers", "Chicken Burgers"]])
      .map(([slug, name]) => ({ slug, name }));
    const products = (seed.products || [
      ["Signature Crispy Fried Chicken (2 Pc)", "fried", 249, 299, 2, 0, 1, "fried-chicken.jpg", "12-hour brined, hand-breaded, pressure-fried golden."],
      ["Cluck Classic Burger", "burgers", 199, 249, 1, 0, 1, "burger.jpg", "Crispy fillet, lettuce, tomato, house mayo, brioche."]
    ]).map((p, i) => ({
      id: i + 1, name: p[0], category: p[1], price: p[2], mrp: p[3],
      spice: p[4], veg: p[5], bestseller: p[6], image: p[7], description: p[8],
      rating: Math.round((4.2 + ((i * 7) % 8) / 10) * 10) / 10,
      stock: 18 + ((i * 13) % 70), available: 1
    }));
    const coupons = (seed.coupons || [
      ["CRISPY20", "percent", 20, 200, 299, "20% off up to Rs.200 on Rs.299+"]
    ]).map((c, i) => ({
      id: i + 1, code: c[0], kind: c[1], value: c[2], max_discount: c[3],
      min_order: c[4], description: c[5], active: 1, used_count: 12 + i * 7
    }));
    const outlets = (seed.outlets || [
      ["Koramangala", "80 Feet Road, Koramangala, Bengaluru 560095", "+91 80 4719 1001", "11 AM - 11 PM"]
    ]).map((o, i) => ({ id: i + 1, name: o[0], address: o[1], phone: o[2], hours: o[3],
      area: o[4] || "", pincode: o[5] || "", zone: o[6] || "", landmark: o[7] || "",
      website_url: o[8] || "", maps_url: o[9] || "", status: o[10] || "Open" }));
    const blog = (seed.blog || [
      ["The 12-Hour Brine Secret", "Why our chicken stays juicy inside a shattering crust.", "blog-brine"]
    ]).map((b, i) => ({
      id: i + 1, title: b[0], excerpt: b[1], slug: b[2],
      body: b[1] + " At Cluck & Crust we brine, bread and fry in small batches through the day, " +
        "so the crust shatters and the centre stays juicy. This is the same standard in every outlet: " +
        "fresh chicken, house spice blend, hot oil checked twice daily, and nothing held under a lamp " +
        "beyond twenty minutes. Come taste the difference, or order live and watch your meal move " +
        "from fryer to door."
    }));

    const users = [
      { id: 1, name: "Admin", email: "admin@cluckandcrust.in", phone: "+91 80 4719 1000",
        password: "admin123", role: "admin", loyalty_points: 0, created_at: nowISO() },
      { id: 2, name: "Kitchen Lead", email: "kitchen@cluckandcrust.in", phone: "+91 80 4719 1001",
        password: "kitchen123", role: "kitchen", loyalty_points: 0, created_at: nowISO() },
      { id: 3, name: "Demo Customer", email: "demo@cluckandcrust.in", phone: "9876543210",
        password: "demo123", role: "customer", loyalty_points: 180, created_at: nowISO() }
    ];

    function makeOrder(n, daysAgo, status, customer, itemsSpec, payment) {
      const items = itemsSpec.map(([pid, qty]) => {
        const p = products.find(x => x.id === pid) || products[0];
        return { product_id: p.id, name: p.name, image: p.image, category: p.category,
                 qty, portion: "regular", addons: [], unit_price: p.price,
                 line_total: p.price * qty };
      });
      const subtotal = items.reduce((a, i) => a + i.line_total, 0);
      const gst = round2(subtotal * 0.05);
      const delivery = subtotal >= 499 ? 0 : 49;
      const created = new Date(); created.setDate(created.getDate() - daysAgo);
      return {
        id: n, code: "CC-2027-DEMO" + String(n).padStart(2, "0"),
        user_id: customer.id, customer_name: customer.name, phone: customer.phone,
        email: customer.email, fulfilment: "delivery", outlet: "Koramangala",
        address: "Koramangala, Bengaluru", notes: "", items, subtotal,
        discount: 0, points_redeemed: 0, gst, delivery_fee: delivery,
        total: round2(subtotal + gst + delivery), coupon: "",
        payment_method: payment, payment_status: payment === "cod" ? "pending" : "paid",
        status, eta_minutes: status === "delivered" ? 0 : 35,
        rider: status === "picked_up" ? "Ravi Kumar" : "",
        points_to_earn: Math.floor((subtotal + gst + delivery) / 10),
        created_at: created.toISOString()
      };
    }
    const demo = users[2];
    const orders = [
      makeOrder(1, 6, "delivered", demo, [[1, 2], [36, 1]], "upi"),
      makeOrder(2, 5, "delivered", demo, [[7, 2], [13, 1]], "card"),
      makeOrder(3, 4, "delivered", demo, [[16, 1], [39, 2]], "cod"),
      makeOrder(4, 3, "delivered", demo, [[4, 1], [26, 1]], "upi"),
      makeOrder(5, 2, "delivered", demo, [[18, 1]], "card"),
      makeOrder(6, 1, "delivered", demo, [[10, 2], [41, 2]], "upi"),
      makeOrder(7, 0, "preparing", demo, [[1, 1], [35, 2]], "cod"),
      makeOrder(8, 0, "confirmed", demo, [[8, 1], [14, 1]], "upi")
    ];

    return {
      version: DB_VERSION,
      settings: {
        announcement: "CRISPY20: 20% OFF on Rs.299+ | Free delivery above Rs.499",
        delivery_fee: 49, free_delivery_above: 499, gst_percent: 5,
        restaurant_name: "Cluck & Crust", phone: "+91 80 4719 1000",
        email: "hello@cluckandcrust.in", city: "Bengaluru",
        gstin: "29AAKCC0000A1Z5 (update in Admin settings)",
        fssai: "11227000000000 (update in Admin settings)"
      },
      categories, products, coupons, outlets, blog, users, orders,
      reservations: [
        { id: 1, code: "RSV-DEMO01", user_id: 3, name: "Demo Customer", phone: "9876543210",
          outlet: "Koramangala", date: todayStr(1), time: "19:00", guests: 4,
          notes: "Window seat", status: "confirmed", created_at: nowISO() },
        { id: 2, code: "RSV-DEMO02", user_id: 3, name: "Demo Customer", phone: "9876543210",
          outlet: "Indiranagar", date: todayStr(2), time: "20:00", guests: 2,
          notes: "", status: "confirmed", created_at: nowISO() }
      ],
      reviews: [
        { id: 1, name: "Ananya S", rating: 5, title: "Crackling crust", product_id: 1,
          body: "The coating actually shatters. Juicy inside, not greasy.", created_at: nowISO() },
        { id: 2, name: "Rohan M", rating: 5, title: "Bucket night done right", product_id: 16,
          body: "Family bucket fed five of us and tracking was spot on.", created_at: nowISO() },
        { id: 3, name: "Priya K", rating: 4, title: "Peri peri heat", product_id: 4,
          body: "Proper chilli warmth with lemon. Will reorder.", created_at: nowISO() },
        { id: 4, name: "Arjun D", rating: 5, title: "Burger stays crunchy", product_id: 7,
          body: "Even after delivery the fillet was crisp. Rare.", created_at: nowISO() },
        { id: 5, name: "Meera N", rating: 5, title: "Kids approved", product_id: 31,
          body: "Mild, fresh and the sticker made my daughter's day.", created_at: nowISO() },
        { id: 6, name: "Vikram R", rating: 4, title: "Fast and hot", product_id: 26,
          body: "Combo arrived in 32 minutes, fries still crisp.", created_at: nowISO() }
      ],
      messages: [],
      payments: [],
      credit_memos: [
        { id: 1, code: "CM-2027-DEMO01", order_code: "CC-2027-DEMO06", user_id: 3,
          customer_name: "Demo Customer", email: "demo@cluckandcrust.in",
          phone: "9876543210", amount: 100, reason: "Goodwill adjustment (demo)",
          status: "issued", issued_by: "admin@cluckandcrust.in", created_at: nowISO() }
      ],
      wishlist: { "3": [1, 7, 16] },
      loyalty_ledger: [
        { id: 1, user_id: 3, points: 50, reason: "Welcome bonus", order_code: "", created_at: nowISO() },
        { id: 2, user_id: 3, points: 130, reason: "Order rewards", order_code: "CC-2027-DEMO06", created_at: nowISO() }
      ],
      notifications: [
        { id: 1, title: "New order CC-2027-DEMO08", body: "Double Crunch Burger + Chicken Popcorn Large",
          created_at: nowISO(), read: 0 },
        { id: 2, title: "Reservation RSV-DEMO01", body: "4 guests, Koramangala, tomorrow 19:00",
          created_at: nowISO(), read: 0 }
      ],
      events: [
        { event: "connected", at: nowISO(), data: { mode: "streamlit-local" } },
        { event: "order.created", at: nowISO(), data: { code: "CC-2027-DEMO08", total: orders[7].total } }
      ],
      counters: { user: 4, order: 9, reservation: 3, review: 7, message: 1,
                  payment: 1, notification: 3, ledger: 3, credit_memo: 2 }
    };
  }

  function loadDB() {
    try {
      const raw = store.get(DB_KEY);
      if (raw) {
        const db = JSON.parse(raw);
        const fresh = seedDB();
        if (!db.products || db.products.length < fresh.products.length) db.products = fresh.products;
        if (!db.outlets || db.outlets.length < fresh.outlets.length) db.outlets = fresh.outlets;
        if (!db.categories || db.categories.length < fresh.categories.length) db.categories = fresh.categories;
        if (!db.credit_memos) db.credit_memos = fresh.credit_memos;
        db.counters = Object.assign({}, fresh.counters, db.counters || {});
        if (!db.counters.credit_memo) db.counters.credit_memo = fresh.counters.credit_memo;
        if (!db.settings.gstin) db.settings.gstin = fresh.settings.gstin;
        if (!db.settings.fssai) db.settings.fssai = fresh.settings.fssai;
        saveDB(db);
        return db;
      }
    } catch (e) {}
    const db = seedDB();
    if (DB_VERSION !== "1") {
      ["cc_cart", "cc_token", "cc_user", "cc_wishlist"].forEach(k => {
        store.remove(k);
      });
    }
    saveDB(db);
    return db;
  }
  function saveDB(db) {
    store.set(DB_KEY, JSON.stringify(db));
  }
  let DB = loadDB();

  function emit(name, data) {
    DB.events.push({ event: name, at: nowISO(), data: data || {} });
    if (DB.events.length > 80) DB.events = DB.events.slice(-80);
    saveDB(DB);
    listeners.slice().forEach(fn => { try { fn(name, data || {}); } catch (e) {} });
  }
  function notify(title, body) {
    DB.notifications.unshift({
      id: DB.counters.notification++, title, body, created_at: nowISO(), read: 0
    });
    DB.notifications = DB.notifications.slice(0, 60);
  }

  /* ---------- auth helpers ---------- */
  function publicUser(u) {
    if (!u) return null;
    const { password, ...rest } = u;
    return rest;
  }
  function currentUser() {
    const token = API.token || "";
    const m = token.match(/^local\.(\d+)\./);
    if (!m) return null;
    return DB.users.find(u => u.id === Number(m[1])) || null;
  }
  function requireUser() {
    const u = currentUser();
    if (!u) throw new Error("Please login to continue");
    return u;
  }
  function requireStaff() {
    const u = requireUser();
    if (!["admin", "kitchen"].includes(u.role)) throw new Error("Admin or kitchen login required");
    return u;
  }
  function tier(points) {
    return points >= 1000 ? "Gold" : points >= 400 ? "Silver" : "Bronze";
  }

  /* ---------- pricing (mirrors backend services.quote) ---------- */
  function quote(items, couponCode = "", points = 0, fulfilment = "delivery", user = null) {
    if (!items || !items.length) throw new Error("Cart is empty");
    const lines = [];
    let subtotal = 0;
    for (const item of items) {
      const pid = item.product_id || item.id;
      const qty = Math.max(1, Math.min(20, Number(item.qty || 1)));
      const p = DB.products.find(x => x.id === Number(pid));
      if (!p) throw new Error("Product " + pid + " not found");
      if (!p.available) throw new Error(p.name + " is unavailable");
      const portion = item.portion || "regular";
      let unit = p.price + (PORTIONS[portion] || 0);
      const chosen = [];
      (item.addons || []).forEach(key => {
        if (ADDONS[key]) {
          chosen.push({ key, name: ADDONS[key][0], price: ADDONS[key][1] });
          unit += ADDONS[key][1];
        }
      });
      const lineTotal = unit * qty;
      subtotal += lineTotal;
      lines.push({ product_id: p.id, name: p.name, image: p.image, category: p.category,
                   qty, portion, addons: chosen, unit_price: unit,
                   line_total: lineTotal, note: item.note || "" });
    }
    let discount = 0, coupon = null, freeShip = false;
    if (couponCode) {
      coupon = DB.coupons.find(c => c.code === String(couponCode).toUpperCase() && c.active);
      if (!coupon) throw new Error("Coupon not found or inactive");
      if (subtotal < coupon.min_order) {
        throw new Error(coupon.code + " needs Rs." + coupon.min_order + "+");
      }
      if (coupon.kind === "percent") discount = Math.min(subtotal * coupon.value / 100, coupon.max_discount);
      else if (coupon.kind === "flat") discount = coupon.value;
      else if (coupon.kind === "freeship") freeShip = true;
    }
    const maxPoints = user ? Number(user.loyalty_points || 0) : 0;
    const redeem = Math.max(0, Math.min(Number(points || 0), maxPoints, Math.floor(subtotal - discount)));
    const taxable = subtotal - discount - redeem;
    const gst = round2(taxable * Number(DB.settings.gst_percent || 5) / 100);
    const fee = Number(DB.settings.delivery_fee || 49);
    const freeAbove = Number(DB.settings.free_delivery_above || 499);
    const delivery = (fulfilment !== "delivery" || freeShip || taxable >= freeAbove) ? 0 : fee;
    const total = round2(taxable + gst + delivery);
    return {
      items: lines, subtotal: round2(subtotal), discount: round2(discount),
      coupon: coupon ? coupon.code : "", points_redeemed: redeem, gst,
      delivery_fee: delivery, total,
      savings: round2(discount + redeem + (delivery === 0 ? fee : 0)),
      points_to_earn: Math.floor(total / 10), free_delivery_above: freeAbove
    };
  }

  function orderView(o) {
    const data = clone(o);
    data.stage_index = STAGES.indexOf(o.status);
    data.stages = STAGES.slice();
    return data;
  }


  /* ---------- AI Startup Lab local engines ---------- */
  const AI_FEATURES = (window.CC_SEED && window.CC_SEED.ai_features) || [];
  function aiRecommend(body) {
    const budget = Number(body.budget || 500), spice = Number(body.spice ?? 2);
    const mood = String(body.mood || "crispy").toLowerCase();
    const boosts = {crispy:["fried","burgers","popcorn","tenders"], family:["buckets","family","combos"],
      light:["grilled","veg","beverages"], spicy:["fried","wings","wraps"],
      kids:["kids","popcorn","desserts"], budget:["burgers","wraps","veg","extras"]}[mood] || ["fried","burgers"];
    const items = DB.products.filter(p => p.available && (!body.veg || p.veg)).map(p => {
      let score = 40 + p.rating * 8 + (p.bestseller ? 14 : 0) + (boosts.includes(p.category) ? 16 : 0)
        - Math.abs((p.spice || 0) - spice) * 7 - Math.max(0, p.price - budget) / 18
        + (p.stock > 35 ? 6 : p.stock < 12 ? -8 : 0);
      const reason = [];
      if (boosts.includes(p.category)) reason.push("fits " + mood + " mood");
      if (p.bestseller) reason.push("bestseller");
      if ((p.spice || 0) === spice) reason.push("exact spice match");
      if (p.price <= budget) reason.push("inside budget");
      return {...p, ai_score: Math.round(Math.max(1, Math.min(99, score)) * 10) / 10,
              reason: reason.join(", ") || "balanced taste and rating"};
    }).sort((a,b) => b.ai_score - a.ai_score).slice(0, Number(body.limit || 6));
    return {items, model:"explainable scoring v1", action:"Show top 3 first, keep one veg and one family option visible"};
  }
  function aiCombo(body) {
    const budget = Number(body.budget || 999), people = Math.max(1, Number(body.people || 4));
    const groups = [["Main",["buckets","family","fried","burgers","combos","specials"]],
      ["Side",["veg","popcorn","tenders","wings"]], ["Drink",["beverages"]], ["Dessert",["desserts"]]];
    const items = []; let total = 0;
    groups.forEach(([slot,cats]) => {
      const options = DB.products.filter(p => cats.includes(p.category) && p.available && (!body.veg || p.veg))
        .sort((a,b) => (b.bestseller-a.bestseller) || (b.rating-a.rating) || (a.price-b.price));
      for (const p of options) {
        const qty = (slot === "Main" || slot === "Side") ? 1 : Math.min(people,4);
        const cost = p.price * qty;
        if (total + cost <= budget || slot === "Main") {
          items.push({slot, product_id:p.id, name:p.name, qty, price:p.price, line_total:cost});
          total += cost; break;
        }
      }
    });
    return {items, total, budget, per_person:Math.round(total/people),
      savings_tip:"Use FAMILY15 above Rs.799 or CRISPY20 above Rs.299"};
  }
  function aiForecast(body) {
    const base = Number(body.base_orders || 120);
    const dayMult = {weekday:1, weekend:1.38, payday:1.18, festival:1.55, matchday:1.32}[body.day_type] || 1;
    const weatherMult = {clear:1, rain:1.22, heat:1.08, cold:1.05}[body.weather] || 1;
    const outletMult = {Koramangala:1.15, Indiranagar:1.08, "MG Road":1, Whitefield:.94}[body.outlet] || 1;
    const orders = Math.round(base * dayMult * weatherMult * outletMult);
    return {outlet:body.outlet || "Koramangala", day_type:body.day_type || "weekday",
      weather:body.weather || "clear", predicted_orders:orders, predicted_revenue:orders*430,
      hourly:[["11-13",.16],["13-15",.20],["15-17",.10],["17-19",.18],["19-21",.26],["21-23",.10]]
        .map(([slot,share]) => ({slot, orders:Math.round(orders*share)})),
      prep_plan:{chicken_pieces:Math.round(orders*1.9), burger_fillets:Math.round(orders*.55),
        wings_portions:Math.round(orders*.38), fries_portions:Math.round(orders*.62), drinks:Math.round(orders*.72)},
      staff_plan:{fryer:orders>150?2:1, packing:orders>130?2:1, counter:orders>170?2:1,
        riders:Math.max(3, Math.round(orders/28))},
      action:"Prep 60% before peak, hold 40% as marinated backup to reduce waste"};
  }
  function aiPricing(body) {
    const price = Number(body.price || 249), demand = Number(body.demand_score ?? 70);
    const stock = Number(body.stock ?? 40), hour = Number(body.hour ?? 20);
    let change = 0; const reasons = [];
    if (demand >= 85) {change += 8; reasons.push("very high demand");}
    else if (demand >= 70) {change += 4; reasons.push("peak demand");}
    else if (demand <= 30) {change -= 7; reasons.push("low demand, push offer");}
    if (stock <= 12) {change += 4; reasons.push("low stock protection");}
    if (stock >= 70) {change -= 3; reasons.push("high stock, move inventory");}
    if ([13,14,19,20,21].includes(hour)) {change += 2; reasons.push("peak hour");}
    change = Math.max(-10, Math.min(15, change));
    return {product:body.product || "Signature Crispy Fried Chicken", current_price:price,
      suggested_price:Math.round(price*(1+change/100)), change_percent:change,
      reasons:reasons.length ? reasons : ["stable demand"],
      guardrail:"Never change more than 15% up or 10% down without owner approval"};
  }
  function aiSentiment(body) {
    const t = String(body.text || "").toLowerCase();
    const pos = ["crispy","juicy","hot","fresh","tasty","fast","love","best","crunchy","good"];
    const neg = ["cold","late","soggy","oily","bad","slow","missing","rude","expensive","stale"];
    const score = Math.max(0, Math.min(100, 50 + pos.filter(w=>t.includes(w)).length*12
      - neg.filter(w=>t.includes(w)).length*14));
    const label = score >= 62 ? "positive" : score <= 38 ? "negative" : "mixed";
    return {score, label, action:label==="positive" ? "Reply with thanks and ask for referral" :
      label==="negative" ? "Call customer, fix root cause, offer replacement or coupon" :
      "Thank customer and ask what to improve"};
  }
  function aiChat(body) {
    const msg = String(body.message || "").toLowerCase();
    let intent = "discovery", reply = "Tell me mood and budget, like spicy under 500, family for 4, or light veg meal.";
    if (/track|where|order status/.test(msg)) {intent="tracking"; reply="Open Order Tracking and enter your CC code.";}
    else if (/offer|coupon|discount/.test(msg)) {intent="offers"; reply="Best offers: CRISPY20, FIRST50 and FAMILY15.";}
    else if (/reserve|table|book/.test(msg)) {intent="reservation"; reply="Reserve Koramangala, Indiranagar, MG Road or Whitefield. Peak slots fill after 7 PM.";}
    else if (/veg|vegetarian|salad/.test(msg)) {intent="veg"; reply="Veg picks: Veg Crunch Burger, Garden Fresh Salad, Peri Peri Fries.";}
    else if (/family|bucket|4 people|6 people/.test(msg)) {intent="family"; reply="Try Family Feast Bucket or AI Combo Builder for your budget.";}
    else if (/spicy|peri|hot|volcano/.test(msg)) {intent="spicy"; reply="Spicy route: Volcano Wings, Peri Peri Grilled Chicken, Nashville Burger.";}
    const suggestions = aiRecommend({budget:600, spice:intent==="spicy"?3:2, veg:intent==="veg",
      mood:intent==="family"?"family":"crispy", limit:3}).items
      .map(p => ({id:p.id, name:p.name, price:p.price}));
    return {intent, reply, suggestions};
  }
  function aiInventory(body) {
    const stock = Number(body.stock ?? 40), daily = Math.max(1, Number(body.daily_sales || 18));
    const lead = Math.max(1, Number(body.lead_days || 2)), cover = stock/daily;
    const risk = cover < lead ? "critical" : cover < lead+1.5 ? "watch" : "safe";
    return {product:body.product || "Chicken", stock, daily_sales:daily,
      days_cover:Math.round(cover*10)/10, reorder_point:Math.round(daily*lead*1.35),
      reorder_qty:Math.max(0, Math.round(daily*7-stock)), risk,
      action:risk==="critical" ? "Order now" : risk==="watch" ? "Prepare purchase order" : "No order needed"};
  }
  function aiChurn(body) {
    const days = Number(body.days_since_order ?? 21), orders = Number(body.orders ?? 3);
    const spend = Number(body.avg_spend ?? 450), complaints = Number(body.complaints ?? 0);
    const score = Math.round(Math.min(96, Math.max(4,
      days*1.7 - orders*4 - Math.min(spend/80,10) + complaints*14)) * 10) / 10;
    const segment = score >= 70 ? "lost risk" : score >= 45 ? "cooling" : "healthy";
    const offer = segment==="lost risk" ? "FIRST50 + free dip" :
      segment==="cooling" ? "CRISPY20 reminder" : "Loyalty points nudge";
    return {churn_score:score, segment, offer,
      predicted_ltv:Math.round(spend*Math.max(1,orders)*(segment==="healthy"?1.6:segment==="cooling"?.8:.35)),
      message:"We miss your crunch. Come back with " + offer + " today.",
      action:"Send WhatsApp or SMS only with consent, cap 2 campaigns per month"};
  }
  function aiCeoBrief() {
    const valid = DB.orders.filter(o => o.status !== "cancelled");
    const revenue = valid.reduce((a,o) => a + Number(o.total || 0), 0);
    const pending = DB.orders.filter(o => ["placed","preparing","ready"].includes(o.status)).length;
    const low = DB.products.filter(p => p.stock < 20);
    return {headline:"Revenue Rs." + Math.round(revenue).toLocaleString("en-IN") +
        " from " + valid.length + " orders. Pending orders: " + pending + ".",
      risks:[low.length ? low.length + " items in low-stock watch" : "No critical low-stock item",
        "Check negative reviews before peak hour", "Confirm rider count for 7 PM to 9 PM rush"],
      actions:["Push AI Combo Builder for family basket value",
        "Send winback only to cooling customers, not everyone",
        "Prep using demand forecast, not yesterday copy-paste"],
      investor_line:"AI layer improves conversion, kitchen prep, stock control and repeat revenue from the same order data."};
  }

  /* ---------- documents: invoice + credit memo ---------- */
  const moneyRs = n => "Rs." + Number(n || 0).toLocaleString("en-IN",
    {minimumFractionDigits: 2, maximumFractionDigits: 2});
  function invoiceData(order) {
    const gst = Number(order.gst || 0);
    return {
      invoice_no: "INV-" + order.code, order_code: order.code,
      date: order.created_at, customer_name: order.customer_name,
      phone: order.phone, email: order.email, address: order.address,
      outlet: order.outlet, fulfilment: order.fulfilment, items: order.items,
      subtotal: order.subtotal, discount: order.discount,
      points_redeemed: order.points_redeemed,
      taxable: round2(order.subtotal - order.discount - order.points_redeemed),
      cgst: round2(gst / 2), sgst: round2(gst - gst / 2), gst,
      delivery_fee: order.delivery_fee, total: order.total, coupon: order.coupon,
      payment_method: order.payment_method, payment_status: order.payment_status,
      status: order.status, gstin: DB.settings.gstin || "", fssai: DB.settings.fssai || ""
    };
  }
  function invoiceLines(inv) {
    const lines = ["## TAX INVOICE", "Invoice No: " + inv.invoice_no,
      "Order Code: " + inv.order_code, "Date: " + inv.date,
      "Outlet: " + inv.outlet + "  |  Fulfilment: " + inv.fulfilment,
      "GSTIN: " + inv.gstin, "FSSAI: " + inv.fssai, "--",
      "## Billed To", inv.customer_name,
      "Phone: " + inv.phone + "  Email: " + inv.email,
      "Address: " + (inv.address || "-"), "--", "## Items"];
    inv.items.forEach(i => {
      const addons = (i.addons || []).map(a => a.name).join(", ");
      lines.push(i.qty + " x " + i.name + " (" + (i.portion || "regular") + ")" +
        (addons ? " + " + addons : "") + "  @ " + moneyRs(i.unit_price) +
        "  =  " + moneyRs(i.line_total));
    });
    lines.push("--", "Subtotal: " + moneyRs(inv.subtotal),
      "Discount: -" + moneyRs(inv.discount) + (inv.coupon ? "  (Coupon " + inv.coupon + ")" : ""),
      "Loyalty points redeemed: -" + moneyRs(inv.points_redeemed),
      "Taxable value: " + moneyRs(inv.taxable),
      "CGST (2.5%): " + moneyRs(inv.cgst), "SGST (2.5%): " + moneyRs(inv.sgst),
      "Delivery fee: " + moneyRs(inv.delivery_fee), "--",
      "## Grand Total: " + moneyRs(inv.total),
      "Payment: " + inv.payment_method + " / " + inv.payment_status,
      "Order status: " + inv.status, "",
      "Thank you for ordering from Cluck & Crust.",
      "This is a computer-generated invoice.");
    return lines;
  }
  function canAccessMemo(user, memo) {
    if (!user) return false;
    if (["admin", "kitchen"].includes(user.role)) return true;
    return memo.user_id === user.id || (memo.email && memo.email === user.email);
  }
  function makePdfBlob(title, lines, subtitle) {
    const esc = s => String(s).replace(/\\/g, "\\\\").replace(/\(/g, "\\(")
      .replace(/\)/g, "\\)").replace(/₹/g, "Rs.")
      .replace(/[^\x00-\x7F]/g, "?");
    const wrapped = [];
    lines.forEach(line => {
      line = String(line);
      if (line.startsWith("## ")) wrapped.push(["h", line.slice(3)]);
      else if (/^[-=]{3,}$/.test(line.trim())) wrapped.push(["rule", ""]);
      else if (!line.trim()) wrapped.push(["blank", ""]);
      else {
        let rest = line;
        while (rest.length > 92) {
          let cut = rest.lastIndexOf(" ", 92);
          if (cut < 40) cut = 92;
          wrapped.push(["t", rest.slice(0, cut)]);
          rest = rest.slice(cut).trim();
        }
        wrapped.push(["t", rest]);
      }
    });
    const perPage = 46;
    const pages = [];
    for (let i = 0; i < Math.max(1, wrapped.length); i += perPage)
      pages.push(wrapped.slice(i, i + perPage));
    const objects = [];
    const add = body => { objects.push(body); return objects.length; };
    const fontRegular = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>");
    const fontBold = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>");
    const pageIds = [];
    pages.forEach((pageLines, idx) => {
      const stream = ["BT", "/F2 17 Tf", "48 792 Td", "(" + esc(title) + ") Tj", "ET"];
      if (subtitle) stream.push("BT", "/F1 10 Tf", "48 774 Td",
        "(" + esc(subtitle) + ") Tj", "ET");
      let y = 748;
      pageLines.forEach(([kind, text]) => {
        if (kind === "blank") { y -= 8; return; }
        if (kind === "rule") {
          stream.push("0.85 0.16 0.16 RG 1.4 w 48 " + (y + 4) + " m 547 " + (y + 4) + " l S");
          y -= 12; return;
        }
        if (kind === "h") {
          stream.push("BT", "/F2 12.5 Tf", "48 " + y + " Td", "(" + esc(text) + ") Tj", "ET");
          y -= 19;
        } else {
          stream.push("BT", "/F1 10.5 Tf", "48 " + y + " Td", "(" + esc(text) + ") Tj", "ET");
          y -= 15;
        }
      });
      stream.push("BT", "/F1 8.5 Tf", "48 36 Td",
        "(Cluck & Crust - Crispy Outside. Juicy Inside.   Page " + (idx + 1) +
        " of " + pages.length + ") Tj", "ET");
      const content = stream.join("\n");
      const contentId = add("<< /Length " + content.length + " >>\nstream\n" +
        content + "\nendstream");
      pageIds.push(contentId);
    });
    const pagesIdPlaceholder = objects.length + pageIds.length + 1;
    const kids = pageIds.map(contentId => add(
      "<< /Type /Page /Parent " + pagesIdPlaceholder + " 0 R /MediaBox [0 0 595 842] " +
      "/Contents " + contentId + " 0 R /Resources << /Font << /F1 " + fontRegular +
      " 0 R /F2 " + fontBold + " 0 R >> >> >>"));
    const pagesId = add("<< /Type /Pages /Kids [" +
      kids.map(k => k + " 0 R").join(" ") + "] /Count " + kids.length + " >>");
    const catalogId = add("<< /Type /Catalog /Pages " + pagesId + " 0 R >>");
    let out = "%PDF-1.4\n";
    const offsets = [];
    objects.forEach((body, i) => {
      offsets.push(out.length);
      out += (i + 1) + " 0 obj\n" + body + "\nendobj\n";
    });
    const xref = out.length;
    out += "xref\n0 " + (objects.length + 1) + "\n0000000000 65535 f \n";
    offsets.forEach(off => {
      out += String(off).padStart(10, "0") + " 00000 n \n";
    });
    out += "trailer\n<< /Size " + (objects.length + 1) + " /Root " + catalogId +
      " 0 R >>\nstartxref\n" + xref + "\n%%EOF\n";
    return new Blob([out], {type: "application/pdf"});
  }
  function saveBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = filename;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
    return filename;
  }

  const ENDPOINTS = [
    ["GET", "/api/health", "Service health and counts"],
    ["GET", "/api/docs", "API endpoint catalogue"],
    ["GET", "/api/openapi.json", "OpenAPI document"],
    ["GET", "/api/settings", "Public site settings"],
    ["GET", "/api/coupons", "Active coupons"],
    ["GET", "/api/outlets", "Outlets and reservation slots"],
    ["GET", "/api/menu/categories", "Menu categories with counts"],
    ["GET", "/api/menu/products", "Search, filter and sort products"],
    ["GET", "/api/menu/products/{id}", "Product detail, related and reviews"],
    ["POST", "/api/cart/quote", "Price a cart with coupon and points"],
    ["POST", "/api/auth/register", "Register customer, 50 welcome points"],
    ["POST", "/api/auth/login", "Login and receive token"],
    ["GET", "/api/auth/me", "Current user profile"],
    ["PATCH", "/api/auth/me", "Update profile"],
    ["POST", "/api/auth/password", "Change password"],
    ["GET", "/api/loyalty", "Points, tier and ledger"],
    ["GET", "/api/wishlist", "Saved products"],
    ["POST", "/api/wishlist", "Add wishlist product"],
    ["DELETE", "/api/wishlist/{id}", "Remove wishlist product"],
    ["POST", "/api/orders", "Place order"],
    ["GET", "/api/orders", "My orders, or all orders for staff"],
    ["GET", "/api/orders/track/{code}", "Public order tracking"],
    ["POST", "/api/orders/{code}/cancel", "Cancel order"],
    ["PATCH", "/api/orders/{code}/status", "Kitchen advances order status"],
    ["POST", "/api/payments/create", "Create sandbox or Razorpay payment"],
    ["POST", "/api/payments/verify", "Verify payment and mark paid"],
    ["GET", "/api/reservations/availability", "Seat availability by outlet and date"],
    ["POST", "/api/reservations", "Book a table"],
    ["GET", "/api/reservations", "My reservations"],
    ["POST", "/api/reservations/{code}/cancel", "Cancel reservation"],
    ["GET", "/api/reviews", "Reviews with average rating"],
    ["POST", "/api/reviews", "Publish review"],
    ["GET", "/api/blog", "Blog stories"],
    ["GET", "/api/blog/{slug}", "Blog story detail"],
    ["POST", "/api/contact", "Contact message"],
    ["POST", "/api/careers/apply", "Career application"],
    ["POST", "/api/franchise/enquiry", "Franchise enquiry"],
    ["GET", "/api/events/history", "Recent real-time events"],
    ["GET", "/api/admin/dashboard", "Revenue, orders, stock and KPIs"],
    ["GET", "/api/admin/inventory", "Inventory lowest stock first"],
    ["PATCH", "/api/admin/inventory/{id}", "Adjust stock"],
    ["GET", "/api/admin/products", "Admin product list"],
    ["PATCH", "/api/admin/products/{id}", "Toggle availability or edit product"],
    ["GET", "/api/admin/customers", "Customers with spend and points"],
    ["GET", "/api/admin/notifications", "Admin notifications"],
    ["POST", "/api/admin/notifications/read", "Mark notifications read"],
    ["GET", "/api/admin/messages", "Contact, career and franchise messages"],
    ["GET", "/api/admin/orders", "Admin order list"],
    ["GET", "/api/admin/reservations", "Admin reservation list"],
    ["GET", "/api/admin/reviews", "Admin review list"],
    ["GET", "/api/admin/blog", "Admin blog list"],
    ["GET", "/api/admin/coupons", "Admin coupon list"],
    ["GET", "/api/admin/payments", "Payment records"],
    ["GET", "/api/admin/audit", "Audit event trail"],
    ["GET", "/api/admin/settings", "Admin settings"],
    ["PATCH", "/api/admin/settings", "Update announcement and delivery rules"],
    ["POST", "/api/admin/coupons", "Create coupon"],
    ["POST", "/api/admin/products", "Create product"],
    ["POST", "/api/admin/blog", "Create blog post"],
    ["GET", "/api/menu/featured", "Bestseller products"],
    ["GET", "/api/offers", "Offers and coupons"],
    ["GET", "/api/orders/{code}/invoice", "Invoice data for an order"],
    ["GET", "/api/orders/{code}/invoice.pdf", "Download invoice PDF"],
    ["POST", "/api/admin/credit-memos", "Admin: issue credit memo"],
    ["GET", "/api/credit-memos", "My credit memos (admin: all)"],
    ["GET", "/api/credit-memos/{code}.pdf", "Download credit memo PDF"],
    ["GET", "/api/menu.pdf", "Download full menu PDF (448 dishes)"],
    ["GET", "/api/locations.pdf", "Download 40 locations PDF"],
    ["GET", "/api/admin/report.pdf", "Admin: download report PDF"],
    ["GET", "/api/ai/features", "AI 50 startup features catalogue"],
    ["GET", "/api/ai/features/{feature_id}", "One AI feature detail"],
    ["POST", "/api/ai/recommend", "AI dish recommendation"],
    ["POST", "/api/ai/combo", "AI combo builder by budget and people"],
    ["POST", "/api/ai/forecast", "AI demand, prep and staff forecast"],
    ["POST", "/api/ai/pricing", "AI dynamic pricing guardrail"],
    ["POST", "/api/ai/sentiment", "AI review sentiment miner"],
    ["POST", "/api/ai/chat", "AI chat concierge"],
    ["POST", "/api/ai/inventory", "AI stockout and reorder predictor"],
    ["POST", "/api/ai/churn", "AI churn, winback and LTV predictor"],
    ["GET", "/api/ai/ceo-brief", "AI CEO daily brief"]
  ].map(([method, path, summary]) => ({ method, path, summary }));

  /* ---------- local router ---------- */
  async function localCall(method, rawPath, body) {
    await new Promise(r => setTimeout(r, 55));
    const url = new URL(rawPath, "http://local");
    const path = url.pathname;
    const q = url.searchParams;
    const user = currentUser();
    let result;

    const productList = () => {
      let items = DB.products.slice();
      if (q.get("category")) items = items.filter(p => p.category === q.get("category"));
      if (q.get("search")) {
        const s = q.get("search").toLowerCase();
        items = items.filter(p => (p.name + " " + p.description + " " + p.category).toLowerCase().includes(s));
      }
      if (q.get("veg")) items = items.filter(p => p.veg);
      if (q.get("bestseller")) items = items.filter(p => p.bestseller);
      if (q.get("min_spice")) items = items.filter(p => p.spice >= Number(q.get("min_spice")));
      const sort = q.get("sort");
      if (sort === "price_asc") items.sort((a, b) => a.price - b.price);
      else if (sort === "price_desc") items.sort((a, b) => b.price - a.price);
      else if (sort === "rating") items.sort((a, b) => b.rating - a.rating);
      else if (sort === "name") items.sort((a, b) => a.name.localeCompare(b.name));
      else items.sort((a, b) => (b.bestseller - a.bestseller) || (b.rating - a.rating));
      const pageSize = Math.min(500, Number(q.get("page_size") || 100));
      const page = Math.max(1, Number(q.get("page") || 1));
      return { items: items.slice((page - 1) * pageSize, page * pageSize),
               total: items.length, page, page_size: pageSize };
    };

    if (method === "GET" && path === "/api/ai/features") {
      let items = AI_FEATURES.slice();
      if (q.get("category")) items = items.filter(f => f.category === q.get("category"));
      if (q.get("priority")) items = items.filter(f => f.priority === q.get("priority"));
      if (q.get("search")) {
        const s = q.get("search").toLowerCase();
        items = items.filter(f => (f.name + f.category + f.problem).toLowerCase().includes(s));
      }
      const categories = {};
      AI_FEATURES.forEach(f => categories[f.category] = (categories[f.category] || 0) + 1);
      result = {total: items.length, all_total: AI_FEATURES.length, categories, items};
    } else if (method === "GET" && path.match(/^\/api\/ai\/features\/AI\d+$/i)) {
      const id = path.split("/").pop().toUpperCase();
      const item = AI_FEATURES.find(f => f.id === id);
      if (!item) throw new Error("AI feature not found");
      result = {item};
    } else if (method === "POST" && path === "/api/ai/recommend") {
      result = aiRecommend(body);
    } else if (method === "POST" && path === "/api/ai/combo") {
      result = aiCombo(body);
    } else if (method === "POST" && path === "/api/ai/forecast") {
      result = aiForecast(body);
    } else if (method === "POST" && path === "/api/ai/pricing") {
      result = aiPricing(body);
    } else if (method === "POST" && path === "/api/ai/sentiment") {
      result = aiSentiment(body);
    } else if (method === "POST" && path === "/api/ai/chat") {
      result = aiChat(body);
    } else if (method === "POST" && path === "/api/ai/inventory") {
      result = aiInventory(body);
    } else if (method === "POST" && path === "/api/ai/churn") {
      result = aiChurn(body);
    } else if (method === "GET" && path === "/api/ai/ceo-brief") {
      result = aiCeoBrief();
    } else if (method === "GET" && path === "/api/health") {
      result = { status: "ok", version: "ai-startup-1.0",
        database: API_BASE ? "remote backend" : "browser localStorage demo",
        uptime_seconds: Math.floor((Date.now() - START) / 1000),
        products: DB.products.length, outlets: DB.outlets.length,
        credit_memos: (DB.credit_memos || []).length,
        orders: DB.orders.length, live_connections: 1 };
    } else if (method === "GET" && path === "/api/docs") {
      result = { endpoints: ENDPOINTS, count: ENDPOINTS.length };
    } else if (method === "GET" && path === "/api/openapi.json") {
      const paths = {};
      ENDPOINTS.forEach(e => {
        paths[e.path] = paths[e.path] || {};
        paths[e.path][e.method.toLowerCase()] = { summary: e.summary };
      });
      result = { openapi: "3.0.0",
        info: { title: "Cluck & Crust API", version: "streamlit-web-1.0" }, paths };
    } else if (method === "GET" && (path === "/api/settings" || path === "/api/admin/settings")) {
      if (path.includes("admin")) requireStaff();
      result = { settings: clone(DB.settings) };
    } else if (method === "GET" && (path === "/api/coupons" || path === "/api/offers")) {
      result = { items: DB.coupons.filter(c => c.active) };
    } else if (method === "GET" && path === "/api/outlets") {
      result = { items: DB.outlets, slots: SLOTS };
    } else if (method === "GET" && path === "/api/menu/categories") {
      result = { items: DB.categories.map(c => ({
        ...c, count: DB.products.filter(p => p.category === c.slug).length })) };
    } else if (method === "GET" && (path === "/api/menu/products" || path === "/api/menu/featured")) {
      if (path.endsWith("featured")) q.set("bestseller", "1");
      result = productList();
    } else if (method === "GET" && path.match(/^\/api\/menu\/products\/\d+$/)) {
      const id = Number(path.split("/").pop());
      const product = DB.products.find(p => p.id === id);
      if (!product) throw new Error("Product not found");
      result = { product,
        related: DB.products.filter(p => p.category === product.category && p.id !== id).slice(0, 4),
        reviews: DB.reviews.filter(r => r.product_id === id).slice(0, 5) };
    } else if (method === "POST" && path === "/api/cart/quote") {
      result = quote(body.items, body.coupon || "", body.points || 0,
                     body.fulfilment || "delivery", user);
    } else if (method === "POST" && path === "/api/auth/register") {
      const email = String(body.email || "").trim().toLowerCase();
      if (!body.name || !email || String(body.password || "").length < 6) {
        throw new Error("Name, email and 6+ character password required");
      }
      if (DB.users.some(u => u.email === email)) throw new Error("Email already registered. Please login.");
      const newUser = { id: DB.counters.user++, name: body.name, email,
        phone: body.phone || "", password: body.password, role: "customer",
        loyalty_points: 50, created_at: nowISO() };
      DB.users.push(newUser);
      DB.loyalty_ledger.unshift({ id: DB.counters.ledger++, user_id: newUser.id,
        points: 50, reason: "Welcome bonus", order_code: "", created_at: nowISO() });
      result = { token: "local." + newUser.id + "." + uid(""), user: publicUser(newUser) };
    } else if (method === "POST" && path === "/api/auth/login") {
      const email = String(body.email || "").trim().toLowerCase();
      const found = DB.users.find(u => u.email === email && u.password === body.password);
      if (!found) throw new Error("Invalid email or password");
      result = { token: "local." + found.id + "." + uid(""), user: publicUser(found) };
    } else if (method === "GET" && path === "/api/auth/me") {
      result = { user: publicUser(requireUser()) };
    } else if (method === "PATCH" && path === "/api/auth/me") {
      const u = requireUser();
      ["name", "phone"].forEach(k => { if (body[k]) u[k] = body[k]; });
      result = { user: publicUser(u) };
    } else if (method === "POST" && path === "/api/auth/password") {
      const u = requireUser();
      if (u.password !== body.current_password) throw new Error("Current password is wrong");
      if (String(body.new_password || "").length < 6) throw new Error("New password needs 6+ characters");
      u.password = body.new_password;
      result = { ok: true, message: "Password updated" };
    } else if (method === "GET" && path === "/api/loyalty") {
      const u = requireUser();
      result = { points: u.loyalty_points, tier: tier(u.loyalty_points),
        rupee_value: u.loyalty_points,
        ledger: DB.loyalty_ledger.filter(l => l.user_id === u.id) };
    } else if (method === "GET" && path === "/api/wishlist") {
      const u = requireUser();
      const ids = DB.wishlist[String(u.id)] || [];
      result = { items: DB.products.filter(p => ids.includes(p.id)) };
    } else if (method === "POST" && path === "/api/wishlist") {
      const u = requireUser();
      const key = String(u.id);
      DB.wishlist[key] = DB.wishlist[key] || [];
      if (!DB.wishlist[key].includes(body.product_id)) DB.wishlist[key].push(body.product_id);
      result = { ok: true, items: DB.wishlist[key] };
    } else if (method === "DELETE" && path.match(/^\/api\/wishlist\/\d+$/)) {
      const u = requireUser();
      const id = Number(path.split("/").pop());
      const key = String(u.id);
      DB.wishlist[key] = (DB.wishlist[key] || []).filter(x => x !== id);
      result = { ok: true, items: DB.wishlist[key] };
    } else if (method === "POST" && path === "/api/orders") {
      if (!body.customer_name || !body.phone) throw new Error("Name and mobile are required");
      if ((body.fulfilment || "delivery") === "delivery" && !body.address) {
        throw new Error("Delivery address is required");
      }
      const priced = quote(body.items, body.coupon || "", body.points || 0,
                           body.fulfilment || "delivery", user);
      const order = {
        id: DB.counters.order++, code: "CC-2027-" + uid("").slice(0, 6),
        user_id: user ? user.id : null, customer_name: body.customer_name,
        phone: body.phone, email: body.email || (user ? user.email : ""),
        fulfilment: body.fulfilment || "delivery", outlet: body.outlet || "Koramangala",
        address: body.address || "", notes: body.notes || "",
        items: priced.items, subtotal: priced.subtotal, discount: priced.discount,
        points_redeemed: priced.points_redeemed, gst: priced.gst,
        delivery_fee: priced.delivery_fee, total: priced.total, coupon: priced.coupon,
        payment_method: body.payment_method || "cod", payment_status: "pending",
        status: "confirmed", eta_minutes: body.fulfilment === "pickup" ? 20 : 35,
        rider: "", points_to_earn: priced.points_to_earn, created_at: nowISO()
      };
      priced.items.forEach(line => {
        const p = DB.products.find(x => x.id === line.product_id);
        if (p) p.stock = Math.max(0, p.stock - line.qty);
      });
      if (priced.coupon) {
        const c = DB.coupons.find(x => x.code === priced.coupon);
        if (c) c.used_count += 1;
      }
      if (user) {
        user.loyalty_points = Math.max(0,
          user.loyalty_points - priced.points_redeemed + priced.points_to_earn);
        if (priced.points_redeemed) DB.loyalty_ledger.unshift({
          id: DB.counters.ledger++, user_id: user.id, points: -priced.points_redeemed,
          reason: "Redeemed at checkout", order_code: order.code, created_at: nowISO() });
        DB.loyalty_ledger.unshift({
          id: DB.counters.ledger++, user_id: user.id, points: priced.points_to_earn,
          reason: "Order reward", order_code: order.code, created_at: nowISO() });
      }
      DB.orders.unshift(order);
      notify("New order " + order.code,
             order.customer_name + " · Rs." + order.total + " · " + order.outlet);
      saveDB(DB);
      emit("order.created", { code: order.code, total: order.total });
      result = { order: orderView(order) };
    } else if (method === "GET" && (path === "/api/orders" || path === "/api/admin/orders")) {
      let items;
      if (path.includes("admin") || (user && ["admin", "kitchen"].includes(user.role))) {
        requireStaff(); items = DB.orders.slice();
      } else {
        const u = requireUser();
        items = DB.orders.filter(o => o.user_id === u.id || o.email === u.email);
      }
      const pageSize = Math.min(500, Number(q.get("page_size") || 30));
      result = { items: items.slice(0, pageSize).map(orderView), total: items.length };
    } else if (method === "GET" && path.startsWith("/api/orders/track/")) {
      const code = decodeURIComponent(path.split("/").pop()).toUpperCase();
      const order = DB.orders.find(o => o.code === code);
      if (!order) throw new Error("Order not found. Check the code.");
      result = { order: orderView(order) };
    } else if (method === "POST" && path.match(/^\/api\/orders\/[^/]+\/cancel$/)) {
      const code = decodeURIComponent(path.split("/")[3]);
      const order = DB.orders.find(o => o.code === code);
      if (!order) throw new Error("Order not found");
      if (!["confirmed", "preparing"].includes(order.status)) {
        throw new Error("Order can no longer be cancelled online");
      }
      order.status = "cancelled";
      if (order.payment_status === "paid") order.payment_status = "refund_pending";
      order.items.forEach(line => {
        const p = DB.products.find(x => x.id === line.product_id);
        if (p) p.stock += line.qty;
      });
      notify("Order cancelled " + code, order.customer_name);
      saveDB(DB); emit("order.status", { code, status: "cancelled" });
      result = { ok: true, order: orderView(order) };
    } else if (method === "PATCH" && path.match(/^\/api\/orders\/[^/]+\/status$/)) {
      requireStaff();
      const code = decodeURIComponent(path.split("/")[3]);
      const order = DB.orders.find(o => o.code === code);
      if (!order) throw new Error("Order not found");
      if (![...STAGES, "cancelled"].includes(body.status)) throw new Error("Invalid status");
      order.status = body.status;
      order.eta_minutes = body.status === "delivered" ? 0 :
        body.status === "picked_up" ? 12 : body.status === "ready" ? 18 : 30;
      if (body.status === "picked_up") order.rider = "Ravi Kumar";
      if (body.status === "delivered" && order.payment_method === "cod") {
        order.payment_status = "paid";
      }
      notify("Order " + code + " " + body.status.replace("_", " "), order.customer_name);
      saveDB(DB); emit("order.status", { code, status: body.status });
      result = { ok: true, order: orderView(order) };
    } else if (method === "POST" && path === "/api/payments/create") {
      const order = DB.orders.find(o => o.code === body.order_code);
      if (!order) throw new Error("Order not found");
      const payment = { id: DB.counters.payment++, order_code: order.code,
        method: body.method || order.payment_method, amount: Math.round(order.total * 100),
        currency: "INR", provider: "razorpay_sandbox",
        provider_order_id: "order_sandbox_" + uid("").toLowerCase(),
        provider_payment_id: "", status: "created", created_at: nowISO() };
      DB.payments.unshift(payment);
      result = { ...payment, key_id: "rzp_test_streamlit_demo" };
    } else if (method === "POST" && path === "/api/payments/verify") {
      const order = DB.orders.find(o => o.code === body.order_code);
      if (!order) throw new Error("Order not found");
      order.payment_status = "paid";
      const payment = DB.payments.find(p => p.provider_order_id === body.provider_order_id);
      if (payment) {
        payment.status = "paid";
        payment.provider_payment_id = body.provider_payment_id || ("pay_sandbox_" + Date.now());
      }
      notify("Payment received " + order.code, "Rs." + order.total);
      saveDB(DB); emit("payment.paid", { code: order.code, total: order.total });
      result = { ok: true, order: orderView(order) };
    } else if (method === "GET" && path === "/api/reservations/availability") {
      const outlet = q.get("outlet") || "Koramangala";
      const date = q.get("date") || todayStr();
      result = { outlet, date, slots: SLOTS.map(time => {
        const booked = DB.reservations
          .filter(r => r.outlet === outlet && r.date === date && r.time === time && r.status === "confirmed")
          .reduce((a, r) => a + Number(r.guests || 0), 0);
        return { time, capacity: 40, booked, seats_left: Math.max(0, 40 - booked) };
      }) };
    } else if (method === "POST" && path === "/api/reservations") {
      if (!body.name || !body.phone || !body.date || !body.time) {
        throw new Error("Name, mobile, date and time are required");
      }
      const guests = Math.max(1, Math.min(30, Number(body.guests || 2)));
      const booked = DB.reservations
        .filter(r => r.outlet === body.outlet && r.date === body.date &&
                     r.time === body.time && r.status === "confirmed")
        .reduce((a, r) => a + Number(r.guests || 0), 0);
      if (booked + guests > 40) throw new Error("Only " + Math.max(0, 40 - booked) + " seats left at this slot");
      const reservation = { id: DB.counters.reservation++, code: "RSV-" + uid("").slice(0, 6),
        user_id: user ? user.id : null, name: body.name, phone: body.phone,
        outlet: body.outlet || "Koramangala", date: body.date, time: body.time,
        guests, notes: body.notes || "", status: "confirmed", created_at: nowISO() };
      DB.reservations.unshift(reservation);
      notify("Reservation " + reservation.code,
             guests + " guests · " + reservation.outlet + " · " + reservation.date + " " + reservation.time);
      saveDB(DB); emit("reservation.created", { code: reservation.code });
      result = { reservation };
    } else if (method === "GET" && (path === "/api/reservations" || path === "/api/admin/reservations")) {
      let items;
      if (path.includes("admin")) { requireStaff(); items = DB.reservations.slice(); }
      else {
        const u = requireUser();
        items = DB.reservations.filter(r => r.user_id === u.id);
      }
      result = { items, total: items.length };
    } else if (method === "POST" && path.match(/^\/api\/reservations\/[^/]+\/cancel$/)) {
      const code = decodeURIComponent(path.split("/")[3]);
      const reservation = DB.reservations.find(r => r.code === code);
      if (!reservation) throw new Error("Reservation not found");
      reservation.status = "cancelled";
      saveDB(DB); emit("reservation.status", { code, status: "cancelled" });
      result = { ok: true, reservation };
    } else if (method === "GET" && (path === "/api/reviews" || path === "/api/admin/reviews")) {
      if (path.includes("admin")) requireStaff();
      const items = DB.reviews.slice();
      const average = items.length
        ? Math.round(items.reduce((a, r) => a + r.rating, 0) / items.length * 10) / 10 : 0;
      result = { items, average, count: items.length };
    } else if (method === "POST" && path === "/api/reviews") {
      if (!body.name || !body.body) throw new Error("Name and review are required");
      const review = { id: DB.counters.review++, name: body.name,
        rating: Math.max(1, Math.min(5, Number(body.rating || 5))),
        title: body.title || "Great crunch", body: body.body,
        product_id: body.product_id || null, created_at: nowISO() };
      DB.reviews.unshift(review);
      notify("New review", review.name + " · " + review.rating + " stars");
      saveDB(DB); emit("review.created", { id: review.id });
      result = { ok: true, review };
    } else if (method === "GET" && (path === "/api/blog" || path === "/api/admin/blog")) {
      if (path.includes("admin")) requireStaff();
      result = { items: DB.blog };
    } else if (method === "GET" && path.startsWith("/api/blog/")) {
      const slug = decodeURIComponent(path.split("/").pop());
      const post = DB.blog.find(b => b.slug === slug);
      if (!post) throw new Error("Story not found");
      result = { post };
    } else if (method === "POST" &&
               ["/api/contact", "/api/careers/apply", "/api/franchise/enquiry"].includes(path)) {
      const kind = path.includes("careers") ? "career" :
                   path.includes("franchise") ? "franchise" : "contact";
      const message = { id: DB.counters.message++, kind, name: body.name || "",
        email: body.email || "", phone: body.phone || "", subject: body.subject || "",
        body: body.body || "", status: "new", created_at: nowISO() };
      DB.messages.unshift(message);
      notify("New " + kind + " message", message.name + " · " + message.subject);
      saveDB(DB); emit("message.created", { id: message.id, kind });
      result = { ok: true, id: message.id,
        message: kind === "career" ? "Application received. We reply within 3 working days." :
                 kind === "franchise" ? "Franchise enquiry received. Our team will call you." :
                 "Message received. We reply within one working day." };
    } else if (method === "GET" && path === "/api/events/history") {
      result = { items: DB.events.slice(-40) };
    } else if (method === "GET" && path === "/api/admin/dashboard") {
      requireStaff();
      const valid = DB.orders.filter(o => o.status !== "cancelled");
      const revenue = valid.reduce((a, o) => a + o.total, 0);
      const revenueToday = valid
        .filter(o => String(o.created_at).slice(0, 10) === todayStr())
        .reduce((a, o) => a + o.total, 0);
      const byDay = {};
      for (let i = 6; i >= 0; i--) byDay[todayStr(-i)] = 0;
      valid.forEach(o => {
        const day = String(o.created_at).slice(0, 10);
        if (day in byDay) byDay[day] += o.total;
      });
      const top = {};
      valid.forEach(o => o.items.forEach(i => { top[i.name] = (top[i.name] || 0) + i.qty; }));
      result = {
        revenue: round2(revenue), revenue_today: round2(revenueToday),
        orders: DB.orders.length,
        pending_orders: DB.orders.filter(o => ["confirmed", "preparing", "ready"].includes(o.status)).length,
        avg_order_value: valid.length ? round2(revenue / valid.length) : 0,
        customers: DB.users.filter(u => u.role === "customer").length,
        reservations: DB.reservations.filter(r => r.status === "confirmed").length,
        live_connections: 1, products: DB.products.length,
        outlets: DB.outlets.length, credit_memos: (DB.credit_memos || []).length,
        revenue_by_day: Object.entries(byDay).map(([day, rev]) => ({ day, revenue: round2(rev) })),
        top_products: Object.entries(top).map(([name, qty]) => ({ name, qty }))
          .sort((a, b) => b.qty - a.qty).slice(0, 6),
        low_stock: DB.products.filter(p => p.stock <= 25)
          .sort((a, b) => a.stock - b.stock).slice(0, 8)
      };
    } else if (method === "GET" && (path === "/api/admin/inventory" || path === "/api/admin/products")) {
      requireStaff();
      result = { items: DB.products.slice().sort((a, b) => a.stock - b.stock) };
    } else if (method === "PATCH" && path.match(/^\/api\/admin\/inventory\/\d+$/)) {
      requireStaff();
      const id = Number(path.split("/").pop());
      const product = DB.products.find(p => p.id === id);
      if (!product) throw new Error("Product not found");
      product.stock = Math.max(0, product.stock + Number(body.delta || 0));
      saveDB(DB); emit("inventory.updated", { product: product.name, stock: product.stock });
      result = { ok: true, product };
    } else if (method === "PATCH" && path.match(/^\/api\/admin\/products\/\d+$/)) {
      requireStaff();
      const id = Number(path.split("/").pop());
      const product = DB.products.find(p => p.id === id);
      if (!product) throw new Error("Product not found");
      ["available", "price", "mrp", "stock", "name", "description"].forEach(k => {
        if (body[k] !== undefined) product[k] = body[k];
      });
      saveDB(DB); emit("menu.updated", { id });
      result = { ok: true, product };
    } else if (method === "POST" && path === "/api/admin/products") {
      requireStaff();
      const product = { id: Math.max(0, ...DB.products.map(p => p.id)) + 1,
        name: body.name || "New Product", category: body.category || "specials",
        price: Number(body.price || 199), mrp: Number(body.mrp || 249),
        spice: Number(body.spice || 1), veg: body.veg ? 1 : 0,
        bestseller: body.bestseller ? 1 : 0, image: body.image || "fried-chicken.jpg",
        description: body.description || "", rating: 4.5,
        stock: Number(body.stock || 50), available: 1 };
      DB.products.push(product);
      saveDB(DB); emit("menu.updated", { id: product.id });
      result = { ok: true, product };
    } else if (method === "GET" && path === "/api/admin/customers") {
      requireStaff();
      result = { items: DB.users.map(u => {
        const mine = DB.orders.filter(o => o.user_id === u.id || o.email === u.email);
        return { id: u.id, name: u.name, email: u.email, role: u.role,
          orders: mine.length,
          spent: round2(mine.filter(o => o.status !== "cancelled")
            .reduce((a, o) => a + o.total, 0)),
          loyalty_points: u.loyalty_points };
      }) };
    } else if (method === "GET" && path === "/api/admin/notifications") {
      requireStaff();
      result = { items: DB.notifications,
                 unread: DB.notifications.filter(n => !n.read).length };
    } else if (method === "POST" && path === "/api/admin/notifications/read") {
      requireStaff();
      DB.notifications.forEach(n => { n.read = 1; });
      result = { ok: true, unread: 0 };
    } else if (method === "GET" && path === "/api/admin/messages") {
      requireStaff();
      result = { items: DB.messages };
    } else if (method === "GET" && path === "/api/admin/coupons") {
      requireStaff();
      result = { items: DB.coupons };
    } else if (method === "POST" && path === "/api/admin/coupons") {
      requireStaff();
      const coupon = { id: Math.max(0, ...DB.coupons.map(c => c.id)) + 1,
        code: String(body.code || uid("SAVE")).toUpperCase(),
        kind: body.kind || "percent", value: Number(body.value || 10),
        max_discount: Number(body.max_discount || 150),
        min_order: Number(body.min_order || 299),
        description: body.description || "Special offer", active: 1, used_count: 0 };
      DB.coupons.push(coupon);
      result = { ok: true, coupon };
    } else if (method === "POST" && path === "/api/admin/blog") {
      requireStaff();
      const post = { id: Math.max(0, ...DB.blog.map(b => b.id)) + 1,
        title: body.title || "New Story", excerpt: body.excerpt || "",
        slug: body.slug || uid("story-").toLowerCase(), body: body.body || "" };
      DB.blog.unshift(post);
      result = { ok: true, post };
    } else if (method === "GET" && path === "/api/admin/payments") {
      requireStaff();
      result = { items: DB.payments };
    } else if (method === "GET" && path === "/api/admin/audit") {
      requireStaff();
      result = { items: DB.events.slice().reverse() };
    } else if (method === "PATCH" && path === "/api/admin/settings") {
      requireStaff();
      if (body.announcement !== undefined) DB.settings.announcement = body.announcement;
      if (body.delivery_fee !== undefined) DB.settings.delivery_fee = Number(body.delivery_fee);
      if (body.free_delivery_above !== undefined) {
        DB.settings.free_delivery_above = Number(body.free_delivery_above);
      }
      saveDB(DB); emit("settings.updated", {});
      result = { ok: true, settings: clone(DB.settings) };
    } else if (method === "GET" && path.match(/^\/api\/orders\/[^/]+\/invoice$/)) {
      const code = decodeURIComponent(path.split("/")[3]).toUpperCase();
      const order = DB.orders.find(o => o.code === code);
      if (!order) throw new Error("Order not found");
      result = { invoice: invoiceData(order) };
    } else if (method === "POST" && path === "/api/admin/credit-memos") {
      const admin = requireStaff();
      if (admin.role !== "admin") throw new Error("Admin login required");
      const order = DB.orders.find(o => o.code === String(body.order_code || "").toUpperCase());
      if (!order) throw new Error("Order not found");
      const amount = round2(body.amount);
      if (!(amount > 0)) throw new Error("Credit memo amount must be above zero");
      const issued = (DB.credit_memos || [])
        .filter(m => m.order_code === order.code && m.status === "issued")
        .reduce((a, m) => a + Number(m.amount || 0), 0);
      if (amount > order.total - issued + 0.001)
        throw new Error("Only " + moneyRs(order.total - issued) + " remains creditable on this order");
      const memo = { id: DB.counters.credit_memo++, code: "CM-" + uid("").slice(0, 8),
        order_code: order.code, user_id: order.user_id,
        customer_name: order.customer_name, email: order.email, phone: order.phone,
        amount, reason: body.reason || "Goodwill / refund adjustment",
        status: "issued", issued_by: admin.email, created_at: nowISO() };
      DB.credit_memos.unshift(memo);
      notify("Credit memo " + memo.code, moneyRs(amount) + " against " + order.code);
      saveDB(DB); emit("credit_memo.created", { code: memo.code, order_code: order.code });
      result = { credit_memo: memo };
    } else if (method === "GET" && (path === "/api/credit-memos" || path === "/api/admin/credit-memos")) {
      const u = requireUser();
      const items = ["admin", "kitchen"].includes(u.role)
        ? (DB.credit_memos || []).slice()
        : (DB.credit_memos || []).filter(m => canAccessMemo(u, m));
      result = { items, total: items.length };
    } else if (method === "GET" && path.match(/^\/api\/credit-memos\/[^/]+$/) && !path.endsWith(".pdf")) {
      const u = requireUser();
      const code = decodeURIComponent(path.split("/").pop()).toUpperCase();
      const memo = (DB.credit_memos || []).find(m => m.code === code);
      if (!memo) throw new Error("Credit memo not found");
      if (!canAccessMemo(u, memo)) throw new Error("Not your credit memo");
      result = { credit_memo: memo };
    } else {
      throw new Error("Endpoint not available in Streamlit local mode: " + method + " " + path);
    }

    if (method !== "GET") saveDB(DB);
    return clone(result);
  }

  /* ---------- public API object: same shape as frontend/js/api.js ---------- */
  const API = {
    token: store.get("cc_token") || "",
    user: (() => { try { return JSON.parse(store.get("cc_user") || "null"); } catch(e){ return null; } })(),
    async call(method, path, body) {
      if (API_BASE) {
        const res = await fetch(API_BASE + path, {
          method,
          headers: { "Content-Type": "application/json",
                     ...(this.token ? { Authorization: "Bearer " + this.token } : {}) },
          body: body ? JSON.stringify(body) : undefined
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error((data.error && data.error.message) || ("HTTP " + res.status));
        return data;
      }
      return localCall(method, path, body || {});
    },
    get(p) { return this.call("GET", p); },
    post(p, b) { return this.call("POST", p, b); },
    patch(p, b) { return this.call("PATCH", p, b); },
    del(p) { return this.call("DELETE", p); },
    async download(path, filename) {
      if (API_BASE) {
        const res = await fetch(API_BASE + path, {
          headers: {...(this.token ? {Authorization: "Bearer " + this.token} : {})}
        });
        if (!res.ok) {
          const data = await res.json().catch(() => ({}));
          throw new Error((data.error && data.error.message) || ("HTTP " + res.status));
        }
        return saveBlob(await res.blob(), filename || "download.pdf");
      }
      const subtitle = "Cluck & Crust, Bengaluru";
      let m;
      if ((m = path.match(/^\/api\/orders\/([^/]+)\/invoice\.pdf$/))) {
        const code = decodeURIComponent(m[1]).toUpperCase();
        const order = DB.orders.find(o => o.code === code);
        if (!order) throw new Error("Order not found");
        return saveBlob(makePdfBlob("CLUCK & CRUST", invoiceLines(invoiceData(order)), subtitle),
          filename || ("invoice-" + code + ".pdf"));
      }
      if ((m = path.match(/^\/api\/credit-memos\/([^/]+)\.pdf$/))) {
        const u = requireUser();
        const code = decodeURIComponent(m[1]).toUpperCase();
        const memo = (DB.credit_memos || []).find(x => x.code === code);
        if (!memo) throw new Error("Credit memo not found");
        if (!canAccessMemo(u, memo)) throw new Error("Not your credit memo");
        const lines = ["## CREDIT MEMO", "Credit Memo No: " + memo.code,
          "Against Invoice: INV-" + memo.order_code, "Order Code: " + memo.order_code,
          "Date: " + memo.created_at, "GSTIN: " + (DB.settings.gstin || ""), "--",
          "## Issued To", memo.customer_name,
          "Phone: " + memo.phone + "  Email: " + memo.email, "--",
          "Reason: " + memo.reason, "Status: " + memo.status,
          "Issued by: " + memo.issued_by, "--",
          "## Credit Amount: " + moneyRs(memo.amount), "",
          "This amount will be refunded to the original payment method or adjusted against a future order, as applicable.",
          "This is a computer-generated credit memo."];
        return saveBlob(makePdfBlob("CLUCK & CRUST", lines, subtitle),
          filename || ("credit-memo-" + code + ".pdf"));
      }
      if (path === "/api/menu.pdf") {
        const lines = ["## Full Menu (" + DB.products.length + " dishes)",
          "Prices in INR, GST extra as applicable."];
        DB.categories.forEach(cat => {
          const items = DB.products.filter(p => p.category === cat.slug)
            .sort((a, b) => a.name.localeCompare(b.name));
          if (!items.length) return;
          lines.push("", "## " + cat.name + " (" + items.length + ")");
          items.forEach(p => lines.push(p.name + " - " + moneyRs(p.price) +
            (p.veg ? " [VEG]" : "") + (p.bestseller ? " [BESTSELLER]" : "")));
        });
        return saveBlob(makePdfBlob("CLUCK & CRUST MENU", lines, subtitle),
          filename || "cluck-and-crust-menu.pdf");
      }
      if (path === "/api/locations.pdf") {
        const lines = ["## " + DB.outlets.length + " Bengaluru Locations", ""];
        DB.outlets.forEach(o => {
          lines.push("## " + o.name + " (" + (o.zone || "") + ")", o.address,
            "Landmark: " + (o.landmark || "") + "  Pincode: " + (o.pincode || ""),
            "Phone: " + o.phone + "  Hours: " + o.hours + "  Status: " + (o.status || "Open"),
            "Website: " + (o.website_url || ""), "Directions: " + (o.maps_url || ""), "");
        });
        return saveBlob(makePdfBlob("CLUCK & CRUST LOCATIONS", lines, subtitle),
          filename || "cluck-and-crust-locations.pdf");
      }
      if (path === "/api/admin/report.pdf") {
        requireStaff();
        const valid = DB.orders.filter(o => o.status !== "cancelled");
        const revenue = valid.reduce((a, o) => a + Number(o.total || 0), 0);
        const lines = ["## Admin Report", "Generated: " + nowISO(),
          "Products: " + DB.products.length, "Outlets: " + DB.outlets.length,
          "Orders: " + DB.orders.length, "Revenue: " + moneyRs(revenue),
          "Credit memos: " + (DB.credit_memos || []).length + " (" +
            moneyRs((DB.credit_memos || []).reduce((a, x) => a + Number(x.amount || 0), 0)) + ")",
          "", "## Recent Orders"];
        DB.orders.slice(0, 30).forEach(o => lines.push(o.code + " | " +
          o.customer_name + " | " + o.outlet + " | " + moneyRs(o.total) + " | " +
          o.status + " | " + o.payment_status));
        lines.push("", "## Credit Memos");
        (DB.credit_memos || []).slice(0, 30).forEach(x => lines.push(x.code +
          " | Order " + x.order_code + " | " + moneyRs(x.amount) + " | " + x.reason));
        return saveBlob(makePdfBlob("CLUCK & CRUST REPORT", lines, subtitle),
          filename || "cluck-and-crust-admin-report.pdf");
      }
      throw new Error("Download not available in Streamlit local mode: " + path);
    },
    setAuth(token, user) {
      this.token = token; this.user = user;
      store.set("cc_token", token);
      store.set("cc_user", JSON.stringify(user));
    },
    logout() {
      this.token = ""; this.user = null;
      store.remove("cc_token");
      store.remove("cc_user");
    }
  };
  window.API = API;

  window.connectRealtime = function (onEvent) {
    const dot = document.getElementById("liveDot");
    if (API_BASE) {
      const src = new EventSource(API_BASE + "/api/events");
      src.onopen = () => { if (dot) { dot.textContent = "● LIVE"; dot.classList.remove("off"); } };
      src.onerror = () => { if (dot) { dot.textContent = "● RECONNECTING"; dot.classList.add("off"); } };
      ["connected", "order.created", "order.status", "payment.paid", "reservation.created",
       "reservation.status", "review.created", "message.created", "inventory.low",
       "inventory.updated", "menu.updated", "settings.updated",
       "credit_memo.created"].forEach(name => {
        src.addEventListener(name, e => {
          try { onEvent(name, JSON.parse(e.data).data); } catch (_) {}
        });
      });
      return src;
    }
    listeners.push(onEvent);
    if (dot) { dot.textContent = "● LIVE"; dot.classList.remove("off"); }
    setTimeout(() => { try { onEvent("connected", { mode: "streamlit-local" }); } catch (e) {} }, 250);
    return { close() {
      const i = listeners.indexOf(onEvent);
      if (i >= 0) listeners.splice(i, 1);
    } };
  };

  window.CC_STREAMLIT = {
    mode: API_BASE ? "remote-backend" : "local-demo",
    reset() {
      store.remove(DB_KEY);
      location.reload();
    },
    db() { return clone(DB); }
  };
})();
