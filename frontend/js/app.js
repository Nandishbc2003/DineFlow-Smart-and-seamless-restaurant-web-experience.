/* CLUCK & CRUST frontend: hash-router SPA, all data from backend APIs.
   Audit fix: storage, boot, hash clicks and buttons must never die inside
   the Streamlit iframe. Every storage read/write has a memory fallback. */
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c =>
  ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const inr = n => "₹" + Number(n || 0).toLocaleString("en-IN", {maximumFractionDigits: 0});
const img = name => "/assets/img/" + name;
const memoryStore = {};
function storageBox(name){
  return {
    get(k){ try { return window[name].getItem(k); } catch(e){ return memoryStore[name+":"+k] || null; } },
    set(k,v){ memoryStore[name+":"+k] = String(v); try { window[name].setItem(k, v); } catch(e){} },
    remove(k){ delete memoryStore[name+":"+k]; try { window[name].removeItem(k); } catch(e){} }
  };
}
const safeStorage = storageBox("localStorage");
const safeSession = storageBox("sessionStorage");
function readJSON(key, fallback){
  try { const v = JSON.parse(safeStorage.get(key) || "null"); return v ?? fallback; }
  catch(e){ return fallback; }
}
let cart = readJSON("cc_cart", []); if (!Array.isArray(cart)) cart = [];
let wishlist = new Set(readJSON("cc_wishlist", []));
let SETTINGS = {}, CATEGORIES = [], PRODUCTS = [], COUPONS = [];

/* Emergency API fallback: if api.js/local_api.js ever fails to load, the
   catalogue still renders from the embedded seed instead of dead buttons. */
if (typeof API === "undefined") {
  const seed = window.CC_SEED || {};
  const seedProducts = (seed.products || []).map((p,i) => ({
    id:i+1,name:p[0],category:p[1],price:p[2],mrp:p[3],spice:p[4],veg:p[5],
    bestseller:p[6],image:p[7],description:p[8],rating:4.6,stock:50,available:1}));
  window.API = {
    token:"", user:null,
    async get(path){
      if (path.startsWith("/api/menu/categories")) return {items:(seed.categories||[]).map(([slug,name])=>({slug,name,count:seedProducts.filter(p=>p.category===slug).length}))};
      if (path.startsWith("/api/menu/products")) return {items:seedProducts,total:seedProducts.length};
      if (path.startsWith("/api/coupons")) return {items:(seed.coupons||[]).map((c,i)=>({id:i+1,code:c[0],kind:c[1],value:c[2],max_discount:c[3],min_order:c[4],description:c[5],used_count:0}))};
      if (path.startsWith("/api/settings")) return {settings:{announcement:"CRISPY20: 20% OFF on Rs.299+ | Free delivery above Rs.499",delivery_fee:49,free_delivery_above:499,gst_percent:5}};
      if (path.startsWith("/api/reviews")) return {items:[],average:4.8,count:0};
      if (path.startsWith("/api/blog")) return {items:[]};
      if (path.startsWith("/api/outlets")) return {items:(seed.outlets||[]).map((o,i)=>({id:i+1,name:o[0],address:o[1],phone:o[2],hours:o[3],area:o[4]||"",pincode:o[5]||"",zone:o[6]||"",landmark:o[7]||"",website_url:o[8]||"",maps_url:o[9]||"",status:o[10]||"Open"})),slots:["11:00","12:00","13:00","18:00","19:00","20:00"]};
      if (path.startsWith("/api/ai/features")) return {items:seed.ai_features||[],all_total:(seed.ai_features||[]).length,total:(seed.ai_features||[]).length};
      if (path.startsWith("/api/health")) return {status:"seed-fallback",version:"audit-fix",database:"embedded seed",uptime_seconds:0,products:seedProducts.length,orders:0,live_connections:1};
      if (path.startsWith("/api/docs")) return {endpoints:[],count:0};
      if (path.startsWith("/api/events/history")) return {items:[]};
      throw new Error("Backend adapter not loaded for " + path);
    },
    async post(){ throw new Error("Backend adapter not loaded. Refresh the app."); },
    async patch(){ throw new Error("Backend adapter not loaded. Refresh the app."); },
    async del(){ throw new Error("Backend adapter not loaded. Refresh the app."); },
    async download(){ throw new Error("Backend adapter not loaded. Refresh the app."); },
    setAuth(){}, logout(){ this.token=""; this.user=null; }
  };
}
if (typeof connectRealtime === "undefined") {
  window.connectRealtime = function(onEvent){
    const dot = document.getElementById("liveDot");
    if (dot) { dot.textContent = "● LOCAL"; dot.classList.remove("off"); }
    setTimeout(() => { try { onEvent("connected", {mode:"fallback"}); } catch(e){} }, 200);
    return { close(){} };
  };
}
function safeConfirm(message){
  try { return window.confirm(message); } catch(e){ return true; }
}
async function copyCoupon(code){
  try { await navigator.clipboard.writeText(code); }
  catch(e){
    const ta = document.createElement("textarea");
    ta.value = code; document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); } catch(_){}
    ta.remove();
  }
  toast("Copied " + code);
}

function toast(msg){
  const box = $("#toasts"); if (!box) return;
  const t = document.createElement("div"); t.className = "toast"; t.textContent = msg;
  box.appendChild(t); setTimeout(() => t.remove(), 4200);
}
function saveCart(){
  safeStorage.set("cc_cart", JSON.stringify(cart));
  const cc = $("#cartCount"); if (cc) cc.textContent = cart.reduce((a,i) => a + i.qty, 0);
}
function addToCart(p, qty=1, portion="regular", addons=[]){
  const key = p.id + "|" + portion + "|" + addons.sort().join(",");
  const found = cart.find(i => i.key === key);
  if (found) found.qty += qty;
  else cart.push({key, product_id: p.id, name: p.name, image: p.image,
                  price: p.price, qty, portion, addons});
  saveCart(); toast("🛒 " + p.name + " added to cart");
}
async function toggleWish(id){
  wishlist.has(id) ? wishlist.delete(id) : wishlist.add(id);
  safeStorage.set("cc_wishlist", JSON.stringify([...wishlist]));
  if (API.token) {
    try { wishlist.has(id) ? await API.post("/api/wishlist", {product_id:id})
                           : await API.del("/api/wishlist/" + id); } catch(e){}
  }
  route();
}

/* ---------- the 41 pages: 40 restaurant pages + AI Startup Lab ---------- */
const PAGES = [
 ["home","Home","fried-chicken.jpg"],["about","About Us","interior.jpg"],
 ["story","Our Story","chef.jpg"],["menu","Our Menu","combo.jpg"],
 ["best-sellers","Best Sellers","burger.jpg"],["fried","Fried Chicken","fried-chicken.jpg"],
 ["grilled","Grilled Chicken","grilled.jpg"],["burgers","Chicken Burgers","double-burger.jpg"],
 ["wings","Chicken Wings","wings.jpg"],["popcorn","Chicken Popcorn","popcorn.jpg"],
 ["buckets","Chicken Buckets","bucket.jpg"],["wraps","Chicken Wraps","wrap.jpg"],
 ["sandwiches","Chicken Sandwiches","sandwich.jpg"],["tenders","Chicken Tenders","tenders.jpg"],
 ["combos","Chicken Combos","combo.jpg"],["family","Family Meals","family.jpg"],
 ["kids","Kids Menu","kids.jpg"],["veg","Vegetarian Options","salad.jpg"],
 ["beverages","Beverages","milkshake.jpg"],["desserts","Desserts","brownie.jpg"],
 ["product","Product Details","burger.jpg"],["cart","Shopping Cart","combo.jpg"],
 ["checkout","Checkout","family.jpg"],["tracking","Order Tracking","skewers.jpg"],
 ["confirmation","Order Confirmation","customers.jpg"],["reservations","Online Reservations","interior.jpg"],
 ["locations","Find Our Locations","interior.jpg"],["gallery","Restaurant Gallery","customers.jpg"],
 ["offers","Offers & Discounts","bucket.jpg"],["loyalty","Loyalty & Rewards","honey-wings.jpg"],
 ["ingredients","Our Ingredients","ingredients.jpg"],["hygiene","Food Quality & Hygiene","chef.jpg"],
 ["careers","Careers","chef.jpg"],["franchise","Franchise Opportunities","interior.jpg"],
 ["contact","Contact Us","customers.jpg"],["faq","FAQ","fries.jpg"],
 ["reviews","Customer Reviews","customers.jpg"],["blog","Blog & Food Stories","biryani.jpg"],["ai-lab","AI Startup Lab","chef.jpg"],
 ["privacy","Privacy Policy","salad.jpg"],["terms","Terms & Conditions","grilled.jpg"]
];
const CATEGORY_PAGES = {fried:1,grilled:1,burgers:1,wings:1,popcorn:1,buckets:1,wraps:1,
  sandwiches:1,tenders:1,combos:1,family:1,kids:1,veg:1,beverages:1,desserts:1};

function pageHero(title, image, sub=""){
  return `<section class="page-hero"><img src="${img(image)}" alt="${esc(title)}">
    <div><p><a href="#/home">Home</a> / ${esc(title)}</p><h1>${esc(title)}</h1>
    ${sub ? `<p>${esc(sub)}</p>` : ""}</div></section>`;
}
function productCard(p){
  return `<article class="card">
    <a href="#/product/${p.id}"><img loading="lazy" src="${img(p.image)}" alt="${esc(p.name)}"></a>
    <div class="card-body">
      ${p.bestseller ? '<span class="tag red">BESTSELLER</span>' : ""}
      ${p.veg ? '<span class="tag green">VEG</span>' : ""}
      ${p.spice ? `<span class="tag">${"🌶".repeat(p.spice)}</span>` : ""}
      <h3><a href="#/product/${p.id}">${esc(p.name)}</a></h3>
      <p class="muted">${esc(p.description)}</p>
      <p>⭐ ${p.rating} · <span class="price">${inr(p.price)}</span>
         <span class="mrp">${inr(p.mrp)}</span></p>
      <div class="row spread">
        <button type="button" class="btn small" ${p.available ? "" : "disabled"}
          onclick="quickAdd(${p.id})">${p.available ? "Add +" : "Sold Out"}</button>
        <button type="button" class="icon-btn" onclick="toggleWish(${p.id})"
          title="Wishlist">${wishlist.has(p.id) ? "❤️" : "🤍"}</button>
      </div>
    </div></article>`;
}
function quickAdd(id){
  const p = PRODUCTS.find(x => x.id === id);
  if (p) addToCart(p);
}
function setBackendStatus(text, ok=true){
  const el = $("#backendStatus");
  if (el) { el.textContent = text; el.classList.toggle("off", !ok); }
  const dot = $("#liveDot");
  if (dot && ok) { dot.textContent = "● LIVE"; dot.classList.remove("off"); }
}
function catalogueFromSeed(){
  const seed = window.CC_SEED || {};
  PRODUCTS = (seed.products || []).map((p,i) => ({
    id:i+1,name:p[0],category:p[1],price:p[2],mrp:p[3],spice:p[4],veg:p[5],
    bestseller:p[6],image:p[7],description:p[8],rating:4.6,stock:50,available:1}));
  CATEGORIES = (seed.categories || []).map(([slug,name]) => ({
    slug,name,count:PRODUCTS.filter(p=>p.category===slug).length}));
  COUPONS = (seed.coupons || []).map((c,i) => ({
    id:i+1,code:c[0],kind:c[1],value:c[2],max_discount:c[3],
    min_order:c[4],description:c[5],used_count:0}));
  SETTINGS = {announcement:"CRISPY20: 20% OFF on Rs.299+ | Free delivery above Rs.499",
    delivery_fee:49,free_delivery_above:499,gst_percent:5};
  const ann = $("#announce"); if (ann) ann.textContent = SETTINGS.announcement;
}
async function loadCatalogue(){
  try {
    const [cats, prods, coupons, settings] = await Promise.all([
      API.get("/api/menu/categories"),
      API.get("/api/menu/products?page_size=500"),
      API.get("/api/coupons"), API.get("/api/settings")]);
    CATEGORIES = cats.items || []; PRODUCTS = prods.items || [];
    COUPONS = coupons.items || []; SETTINGS = settings.settings || {};
    if (!PRODUCTS.length) catalogueFromSeed();
    const ann = $("#announce");
    if (ann) ann.textContent = SETTINGS.announcement || "Welcome to Cluck & Crust";
    setBackendStatus(window.CC_API_BASE ? "● BACKEND ON" : "● LOCAL BACKEND ON", true);
    return true;
  } catch(e){
    catalogueFromSeed();
    setBackendStatus("● SEED MODE", false);
    throw e;
  }
}
/* ---------- views ---------- */
async function viewHome(){
  const best = PRODUCTS.filter(p => p.bestseller).slice(0, 8);
  const reviews = await API.get("/api/reviews").catch(() => ({items: []}));
  $("#app").innerHTML = `
  <section class="hero"><img src="${img("fried-chicken.jpg")}" alt="Signature crispy fried chicken">
    <div class="hero-copy"><span class="tag red">BENGALURU · 40 OUTLETS</span>
      <h1>Crispy Outside.<br><span>Juicy Inside.</span></h1>
      <p>12-hour brined, hand-breaded, pressure-fried. Live order tracking from fryer to door.</p>
      <div><a class="btn" href="#/menu">Order Now →</a>
           <a class="btn alt" href="#/offers">Today's Offers</a> <a class="btn alt" href="#/ai-lab">AI Startup Lab</a></div>
      <p>⭐ 4.8 rated · 🚀 35 min delivery · 🍗 448 items · 40 outlets · 50 AI features</p>
    </div></section>
  <div class="marquee"><div>${"CRISPY20 = 20% OFF ✦ FREE DELIVERY ₹499+ ✦ FAMILY BUCKETS ✦ PERI PERI ✦ ".repeat(4)}</div></div>
  <section class="section"><h2>Shop by <span>Craving</span></h2>
    <div class="grid">${CATEGORIES.slice(0,8).map(c => `
      <a class="card" href="#/${c.slug}"><div class="card-body">
      <h3>${esc(c.name)}</h3><p class="muted">${c.count} items →</p></div></a>`).join("")}</div></section>
  <section class="section"><h2>Best <span>Sellers</span></h2>
    <div class="grid">${best.map(productCard).join("")}</div></section>
  <section class="section two">
    <img src="${img("chef.jpg")}" alt="Chef at work" style="border-radius:20px;height:100%;object-fit:cover">
    <div><h2>Our <span>Story</span></h2>
      <p>Started in Koramangala with one pressure fryer and a stubborn belief:
      chicken should crackle. Today 40 Bengaluru outlets brine, bread and fry
      in small batches all day.</p>
      <p><b>12 hr</b> brine · <b>11</b> spices · <b>0</b> frozen shortcuts</p>
      <a class="btn" href="#/story">Read the Story</a></div></section>
  <section class="section"><h2>What Bengaluru <span>Says</span></h2>
    <div class="grid">${reviews.items.slice(0,3).map(r => `
      <div class="card"><div class="card-body"><p>${"⭐".repeat(r.rating)}</p>
      <h3>${esc(r.title)}</h3><p class="muted">${esc(r.body)}</p>
      <b>— ${esc(r.name)}</b></div></div>`).join("")}</div>
    <p><a class="btn alt" href="#/reviews">All Reviews</a></p></section>`;
}

async function viewMenu(presetCategory=""){
  $("#app").innerHTML = `${pageHero("Our Menu", "combo.jpg", "448 dishes. Search, filter and sort — prices come live from the backend.")}
  <section class="section">
    <div class="filters">
      <input id="fSearch" placeholder="🔍 Search peri peri, burger, biryani…">
      <select id="fCat"><option value="">All categories</option>
        ${CATEGORIES.map(c => `<option value="${c.slug}" ${c.slug===presetCategory?"selected":""}>${esc(c.name)}</option>`).join("")}</select>
      <select id="fSort"><option value="">Popular</option><option value="price_asc">Price: Low → High</option>
        <option value="price_desc">Price: High → Low</option><option value="rating">Top Rated</option>
        <option value="name">Name A–Z</option></select>
    </div>
    <div class="row">
      <button type="button" class="chip" id="fVeg">🟢 Veg only</button>
      <button type="button" class="chip" id="fBest">🔥 Bestsellers</button>
      <button type="button" class="chip" id="fSpicy">🌶🌶 Spicy</button>
    </div>
    <div class="row" style="margin-top:.8rem">
      <button type="button" class="btn small alt" onclick="downloadDocument('/api/menu.pdf','cluck-and-crust-menu.pdf')">⬇ Download Menu PDF (448 dishes)</button>
      <span class="muted" id="menuCount"></span>
    </div>
    <div class="grid" id="menuGrid" style="margin-top:1.2rem"></div>
  </section>`;
  const state = {veg:0, best:0, spicy:0};
  async function refresh(){
    if (!$("#fSearch") || !$("#menuGrid")) return;
    const q = new URLSearchParams({page_size:500});
    if ($("#fSearch").value) q.set("search", $("#fSearch").value);
    if ($("#fCat").value) q.set("category", $("#fCat").value);
    if ($("#fSort").value) q.set("sort", $("#fSort").value);
    if (state.veg) q.set("veg", 1);
    if (state.best) q.set("bestseller", 1);
    if (state.spicy) q.set("min_spice", 2);
    const data = await API.get("/api/menu/products?" + q);
    PRODUCTS = data.items.length ? PRODUCTS : PRODUCTS;
    data.items.forEach(p => { if (!PRODUCTS.find(x => x.id===p.id)) PRODUCTS.push(p); });
    const mc = $("#menuCount"); if (mc) mc.textContent = data.total + " dishes found";
    $("#menuGrid").innerHTML = data.items.length
      ? data.items.map(productCard).join("")
      : '<div class="empty">No matches. Try another craving 🍗</div>';
  }
  ["fSearch","fCat","fSort"].forEach(id => $("#"+id).addEventListener("input", refresh));
  [["fVeg","veg"],["fBest","best"],["fSpicy","spicy"]].forEach(([id,key]) =>
    $("#"+id).onclick = e => { state[key] = state[key] ? 0 : 1;
      e.target.classList.toggle("on", !!state[key]); refresh(); });
  refresh();
}

async function viewCategory(slug){
  const page = PAGES.find(p => p[0] === slug);
  const data = await API.get("/api/menu/products?category=" + slug + "&page_size=500");
  $("#app").innerHTML = `${pageHero(page[1], page[2], data.total + " items, made fresh through the day.")}
    <section class="section"><div class="grid">${data.items.map(productCard).join("")}</div>
    <p><a class="btn alt" href="#/menu">Full Menu →</a></p></section>`;
}

async function viewProduct(id){
  const {product:p, related, reviews} = await API.get("/api/menu/products/" + id);
  $("#app").innerHTML = `<section class="section two">
    <img src="${img(p.image)}" alt="${esc(p.name)}" style="border-radius:22px;width:100%">
    <div><p><a href="#/menu">Menu</a> / ${esc(p.category)}</p>
      <h1>${esc(p.name)}</h1><p>${"🌶".repeat(p.spice)} ⭐ ${p.rating}</p>
      <p class="muted">${esc(p.description)}</p>
      <p class="price">${inr(p.price)} <span class="mrp">${inr(p.mrp)}</span>
         <span class="tag green">Save ${inr(p.mrp - p.price)}</span></p>
      <label>Portion</label>
      <select id="portion"><option value="regular">Regular</option>
        <option value="large">Large (+₹80)</option>
        <option value="family">Family (+₹160)</option></select>
      <label>Add-ons</label>
      ${[["cheese","Extra Cheese ₹39"],["dip","Garlic Mayo Dip ₹29"],
         ["fries","Peri Peri Fries ₹99"],["drink","Iced Cola ₹79"],
         ["sauce","Cheese Dip ₹49"]].map(([k,label]) =>
        `<label style="font-weight:400"><input type="checkbox" class="addon" value="${k}"
          style="width:auto"> ${label}</label>`).join("")}
      <label>Quantity</label>
      <div class="qty"><button type="button" onclick="qtyStep(-1)">−</button>
        <b id="qtyVal">1</b><button type="button" onclick="qtyStep(1)">+</button></div>
      <p><button type="button" class="btn" onclick="addDetailed(${p.id})">Add to Cart</button>
         <button type="button" class="btn alt" onclick="toggleWish(${p.id})">${wishlist.has(p.id)?"❤️ Saved":"🤍 Wishlist"}</button></p>
      <details><summary>Ingredients & allergens</summary>
        <p class="muted">Chicken, wheat flour coating, house spice blend. Contains gluten.
        Fried in refined oil. Ask us about allergen-free prep.</p></details>
      ${reviews.length ? "<h3>Reviews</h3>" + reviews.map(r =>
        `<p>${"⭐".repeat(r.rating)} ${esc(r.body)} <b>— ${esc(r.name)}</b></p>`).join("") : ""}
    </div></section>
    <section class="section"><h2>You may also <span>like</span></h2>
      <div class="grid">${related.map(productCard).join("")}</div></section>`;
  window._detailProduct = p;
}
function qtyStep(d){
  const el = $("#qtyVal");
  el.textContent = Math.max(1, Math.min(20, +el.textContent + d));
}
function addDetailed(){
  const addons = [...document.querySelectorAll(".addon:checked")].map(x => x.value);
  addToCart(window._detailProduct, +$("#qtyVal").textContent, $("#portion").value, addons);
  openCartDrawer();
}
/* ---------- cart / checkout ---------- */
function cartItemsPayload(){
  return cart.map(i => ({product_id:i.product_id, qty:i.qty,
                         portion:i.portion, addons:i.addons}));
}
async function quoteCart(coupon="", points=0, fulfilment="delivery"){
  return API.post("/api/cart/quote",
    {items: cartItemsPayload(), coupon, points, fulfilment});
}
function cartRows(){
  if (!cart.length) return '<div class="empty">🛒 Your cart is empty.<br><a class="btn" href="#/menu">Browse Menu</a></div>';
  return cart.map((i, idx) => `<div class="row spread" style="padding:.6rem 0;border-bottom:1px solid var(--line)">
    <div class="row"><img src="${img(i.image)}" style="width:64px;height:64px;object-fit:cover;border-radius:12px">
      <div><b>${esc(i.name)}</b><div class="muted">${i.portion}${i.addons.length ? " · " + i.addons.join(", ") : ""}</div>
      <div>${inr(i.price)}</div></div></div>
    <div class="qty"><button type="button" onclick="cartQty(${idx},-1)">−</button><b>${i.qty}</b>
      <button type="button" onclick="cartQty(${idx},1)">+</button>
      <button type="button" class="icon-btn" onclick="cartRemove(${idx})">🗑</button></div>
  </div>`).join("");
}
function cartQty(idx, d){
  cart[idx].qty += d;
  if (cart[idx].qty < 1) cart.splice(idx, 1);
  saveCart(); route(); if ($("#drawer").innerHTML) openCartDrawer();
}
function cartRemove(idx){ cart.splice(idx,1); saveCart(); route();
  if ($("#drawer").innerHTML) openCartDrawer(); }

async function openCartDrawer(){
  let totals = "";
  if (cart.length) {
    try { const q = await quoteCart();
      totals = `<p class="row spread"><span>Subtotal</span><b>${inr(q.subtotal)}</b></p>
        <p class="row spread"><span>GST 5%</span><b>${inr(q.gst)}</b></p>
        <p class="row spread"><span>Delivery</span><b>${q.delivery_fee ? inr(q.delivery_fee) : "FREE"}</b></p>
        <p class="row spread"><span>Total</span><b class="price">${inr(q.total)}</b></p>`;
    } catch(e){ totals = `<p class="muted">${esc(e.message)}</p>`; }
  }
  $("#drawer").innerHTML = `<div class="drawer-bg" onclick="closeDrawer()"></div>
    <aside class="drawer"><div class="row spread"><h2>Your Cart 🛒</h2>
      <button type="button" class="icon-btn" onclick="closeDrawer()">✕</button></div>
      ${cartRows()}${totals}
      ${cart.length ? '<a class="btn" href="#/checkout" onclick="closeDrawer()">Checkout →</a>' : ""}
    </aside>`;
}
function closeDrawer(){ $("#drawer").innerHTML = ""; }

async function viewCart(){
  let q = null;
  if (cart.length) q = await quoteCart().catch(() => null);
  $("#app").innerHTML = `${pageHero("Shopping Cart","combo.jpg")}
  <section class="section two"><div class="panel">${cartRows()}</div>
    <div class="panel"><h3>Bill Summary</h3>
    ${q ? `<p class="row spread"><span>Subtotal</span><b>${inr(q.subtotal)}</b></p>
      <p class="row spread"><span>GST</span><b>${inr(q.gst)}</b></p>
      <p class="row spread"><span>Delivery</span><b>${q.delivery_fee ? inr(q.delivery_fee) : "FREE 🎉"}</b></p>
      <p class="muted">Free delivery above ${inr(q.free_delivery_above)}</p>
      <p class="row spread"><span>Total</span><b class="price">${inr(q.total)}</b></p>
      <a class="btn" href="#/checkout">Proceed to Checkout →</a>`
      : '<p class="muted">Add something crispy first.</p>'}
    </div></section>`;
}

async function viewCheckout(){
  if (!cart.length) { location.hash = "#/cart"; return; }
  const u = API.user || {};
  $("#app").innerHTML = `${pageHero("Checkout","family.jpg","Server-priced bill. Sandbox payment until Razorpay keys go live.")}
  <section class="section two">
   <form class="panel" id="checkoutForm">
     <h3>1 · Your details</h3>
     <label>Name</label><input name="customer_name" required value="${esc(u.name || "")}">
     <label>Mobile</label><input name="phone" required pattern="[0-9+ ]{10,15}" value="${esc(u.phone || "")}">
     <label>Email</label><input name="email" type="email" value="${esc(u.email || "")}">
     <label>Fulfilment</label>
     <select name="fulfilment" id="fulfilment"><option value="delivery">Home Delivery</option>
       <option value="pickup">Pickup from Outlet</option></select>
     <label>Outlet</label>
     <select name="outlet"><option>Koramangala</option><option>Indiranagar</option>
       <option>MG Road</option><option>Whitefield</option></select>
     <label>Delivery address</label><textarea name="address" id="address" rows="2"></textarea>
     <label>Instructions</label><input name="notes" placeholder="Less spicy, ring the bell…">
     <h3>2 · Coupon & points</h3>
     <div class="row"><input id="coupon" placeholder="CRISPY20 / FIRST50 / FAMILY15" style="flex:2">
       <button type="button" class="btn alt small" id="applyCoupon">Apply</button></div>
     <label>Redeem loyalty points (1 pt = ₹1) ${API.user ? "" : "— login to use"}</label>
     <input id="points" type="number" min="0" value="0">
     <h3>3 · Payment</h3>
     ${[["cod","💵 Cash on Delivery"],["upi","📱 UPI (sandbox)"],["card","💳 Card (sandbox)"],
        ["netbanking","🏦 NetBanking (sandbox)"]].map(([v,l],i) =>
       `<label style="font-weight:400"><input type="radio" name="payment_method" value="${v}"
         ${i===0?"checked":""} style="width:auto"> ${l}</label>`).join("")}
     <p><button type="submit" class="btn" id="placeBtn">Place Order →</button></p>
     <p class="muted" id="checkoutMsg"></p>
   </form>
   <div class="panel"><h3>Order Summary</h3><div id="summary">Calculating…</div></div>
  </section>`;
  async function refreshSummary(){
    try {
      const q = await quoteCart($("#coupon").value.trim(),
        +$("#points").value || 0, $("#fulfilment").value);
      $("#summary").innerHTML = q.items.map(i =>
        `<p class="row spread"><span>${i.qty} × ${esc(i.name)}</span><b>${inr(i.line_total)}</b></p>`).join("")
        + `<hr><p class="row spread"><span>Subtotal</span><b>${inr(q.subtotal)}</b></p>
           ${q.discount ? `<p class="row spread"><span>Coupon ${q.coupon}</span><b>−${inr(q.discount)}</b></p>` : ""}
           ${q.points_redeemed ? `<p class="row spread"><span>Points</span><b>−${inr(q.points_redeemed)}</b></p>` : ""}
           <p class="row spread"><span>GST 5%</span><b>${inr(q.gst)}</b></p>
           <p class="row spread"><span>Delivery</span><b>${q.delivery_fee ? inr(q.delivery_fee) : "FREE"}</b></p>
           <p class="row spread"><span>Total</span><b class="price">${inr(q.total)}</b></p>
           <p class="muted">You save ${inr(q.savings)} · earn ${q.points_to_earn} points</p>`;
      return q;
    } catch(e){
      $("#summary").innerHTML = `<p style="color:var(--red)">${esc(e.message)}</p>`;
      return null;
    }
  }
  $("#applyCoupon").onclick = refreshSummary;
  $("#points").oninput = refreshSummary;
  $("#fulfilment").onchange = refreshSummary;
  refreshSummary();
  $("#checkoutForm").onsubmit = async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target));
    $("#placeBtn").disabled = true; $("#checkoutMsg").textContent = "Placing order…";
    try {
      const {order} = await API.post("/api/orders", {...fd,
        items: cartItemsPayload(), coupon: $("#coupon").value.trim(),
        points: +$("#points").value || 0});
      if (fd.payment_method !== "cod") {
        const pay = await API.post("/api/payments/create",
          {order_code: order.code, method: fd.payment_method});
        $("#checkoutMsg").textContent = "Processing sandbox payment…";
        await new Promise(r => setTimeout(r, 900));
        await API.post("/api/payments/verify", {
          order_code: order.code, provider_order_id: pay.provider_order_id,
          provider_payment_id: "pay_sandbox_" + Date.now(), signature: "sandbox"});
      }
      cart = []; saveCart();
      safeSession.set("cc_last_order", order.code);
      location.hash = "#/confirmation/" + order.code;
    } catch(err){
      $("#checkoutMsg").textContent = "⚠️ " + err.message;
      $("#placeBtn").disabled = false;
    }
  };
}

function stageBar(order){
  const icons = ["✅","👨‍🍳","📦","🛵","🏠"];
  const labels = ["Confirmed","Preparing","Ready","Picked Up","Delivered"];
  return `<div class="steps">${labels.map((l,i) =>
    `<div class="step ${i <= order.stage_index ? "done" : ""}"><i>${icons[i]}</i>${l}</div>`).join("")}</div>`;
}
async function viewTracking(codeArg){
  const saved = codeArg || safeSession.get("cc_last_order") || "";
  $("#app").innerHTML = `${pageHero("Order Tracking","skewers.jpg","Live updates arrive automatically — no refresh needed.")}
  <section class="section"><div class="panel">
    <div class="row"><input id="trackCode" placeholder="Order code e.g. CC-2027-ABC123"
      value="${esc(saved)}" style="flex:2">
      <button type="button" class="btn" id="trackBtn">Track</button></div>
    <div id="trackResult" style="margin-top:1rem"></div>
  </div></section>`;
  async function load(){
    const code = $("#trackCode").value.trim().toUpperCase();
    if (!code) return;
    try {
      const {order} = await API.get("/api/orders/track/" + code);
      $("#trackResult").innerHTML = `
        <h3>${order.code} · <span class="tag red">${esc(order.status.replace("_"," "))}</span></h3>
        ${stageBar(order)}
        <p>ETA <b>${order.eta_minutes} min</b> · ${esc(order.outlet)} ·
           Payment: <b>${esc(order.payment_status)}</b> (${esc(order.payment_method)})
           ${order.rider ? "· Rider: " + esc(order.rider) : ""}</p>
        ${order.items.map(i => `<p class="row spread"><span>${i.qty} × ${esc(i.name)}</span>
          <b>${inr(i.line_total)}</b></p>`).join("")}
        <p class="row spread"><span>Total</span><b class="price">${inr(order.total)}</b></p>
        <p class="row">
          <button type="button" class="btn small" onclick="downloadDocument('/api/orders/${order.code}/invoice.pdf','invoice-${order.code}.pdf')">⬇ Invoice PDF</button>
          ${["confirmed","preparing"].includes(order.status)
            ? `<button type="button" class="btn small ghost" onclick="cancelOrder('${order.code}')">Cancel Order</button>` : ""}
        </p>`;
      window._trackingCode = code;
    } catch(e){ $("#trackResult").innerHTML = `<p style="color:var(--red)">${esc(e.message)}</p>`; }
  }
  $("#trackBtn").onclick = load;
  window._reloadTracking = load;
  if (saved) load();
}
async function cancelOrder(code){
  if (!safeConfirm("Cancel order " + code + "?")) return;
  try { await API.post("/api/orders/" + code + "/cancel", {}); toast("Order cancelled");
        if (window._reloadTracking) window._reloadTracking(); }
  catch(e){ toast("⚠️ " + e.message); }
}
async function viewConfirmation(codeArg){
  const code = codeArg || safeSession.get("cc_last_order");
  if (!code) { $("#app").innerHTML = '<div class="empty">No recent order.</div>'; return; }
  const {order} = await API.get("/api/orders/track/" + code);
  $("#app").innerHTML = `<section class="section" style="text-align:center">
    <div style="font-size:4rem">🎉</div><h1>Order Confirmed!</h1>
    <p>Order <b>${order.code}</b> · ${inr(order.total)} · ETA ${order.eta_minutes} min</p>
    <div class="panel" style="text-align:left;max-width:640px;margin:auto">${stageBar(order)}
      ${order.items.map(i => `<p class="row spread"><span>${i.qty} × ${esc(i.name)}</span>
        <b>${inr(i.line_total)}</b></p>`).join("")}</div>
    <p><a class="btn" href="#/tracking/${order.code}">Track Live →</a>
       <button type="button" class="btn alt" onclick="downloadDocument('/api/orders/${order.code}/invoice.pdf','invoice-${order.code}.pdf')">⬇ Invoice PDF</button>
       <a class="btn alt" href="#/menu">Order More</a></p></section>`;
}
/* ---------- reservations / locations / offers ---------- */
async function viewReservations(){
  const {items: outlets, slots} = await API.get("/api/outlets");
  const today = new Date().toISOString().slice(0,10);
  $("#app").innerHTML = `${pageHero("Online Reservations","interior.jpg","Real seat capacity checked by the backend.")}
  <section class="section two">
   <form class="panel" id="resForm"><h3>Book a Table</h3>
     <label>Name</label><input name="name" required value="${esc((API.user||{}).name || "")}">
     <label>Mobile</label><input name="phone" required>
     <label>Outlet</label><select name="outlet" id="resOutlet">
       ${outlets.map(o => `<option>${esc(o.name)}</option>`).join("")}</select>
     <label>Date</label><input name="date" id="resDate" type="date" required value="${today}" min="${today}">
     <label>Time</label><select name="time" id="resTime">
       ${slots.map(s => `<option>${s}</option>`).join("")}</select>
     <p class="muted" id="seatsLeft"></p>
     <label>Guests</label><input name="guests" type="number" min="1" max="30" value="2" required>
     <label>Notes</label><input name="notes" placeholder="Birthday, window seat…">
     <p><button type="submit" class="btn">Reserve →</button></p><p class="muted" id="resMsg"></p>
   </form>
   <div><img src="${img("interior.jpg")}" style="border-radius:20px">
     <div class="panel" style="margin-top:1rem"><h3>My Reservations</h3>
     <div id="myRes">${API.token ? "Loading…" : "Login to see your bookings."}</div></div></div>
  </section>`;
  async function seats(){
    const d = await API.get(`/api/reservations/availability?outlet=${$("#resOutlet").value}&date=${$("#resDate").value}`);
    const slot = d.slots.find(s => s.time === $("#resTime").value);
    $("#seatsLeft").textContent = slot ? `🪑 ${slot.seats_left} seats left at ${slot.time}` : "";
  }
  ["resOutlet","resDate","resTime"].forEach(id => $("#"+id).onchange = seats); seats();
  if (API.token) {
    const {items} = await API.get("/api/reservations").catch(() => ({items:[]}));
    $("#myRes").innerHTML = items.length ? items.map(r =>
      `<p><b>${r.code}</b> · ${esc(r.outlet)} · ${r.date} ${r.time} · ${r.guests} guests ·
       <span class="tag">${esc(r.status)}</span>
       ${r.status==="confirmed" ? `<button type="button" class="btn small ghost" onclick="cancelRes('${r.code}')">Cancel</button>` : ""}</p>`).join("")
      : "No reservations yet.";
  }
  $("#resForm").onsubmit = async e => {
    e.preventDefault();
    try {
      const fd = Object.fromEntries(new FormData(e.target));
      fd.guests = +fd.guests;
      const {reservation} = await API.post("/api/reservations", fd);
      $("#resMsg").innerHTML = `🎉 Booked! Code <b>${reservation.code}</b>`;
      toast("Table reserved: " + reservation.code);
    } catch(err){ $("#resMsg").textContent = "⚠️ " + err.message; }
  };
}
async function cancelRes(code){
  await API.post("/api/reservations/" + code + "/cancel", {});
  toast("Reservation cancelled"); route();
}
async function viewLocations(){
  const {items} = await API.get("/api/outlets");
  $("#app").innerHTML = `${pageHero("Find Our Locations","interior.jpg", items.length + " Bengaluru outlets with area, landmark, website and directions links.")}
  <section class="section">
    <div class="filters">
      <input id="locSearch" placeholder="🔍 Search area, zone, pincode, landmark…" oninput="filterLocations(this.value)">
      <button type="button" class="btn alt" onclick="downloadDocument('/api/locations.pdf','cluck-and-crust-locations.pdf')">⬇ Locations PDF</button>
    </div>
    <p class="muted" id="locCount">${items.length} outlets</p>
    <div class="grid" id="locGrid">${items.map(o => `
    <div class="card loc-card" data-search="${esc((o.name+" "+o.address+" "+(o.area||"")+" "+(o.zone||"")+" "+(o.pincode||"")+" "+(o.landmark||"")).toLowerCase())}">
    <img src="${img("interior.jpg")}" alt="${esc(o.name)} outlet">
    <div class="card-body">
    <span class="tag red">${esc(o.zone || "Bengaluru")}</span>
    <span class="tag green">${esc(o.status || "Open")}</span>
    <h3>${esc(o.name)}</h3><p class="muted">${esc(o.address)}</p>
    <p>📍 ${esc(o.landmark || "")}<br>📞 ${esc(o.phone)}<br>🕚 ${esc(o.hours)}</p>
    <p class="row">
    <a class="btn small" target="_blank" rel="noopener" href="${esc(o.maps_url || ("https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(o.address)))}">Directions ↗</a>
    ${o.website_url ? `<a class="btn small alt" target="_blank" rel="noopener" href="${esc(o.website_url)}">Area Website ↗</a>` : ""}
    <a class="btn small alt" href="#/reservations">Reserve</a></p>
    </div></div>`).join("")}</div></section>`;
}
function filterLocations(q){
  q = String(q || "").toLowerCase().trim();
  let shown = 0;
  document.querySelectorAll(".loc-card").forEach(card => {
    const ok = !q || card.dataset.search.includes(q);
    card.style.display = ok ? "" : "none";
    if (ok) shown++;
  });
  const el = $("#locCount"); if (el) el.textContent = shown + " outlets";
}
function viewOffers(){
  $("#app").innerHTML = `${pageHero("Offers & Discounts","bucket.jpg")}
  <section class="section"><div class="grid">${COUPONS.map(c => `
    <div class="card"><div class="card-body"><span class="tag red">${esc(c.code)}</span>
    <h3>${esc(c.description)}</h3><p class="muted">Used ${c.used_count} times</p>
    <button type="button" class="btn small" onclick="copyCoupon('${c.code}')">Copy Code</button>
    </div></div>`).join("")}</div></section>`;
}
async function viewLoyalty(){
  let body = `<p>Login to see your points. Earn <b>1 point per ₹10</b>, redeem 1 pt = ₹1.</p>
    <button type="button" class="btn" onclick="openAuth()">Login / Register</button>`;
  if (API.token) {
    const d = await API.get("/api/loyalty");
    body = `<div class="kpis"><div class="kpi">Points<b>${d.points}</b></div>
      <div class="kpi">Tier<b>${d.tier}</b></div>
      <div class="kpi">Worth<b>${inr(d.rupee_value)}</b></div></div>
      <h3>Ledger</h3>${d.ledger.map(l => `<p class="row spread">
        <span>${esc(l.reason)} ${l.order_code ? "(" + esc(l.order_code) + ")" : ""}</span>
        <b>${l.points > 0 ? "+" : ""}${l.points}</b></p>`).join("") || "<p>No activity yet.</p>"}`;
  }
  $("#app").innerHTML = `${pageHero("Loyalty & Rewards","honey-wings.jpg")}
    <section class="section"><div class="panel">${body}
    <p class="muted">Bronze 0+ · Silver 400+ · Gold 1000+ points. Welcome bonus: 50 points.</p>
    </div></section>`;
}
function viewGallery(){
  const pics = ["fried-chicken.jpg","burger.jpg","wings.jpg","grilled.jpg","bucket.jpg",
    "wrap.jpg","combo.jpg","family.jpg","interior.jpg","chef.jpg","biryani.jpg",
    "brownie.jpg","customers.jpg","skewers.jpg","honey-wings.jpg"];
  $("#app").innerHTML = `${pageHero("Restaurant Gallery","customers.jpg")}
    <section class="section"><div class="gallery">
    ${pics.map(p => `<img loading="lazy" src="${img(p)}" alt="Cluck and Crust gallery">`).join("")}
    </div></section>`;
}
/* ---------- content pages ---------- */
const CONTENT = {
 about: ["We are Bengaluru's crunch-obsessed chicken kitchen.",
   "40 outlets, one promise: small-batch frying, honest prices, live tracking.",
   [["12 hr","Brine time"],["40","Outlets"],["448","Menu items"],["4.8★","Avg rating"]]],
 story: ["2019: one fryer in Koramangala. 2027: 40 outlets and a loyal queue.",
   "2019 Koramangala opens · 2021 Indiranagar · 2023 MG Road + loyalty launch · 2025 Whitefield · 2027: 40 Bengaluru outlets + live kitchen tracking.",
   [["2019","Founded"],["2021","2nd outlet"],["2027","40 outlets"],["448","Menu items"]]],
 ingredients: ["Fresh chicken daily, 11-spice house blend, cold-pressed oil.",
   "No frozen shortcuts. Marinades made every morning; buns baked by a Bengaluru bakery.",
   [["Daily","Fresh chicken"],["11","Spices"],["0","Frozen stock"],["100%","Traceable farms"]]],
 hygiene: ["FSSAI-licensed kitchens, hourly temperature logs, glove-and-tong discipline.",
   "Oil quality checked twice daily. Every batch time-stamped; nothing sits under a lamp beyond 20 minutes.",
   [["FSSAI","Licensed"],["2×/day","Oil checks"],["20 min","Max hold"],["Hourly","Temp logs"]]],
 privacy: ["We collect only what an order needs.",
   "Name, phone, address and order history. Payments are processed by Razorpay; card data never touches our server. Ask us anytime to export or delete your data.",
   []],
 terms: ["Fair terms, plain English.",
   "Prices include offers as shown; GST 5% applies. Cancel before dispatch for a full refund in 5-7 days. Sandbox payments in this demo are not real charges.",
   []]
};
function viewContent(slug){
  const page = PAGES.find(p => p[0] === slug);
  const [lead, body, stats] = CONTENT[slug];
  $("#app").innerHTML = `${pageHero(page[1], page[2], lead)}
   <section class="section"><div class="panel"><p style="font-size:1.1rem">${esc(body)}</p>
   ${stats.length ? `<div class="kpis">${stats.map(([v,l]) =>
     `<div class="kpi">${esc(l)}<b>${esc(v)}</b></div>`).join("")}</div>` : ""}
   </div></section>`;
}
function formPage(slug, title, image, endpoint, fields, note){
  $("#app").innerHTML = `${pageHero(title, image, note)}
   <section class="section two"><form class="panel" id="genForm">
   ${fields.map(([name,label,type]) => `<label>${label}</label>
     ${type === "textarea" ? `<textarea name="${name}" rows="4"></textarea>`
       : `<input name="${name}" type="${type || "text"}" ${name==="email"?"required":""}>`}`).join("")}
   <p><button type="submit" class="btn">Submit →</button></p><p class="muted" id="genMsg"></p></form>
   <img src="${img(image)}" style="border-radius:20px" alt="${esc(title)}"></section>`;
  $("#genForm").onsubmit = async e => {
    e.preventDefault();
    try {
      const fd = Object.fromEntries(new FormData(e.target));
      const r = await API.post(endpoint, fd);
      $("#genMsg").textContent = "✅ " + r.message; e.target.reset();
    } catch(err){ $("#genMsg").textContent = "⚠️ " + err.message; }
  };
}
async function viewReviews(){
  const d = await API.get("/api/reviews");
  $("#app").innerHTML = `${pageHero("Customer Reviews","customers.jpg",
    `Average ${d.average}★ from ${d.count} reviews`)}
   <section class="section two"><div class="grid">
     ${d.items.map(r => `<div class="card"><div class="card-body">
       <p>${"⭐".repeat(r.rating)}</p><h3>${esc(r.title)}</h3>
       <p class="muted">${esc(r.body)}</p><b>— ${esc(r.name)}</b></div></div>`).join("")}
   </div>
   <form class="panel" id="revForm"><h3>Write a Review</h3>
     <label>Name</label><input name="name" required value="${esc((API.user||{}).name || "")}">
     <label>Rating</label><select name="rating">${[5,4,3,2,1].map(n =>
       `<option>${n}</option>`).join("")}</select>
     <label>Title</label><input name="title">
     <label>Review</label><textarea name="body" rows="3" required></textarea>
     <p><button type="submit" class="btn">Publish Review</button></p></form></section>`;
  $("#revForm").onsubmit = async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target)); fd.rating = +fd.rating;
    await API.post("/api/reviews", fd); toast("⭐ Review published"); route();
  };
}

async function viewAILab(){
  const data = await API.get("/api/ai/features");
  const features = data.items || [];
  const cats = [...new Set(features.map(f => f.category))];
  $("#app").innerHTML = `${pageHero("AI Startup Lab","chef.jpg","50 advanced AI restaurant features with live demo engines")}
  <section class="section">
    <div class="grid">
      <div class="card"><div class="card-body"><h3>${data.all_total || features.length} AI Features</h3><p class="muted">Customer, kitchen, delivery, marketing and founder intelligence.</p></div></div>
      <div class="card"><div class="card-body"><h3>Live Demo Engines</h3><p class="muted">Recommend, combo, forecast, pricing, sentiment, chat, churn, inventory and CEO brief.</p></div></div>
      <div class="card"><div class="card-body"><h3>Startup Ready</h3><p class="muted">Each feature has user, problem, logic, API, data need, priority and revenue impact.</p></div></div>
    </div>
  </section>
  <section class="section"><h2>Try the <span>AI Engines</span></h2>
    <div class="grid">
      <div class="panel"><h3>AI Recommendation</h3>
        <label>Budget <input id="aiBudget" type="number" value="500"></label>
        <label>Spice <select id="aiSpice"><option>0</option><option>1</option><option selected>2</option><option>3</option></select></label>
        <label>Mood <select id="aiMood"><option>crispy</option><option>family</option><option>light</option><option>spicy</option><option>kids</option><option>budget</option></select></label>
        <label><input id="aiVeg" type="checkbox"> Veg only</label>
        <p><button type="button" class="btn" id="aiRecommendBtn">Recommend Dishes</button></p></div>
      <div class="panel"><h3>AI Combo Builder</h3>
        <label>Budget <input id="aiComboBudget" type="number" value="999"></label>
        <label>People <input id="aiPeople" type="number" value="4"></label>
        <p><button type="button" class="btn" id="aiComboBtn">Build Combo</button></p>
        <h3>AI Chat Concierge</h3>
        <label>Message <input id="aiChatText" value="spicy family offer under 999"></label>
        <p><button type="button" class="btn alt" id="aiChatBtn">Ask AI</button></p></div>
      <div class="panel"><h3>Demand Forecast</h3>
        <label>Outlet <select id="aiOutlet"><option>Koramangala</option><option>Indiranagar</option><option>MG Road</option><option>Whitefield</option></select></label>
        <label>Day <select id="aiDay"><option>weekday</option><option selected>weekend</option><option>payday</option><option>festival</option><option>matchday</option></select></label>
        <label>Weather <select id="aiWeather"><option>clear</option><option selected>rain</option><option>heat</option><option>cold</option></select></label>
        <p><button type="button" class="btn" id="aiForecastBtn">Forecast Prep</button></p></div>
      <div class="panel"><h3>Owner AI</h3>
        <p><button type="button" class="btn" id="aiCeoBtn">AI CEO Daily Brief</button></p>
        <label>Review text <input id="aiReview" value="crispy and juicy but delivery was late"></label>
        <p><button type="button" class="btn alt" id="aiSentimentBtn">Analyse Review</button></p>
        <label>Days since last order <input id="aiChurnDays" type="number" value="24"></label>
        <p><button type="button" class="btn alt" id="aiChurnBtn">Churn and Winback</button></p></div>
    </div>
    <div class="panel"><h3>AI Result</h3><pre id="aiResult" style="white-space:pre-wrap;overflow:auto">Click any AI engine button.</pre></div>
  </section>
  <section class="section"><h2>50 Feature <span>Catalogue</span></h2>
    <div class="row">
      <input id="aiSearch" placeholder="Search feature, problem, category">
      <select id="aiCat"><option value="">All categories</option>${cats.map(c => `<option>${esc(c)}</option>`).join("")}</select>
      <select id="aiPriority"><option value="">All priority</option><option>MVP</option><option>Phase 2</option><option>Scale</option></select>
    </div>
    <div class="grid" id="aiFeatureGrid"></div>
  </section>`;
  const show = async (path, body) => {
    $("#aiResult").textContent = "Thinking...";
    try {
      const res = body ? await API.post(path, body) : await API.get(path);
      $("#aiResult").textContent = JSON.stringify(res, null, 2);
    } catch(e) { $("#aiResult").textContent = e.message; }
  };
  $("#aiRecommendBtn").onclick = () => show("/api/ai/recommend", {
    budget:+$("#aiBudget").value, spice:+$("#aiSpice").value,
    mood:$("#aiMood").value, veg:$("#aiVeg").checked});
  $("#aiComboBtn").onclick = () => show("/api/ai/combo", {
    budget:+$("#aiComboBudget").value, people:+$("#aiPeople").value});
  $("#aiChatBtn").onclick = () => show("/api/ai/chat", {message:$("#aiChatText").value});
  $("#aiForecastBtn").onclick = () => show("/api/ai/forecast", {
    outlet:$("#aiOutlet").value, day_type:$("#aiDay").value, weather:$("#aiWeather").value});
  $("#aiCeoBtn").onclick = () => show("/api/ai/ceo-brief");
  $("#aiSentimentBtn").onclick = () => show("/api/ai/sentiment", {text:$("#aiReview").value});
  $("#aiChurnBtn").onclick = () => show("/api/ai/churn", {
    days_since_order:+$("#aiChurnDays").value, orders:3, avg_spend:450, complaints:0});
  const renderFeatures = () => {
    const s = $("#aiSearch").value.toLowerCase(), c = $("#aiCat").value, p = $("#aiPriority").value;
    const items = features.filter(f =>
      (!c || f.category === c) && (!p || f.priority === p) &&
      (!s || (f.name + f.category + f.problem + f.ai_logic).toLowerCase().includes(s)));
    $("#aiFeatureGrid").innerHTML = items.map(f => `
      <article class="card"><div class="card-body">
        <span class="tag red">${esc(f.id)}</span> <span class="tag">${esc(f.priority)}</span>
        <h3>${esc(f.name)}</h3>
        <p><b>${esc(f.category)}</b> · ${esc(f.user)}</p>
        <p class="muted"><b>Problem:</b> ${esc(f.problem)}</p>
        <p class="muted"><b>AI logic:</b> ${esc(f.ai_logic)}</p>
        <p class="muted"><b>API:</b> ${esc(f.api)}<br><b>Impact:</b> ${esc(f.revenue_impact)}</p>
      </div></article>`).join("") || '<div class="empty">No AI feature matched.</div>';
  };
  ["aiSearch","aiCat","aiPriority"].forEach(id => $("#" + id).oninput = renderFeatures);
  renderFeatures();
}

async function viewBlog(slug){
  if (slug) {
    const {post} = await API.get("/api/blog/" + slug);
    $("#app").innerHTML = `${pageHero(post.title, "biryani.jpg")}
      <section class="section"><div class="panel">
      <p style="font-size:1.15rem">${esc(post.body)}</p>
      <a class="btn alt" href="#/blog">← All Stories</a></div></section>`;
    return;
  }
  const {items} = await API.get("/api/blog");
  $("#app").innerHTML = `${pageHero("Blog & Food Stories","biryani.jpg")}
   <section class="section"><div class="grid">${items.map(p => `
     <a class="card" href="#/blog/${p.slug}"><img src="${img("biryani.jpg")}" alt="">
     <div class="card-body"><h3>${esc(p.title)}</h3>
     <p class="muted">${esc(p.excerpt)}</p><b>Read →</b></div></a>`).join("")}</div></section>`;
}
function viewFaq(){
  const faqs = [
    ["Delivery time?","35 minutes average in Bengaluru; live tracking shows every stage."],
    ["Delivery fee?","₹49, free above ₹499 or with FREESHIP coupon."],
    ["Coupons?","CRISPY20 (20% off ₹299+), FIRST50, FAMILY15, FREESHIP."],
    ["Cancel an order?","Yes, before it is picked up, from the Tracking page."],
    ["Loyalty points?","1 point per ₹10 delivered; 1 point = ₹1 at checkout."],
    ["Bulk / party orders?","Use Contact or Franchise form, or call +91 80 4719 1000."],
    ["Payment safety?","Live payments run through Razorpay with signature verification on our server."]];
  $("#app").innerHTML = `${pageHero("FAQ","fries.jpg")}
   <section class="section">${faqs.map(([q,a]) =>
     `<details><summary>${esc(q)}</summary><p class="muted">${esc(a)}</p></details>`).join("")}
   </section>`;
}

/* ---------- auth / profile ---------- */
function openAuth(){
  $("#modal").innerHTML = `<div class="modal-bg" onclick="closeModal()"></div>
   <div class="modal"><div class="modal-card">
     <div class="row spread"><h2>Welcome 🍗</h2>
       <button type="button" class="icon-btn" onclick="closeModal()">✕</button></div>
     <div class="row"><button type="button" class="chip on" id="tabLogin">Login</button>
       <button type="button" class="chip" id="tabRegister">Register</button></div>
     <form id="authForm">
       <div id="nameField" style="display:none"><label>Name</label><input name="name"></div>
       <label>Email</label><input name="email" type="email" required>
       <label>Password</label><input name="password" type="password" required>
       <p><button type="submit" class="btn" id="authBtn">Login</button></p>
       <p class="muted" id="authMsg"></p>
       <p class="muted">Demo: demo@cluckandcrust.in / demo123<br>
       Admin: admin@cluckandcrust.in / admin123</p>
     </form></div></div>`;
  let mode = "login";
  const setMode = m => { mode = m;
    $("#nameField").style.display = m === "register" ? "block" : "none";
    $("#authBtn").textContent = m === "register" ? "Create Account (+50 pts)" : "Login";
    $("#tabLogin").classList.toggle("on", m === "login");
    $("#tabRegister").classList.toggle("on", m === "register"); };
  $("#tabLogin").onclick = () => setMode("login");
  $("#tabRegister").onclick = () => setMode("register");
  $("#authForm").onsubmit = async e => {
    e.preventDefault();
    const fd = Object.fromEntries(new FormData(e.target));
    try {
      const r = await API.post("/api/auth/" + mode, fd);
      API.setAuth(r.token, r.user); closeModal();
      toast("👋 Welcome, " + r.user.name); route();
    } catch(err){ $("#authMsg").textContent = "⚠️ " + err.message; }
  };
}
function closeModal(){ $("#modal").innerHTML = ""; }
async function viewProfile(){
  if (!API.token) {
    $("#app").innerHTML = `<section class="section"><div class="panel">
      <h2>Your Account</h2><p>Login for orders, points and wishlist.</p>
      <button type="button" class="btn" onclick="openAuth()">Login / Register</button></div></section>`;
    return;
  }
  const [{user}, orders, loyalty, memos] = await Promise.all([
    API.get("/api/auth/me"), API.get("/api/orders"), API.get("/api/loyalty"),
    API.get("/api/credit-memos").catch(() => ({items: []}))]);
  API.user = user;
  const wish = PRODUCTS.filter(p => wishlist.has(p.id));
  $("#app").innerHTML = `${pageHero("My Profile","customers.jpg", user.email)}
   <section class="section">
    <div class="kpis"><div class="kpi">Name<b style="font-size:1.2rem">${esc(user.name)}</b></div>
      <div class="kpi">Role<b>${esc(user.role)}</b></div>
      <div class="kpi">Points<b>${loyalty.points}</b></div>
      <div class="kpi">Tier<b>${loyalty.tier}</b></div></div>
    <p><button type="button" class="btn ghost" onclick="API.logout();toast('Logged out');route()">Logout</button>
       ${user.role !== "customer" ? '<a class="btn" href="#/admin">Open Admin</a>' : ""}</p>
    <h2>Order History</h2>
    ${orders.items.length ? orders.items.map(o => `<div class="panel" style="margin:.6rem 0">
      <div class="row spread"><b>${o.code}</b><span class="tag red">${esc(o.status)}</span>
      <span>${inr(o.total)}</span><a class="btn small alt" href="#/tracking/${o.code}">Track</a>
      <button type="button" class="btn small" onclick="downloadDocument('/api/orders/${o.code}/invoice.pdf','invoice-${o.code}.pdf')">⬇ Invoice</button></div>
      <p class="muted">${o.items.map(i => i.qty + " × " + esc(i.name)).join(", ")}</p></div>`).join("")
      : '<p class="muted">No orders yet.</p>'}
    <h2>Credit Memos</h2>
    ${memos.items.length ? memos.items.map(m => `<div class="panel" style="margin:.6rem 0">
      <div class="row spread"><b>${esc(m.code)}</b><span class="tag green">${esc(m.status)}</span>
      <span>${inr(m.amount)}</span>
      <button type="button" class="btn small" onclick="downloadDocument('/api/credit-memos/${m.code}.pdf','credit-memo-${m.code}.pdf')">⬇ Credit Memo PDF</button></div>
      <p class="muted">Against order ${esc(m.order_code)} · ${esc(m.reason)}</p></div>`).join("")
      : '<p class="muted">No credit memos yet. Refunds and goodwill adjustments will appear here.</p>'}
    <h2>Wishlist</h2>
    <div class="grid">${wish.map(productCard).join("") || '<p class="muted">Tap 🤍 on any product.</p>'}</div>
   </section>`;
}
/* ---------- admin + backend console ---------- */
async function viewAdmin(){
  if (!API.token || !["admin","kitchen"].includes((API.user||{}).role)) {
    $("#app").innerHTML = `<section class="section"><div class="panel">
      <h2>🔐 Admin / Kitchen Login</h2>
      <p>Admin: <b>admin@cluckandcrust.in / admin123</b><br>
         Kitchen: <b>kitchen@cluckandcrust.in / kitchen123</b></p>
      <button type="button" class="btn" onclick="openAuth()">Login</button></div></section>`;
    return;
  }
  const [d, orders, inventory, customers, notif, memos] = await Promise.all([
    API.get("/api/admin/dashboard"), API.get("/api/orders?page_size=30"),
    API.get("/api/admin/inventory"), API.get("/api/admin/customers"),
    API.get("/api/admin/notifications"),
    API.get("/api/credit-memos").catch(() => ({items: []}))]);
  const maxRev = Math.max(1, ...d.revenue_by_day.map(x => x.revenue || 0));
  const nextStage = {confirmed:"preparing", preparing:"ready",
                     ready:"picked_up", picked_up:"delivered"};
  $("#app").innerHTML = `${pageHero("Admin Dashboard","chef.jpg",
    "Live: new orders appear here automatically via real-time events.")}
   <section class="section">
    <div class="kpis">
      <div class="kpi">Revenue<b>${inr(d.revenue)}</b></div>
      <div class="kpi">Today<b>${inr(d.revenue_today)}</b></div>
      <div class="kpi">Orders<b>${d.orders}</b></div>
      <div class="kpi">Pending<b>${d.pending_orders}</b></div>
      <div class="kpi">Avg Order<b>${inr(d.avg_order_value)}</b></div>
      <div class="kpi">Customers<b>${d.customers}</b></div>
      <div class="kpi">Reservations<b>${d.reservations}</b></div>
      <div class="kpi">Live Screens<b>${d.live_connections}</b></div>
      <div class="kpi">Products<b>${d.products ?? PRODUCTS.length}</b></div>
      <div class="kpi">Outlets<b>${d.outlets ?? 40}</b></div>
      <div class="kpi">Credit Memos<b>${d.credit_memos ?? memos.items.length}</b></div>
    </div>
    <p class="row">
      <button type="button" class="btn small" onclick="downloadDocument('/api/admin/report.pdf','cluck-and-crust-admin-report.pdf')">⬇ Admin Report PDF</button>
      <button type="button" class="btn small alt" onclick="downloadDocument('/api/menu.pdf','cluck-and-crust-menu.pdf')">⬇ Menu PDF</button>
      <button type="button" class="btn small alt" onclick="downloadDocument('/api/locations.pdf','cluck-and-crust-locations.pdf')">⬇ Locations PDF</button>
    </p>
    <div class="two" style="margin-top:1.4rem">
      <div class="panel"><h3>Revenue (7 days)</h3>
        <div class="bars">${d.revenue_by_day.map(x =>
          `<div class="bar" style="height:${Math.max(6,(x.revenue||0)/maxRev*100)}%"
             title="${x.day}: ${inr(x.revenue)}"><span>${(x.day||"").slice(5)}</span></div>`).join("")
          || '<p class="muted">No orders yet — place one!</p>'}</div>
        <h3 style="margin-top:2rem">Top Products</h3>
        ${d.top_products.map(p => `<p class="row spread"><span>${esc(p.name)}</span><b>${p.qty}</b></p>`).join("")}
      </div>
      <div class="panel"><h3>🔔 Notifications (${notif.unread} unread)</h3>
        ${notif.items.slice(0,8).map(n => `<p><b>${esc(n.title)}</b><br>
          <span class="muted">${esc(n.body)} · ${esc(n.created_at)}</span></p>`).join("")}
        <h3>⚠️ Low Stock</h3>
        ${d.low_stock.map(p => `<p class="row spread"><span>${esc(p.name)}</span>
          <b>${p.stock} left</b></p>`).join("") || "<p>All stocked.</p>"}
      </div>
    </div>
    <h2>🍳 Kitchen Order Board</h2>
    <div style="overflow:auto"><table><tr><th>Code</th><th>Customer</th><th>Items</th>
      <th>Total</th><th>Payment</th><th>Status</th><th>Action</th></tr>
      ${orders.items.map(o => `<tr><td><b>${o.code}</b></td>
        <td>${esc(o.customer_name)}<br><span class="muted">${esc(o.phone)}</span></td>
        <td>${o.items.map(i => i.qty + "× " + esc(i.name)).join("<br>")}</td>
        <td>${inr(o.total)}</td><td>${esc(o.payment_method)} / ${esc(o.payment_status)}</td>
        <td><span class="tag red">${esc(o.status)}</span></td>
        <td>${nextStage[o.status]
          ? `<button type="button" class="btn small" onclick="advanceOrder('${o.code}','${nextStage[o.status]}')">
               → ${nextStage[o.status].replace("_"," ")}</button>` : "—"}
          <button type="button" class="btn small alt" onclick="downloadDocument('/api/orders/${o.code}/invoice.pdf','invoice-${o.code}.pdf')">Invoice</button>
          <button type="button" class="btn small ghost" onclick="issueCreditMemo('${o.code}',${o.total})">Credit Memo</button>
        </td></tr>`).join("")}
    </table></div>
    <h2>🧾 Credit Memos</h2>
    <div style="overflow:auto"><table><tr><th>Code</th><th>Order</th><th>Customer</th>
      <th>Amount</th><th>Reason</th><th>Status</th><th>Download</th></tr>
      ${memos.items.map(m => `<tr><td><b>${esc(m.code)}</b></td><td>${esc(m.order_code)}</td>
        <td>${esc(m.customer_name)}</td><td>${inr(m.amount)}</td><td>${esc(m.reason)}</td>
        <td><span class="tag green">${esc(m.status)}</span></td>
        <td><button type="button" class="btn small" onclick="downloadDocument('/api/credit-memos/${m.code}.pdf','credit-memo-${m.code}.pdf')">⬇ PDF</button></td></tr>`).join("")
        || '<tr><td colspan="7">No credit memos yet. Use Credit Memo button on any order.</td></tr>'}
    </table></div>
    <h2>📦 Inventory (lowest first)</h2>
    <div style="overflow:auto"><table><tr><th>Product</th><th>Category</th><th>Price</th>
      <th>Stock</th><th>Adjust</th><th>Available</th></tr>
      ${inventory.items.slice(0,20).map(p => `<tr><td>${esc(p.name)}</td><td>${esc(p.category)}</td>
        <td>${inr(p.price)}</td><td><b>${p.stock}</b></td>
        <td><button type="button" class="chip" onclick="adjustStock(${p.id},-5)">−5</button>
            <button type="button" class="chip" onclick="adjustStock(${p.id},10)">+10</button></td>
        <td><button type="button" class="chip ${p.available?"on":""}" onclick="toggleAvail(${p.id},${p.available?0:1})">
            ${p.available?"On":"Off"}</button></td></tr>`).join("")}
    </table></div>
    <h2>👥 Customers</h2>
    <div style="overflow:auto"><table><tr><th>Name</th><th>Email</th><th>Role</th>
      <th>Orders</th><th>Spent</th><th>Points</th></tr>
      ${customers.items.map(c => `<tr><td>${esc(c.name)}</td><td>${esc(c.email)}</td>
        <td>${esc(c.role)}</td><td>${c.orders}</td><td>${inr(c.spent)}</td>
        <td>${c.loyalty_points}</td></tr>`).join("")}</table></div>
    <div class="panel" style="margin-top:1.4rem"><h3>⚙️ Site Settings</h3>
      <label>Announcement bar</label><input id="setAnnounce" value="${esc(SETTINGS.announcement || "")}">
      <div class="row"><div style="flex:1"><label>Delivery fee ₹</label>
        <input id="setFee" type="number" value="${esc(SETTINGS.delivery_fee || 49)}"></div>
      <div style="flex:1"><label>Free delivery above ₹</label>
        <input id="setFree" type="number" value="${esc(SETTINGS.free_delivery_above || 499)}"></div></div>
      <p><button type="button" class="btn" onclick="saveSettings()">Save Settings</button></p>
    </div>
   </section>`;
}
async function downloadDocument(path, filename){
  try {
    if (!API.download) throw new Error("Download adapter not loaded. Refresh the app.");
    await API.download(path, filename);
    toast("⬇ Downloaded " + (filename || "PDF"));
  } catch(e){ toast("⚠️ " + e.message); }
}
async function issueCreditMemo(code, total){
  const amount = window.prompt("Credit memo amount for " + code + " (order total " + inr(total) + ")", total);
  if (amount === null) return;
  const reason = window.prompt("Reason (refund / cancelled item / goodwill)", "Refund adjustment");
  if (reason === null) return;
  try {
    const r = await API.post("/api/admin/credit-memos",
      {order_code: code, amount: Number(amount), reason});
    toast("🧾 Credit memo " + r.credit_memo.code + " issued");
    route();
  } catch(e){ toast("⚠️ " + e.message); }
}
async function advanceOrder(code, status){
  try { await API.patch("/api/orders/" + code + "/status", {status});
    toast("🍳 " + code + " → " + status); route();
  } catch(e){ toast("⚠️ " + e.message); }
}
async function adjustStock(id, delta){
  try { await API.patch("/api/admin/inventory/" + id, {delta}); route(); }
  catch(e){ toast("⚠️ " + e.message); }
}
async function toggleAvail(id, available){
  try { await API.patch("/api/admin/products/" + id, {available});
    await loadCatalogue(); route();
  } catch(e){ toast("⚠️ " + e.message); }
}
async function saveSettings(){
  try {
    await API.patch("/api/admin/settings", {
      announcement: $("#setAnnounce").value,
      delivery_fee: $("#setFee").value,
      free_delivery_above: $("#setFree").value});
    await loadCatalogue(); toast("⚙️ Settings saved"); route();
  } catch(e){ toast("⚠️ " + e.message); }
}

async function viewBackend(){
  const [health, docs, history] = await Promise.all([
    API.get("/api/health"), API.get("/api/docs"), API.get("/api/events/history")]);
  $("#app").innerHTML = `${pageHero("Backend Console","ingredients.jpg",
    "Live APIs powering this site. Click any GET endpoint to test it.")}
   <section class="section">
    <div class="kpis">
      <div class="kpi">Status<b>${esc(health.status)}</b></div>
      <div class="kpi">Version<b>${esc(health.version)}</b></div>
      <div class="kpi">Database<b>${esc(health.database)}</b></div>
      <div class="kpi">Uptime<b>${health.uptime_seconds}s</b></div>
      <div class="kpi">Products<b>${health.products}</b></div>
      <div class="kpi">Orders<b>${health.orders}</b></div>
      <div class="kpi">Live Screens<b>${health.live_connections}</b></div>
      <div class="kpi">Endpoints<b>${docs.endpoints.length}</b></div>
    </div>
    <div class="two" style="margin-top:1.4rem">
      <div class="panel"><h3>API Endpoints (${docs.endpoints.length})</h3>
        <div style="max-height:520px;overflow:auto">
        ${docs.endpoints.map(e => `<p class="row spread">
          <span><span class="tag ${e.method==="GET"?"green":"red"}">${e.method}</span>
          <code>${esc(e.path)}</code><br><span class="muted">${esc(e.summary)}</span></span>
          ${e.method === "GET" && !e.path.includes("{")
            ? `<button type="button" class="btn small alt" onclick="testApi('${e.path}')">Test</button>` : ""}
        </p>`).join("")}</div></div>
      <div>
        <div class="panel"><h3>Response Viewer</h3><pre id="apiOut">Click Test on any GET endpoint…</pre></div>
        <div class="panel" style="margin-top:1rem"><h3>⚡ Real-Time Event Feed</h3>
          <div id="eventFeed">${history.items.slice().reverse().map(e =>
            `<p><span class="tag">${esc(e.event)}</span> <span class="muted">${esc(e.at)}</span>
             ${esc(JSON.stringify(e.data))}</p>`).join("") || "<p>No events yet. Place an order!</p>"}</div>
        </div>
      </div>
    </div>
   </section>`;
}
async function testApi(path){
  $("#apiOut").textContent = "GET " + path + " …";
  try {
    const data = await API.get(path);
    $("#apiOut").textContent = JSON.stringify(data, null, 2).slice(0, 6000);
  } catch(e){ $("#apiOut").textContent = "Error: " + e.message; }
}
/* ---------- router ---------- */
async function route(){
  const hash = location.hash.replace(/^#\//, "") || "home";
  const [slug, arg] = hash.split("/");
  try { window.scrollTo(0, 0); } catch(e){}
  const nav = $("#navLinks"); if (nav) nav.classList.remove("open");
  try {
    if (slug === "home") return viewHome();
    if (slug === "menu") return viewMenu();
    if (slug === "best-sellers") {
      const data = await API.get("/api/menu/products?bestseller=1&page_size=500");
      $("#app").innerHTML = `${pageHero("Best Sellers","burger.jpg")}
        <section class="section"><div class="grid">${data.items.map(productCard).join("")}</div></section>`;
      return;
    }
    if (CATEGORY_PAGES[slug]) return viewCategory(slug);
    if (slug === "product") return arg ? viewProduct(arg) : viewMenu();
    if (slug === "cart") return viewCart();
    if (slug === "checkout") return viewCheckout();
    if (slug === "tracking") return viewTracking(arg);
    if (slug === "confirmation") return viewConfirmation(arg);
    if (slug === "reservations") return viewReservations();
    if (slug === "locations") return viewLocations();
    if (slug === "gallery") return viewGallery();
    if (slug === "offers") return viewOffers();
    if (slug === "loyalty") return viewLoyalty();
    if (slug === "reviews") return viewReviews();
    if (slug === "blog") return viewBlog(arg);
    if (slug === "ai-lab") return viewAILab();
    if (slug === "faq") return viewFaq();
    if (slug === "profile") return viewProfile();
    if (slug === "admin") return viewAdmin();
    if (slug === "backend") return viewBackend();
    if (CONTENT[slug]) return viewContent(slug);
    if (slug === "careers") return formPage(slug, "Careers", "chef.jpg",
      "/api/careers/apply",
      [["name","Your Name"],["email","Email","email"],["phone","Mobile"],
       ["subject","Role (Fryer / Rider / Cashier / Manager)"],
       ["body","Tell us about yourself","textarea"]],
      "Join the crunch crew. We reply within 3 working days.");
    if (slug === "franchise") return formPage(slug, "Franchise Opportunities", "interior.jpg",
      "/api/franchise/enquiry",
      [["name","Your Name"],["email","Email","email"],["phone","Mobile"],
       ["subject","City / Area"],["body","Investment budget & space details","textarea"]],
      "Own a Cluck & Crust. Investment from ₹18 lakh, training included.");
    if (slug === "contact") return formPage(slug, "Contact Us", "customers.jpg",
      "/api/contact",
      [["name","Your Name"],["email","Email","email"],["phone","Mobile"],
       ["subject","Subject"],["body","Message","textarea"]],
      "We reply within one working day.");
    $("#app").innerHTML = '<div class="empty">🍗 Page not found. <a href="#/home">Go home</a></div>';
  } catch(e){
    $("#app").innerHTML = `<div class="empty">⚠️ ${esc(e.message)}<br>
      <button type="button" class="btn" onclick="route()">Retry</button></div>`;
  }
}

/* ---------- boot ---------- */
function buildFooter(){
  $("#footPages").innerHTML = PAGES.map(([slug, title], i) =>
    `<a href="#/${slug}">${String(i+1).padStart(2,"0")} ${esc(title)}</a>`).join("");
  $("#footMenu").innerHTML = ["menu","best-sellers","offers","loyalty","tracking"]
    .map(s => { const p = PAGES.find(x => x[0] === s);
      return `<a href="#/${s}">${esc(p[1])}</a>`; }).join("");
  $("#footCompany").innerHTML = ["about","story","careers","franchise","contact","faq","privacy","terms"]
    .map(s => { const p = PAGES.find(x => x[0] === s);
      return `<a href="#/${s}">${esc(p[1])}</a>`; }).join("")
    + '<a href="#/admin">Admin Dashboard</a><a href="#/backend">Backend Console</a>';
}
function bindHeader(){
  const cartBtn = $("#cartBtn"), userBtn = $("#userBtn"),
        burgerBtn = $("#burgerBtn"), themeBtn = $("#themeBtn");
  if (cartBtn) cartBtn.addEventListener("click", openCartDrawer);
  if (userBtn) userBtn.addEventListener("click", () =>
    API.token ? location.hash = "#/profile" : openAuth());
  if (burgerBtn) burgerBtn.addEventListener("click", () => {
    const nav = $("#navLinks"); if (nav) nav.classList.toggle("open");
  });
  if (themeBtn) themeBtn.addEventListener("click", () => {
    document.body.classList.toggle("dark");
    safeStorage.set("cc_theme",
      document.body.classList.contains("dark") ? "dark" : "light");
  });
  if (safeStorage.get("cc_theme") === "dark") document.body.classList.add("dark");
}
/* Hash-click delegation: fixes Streamlit srcdoc fragment behaviour and
   same-page clicks. Every #/ link is handled here, then route() renders. */
document.addEventListener("click", e => {
  const link = e.target.closest ? e.target.closest('a[href^="#/"]') : null;
  if (!link) return;
  const href = link.getAttribute("href");
  e.preventDefault();
  closeDrawer();
  if (location.hash === href) route();
  else location.hash = href;
});
window.addEventListener("hashchange", route);
window.addEventListener("error", e => {
  console.error(e.error || e.message);
  toast("⚠️ " + (e.message || "Something went wrong. Tap Retry."));
});
/* Export every inline handler explicitly so onclick always resolves. */
Object.assign(window, {
  toast, addToCart, toggleWish, quickAdd, qtyStep, addDetailed,
  cartQty, cartRemove, openCartDrawer, closeDrawer, cancelOrder,
  cancelRes, openAuth, closeModal, advanceOrder, adjustStock,
  toggleAvail, saveSettings, testApi, route, copyCoupon, safeConfirm,
  downloadDocument, issueCreditMemo, filterLocations
});
bindHeader();

(async function boot(){
  try { saveCart(); buildFooter(); } catch(e){ console.error(e); }
  try { await loadCatalogue(); }
  catch(e){ toast("⚠️ Catalogue seed mode: " + e.message); }
  try { await route(); }
  catch(e){
    const app = $("#app");
    if (app) app.innerHTML = '<div class="empty">⚠️ ' + esc(e.message) +
      '<br><button type="button" class="btn" onclick="route()">Retry</button></div>';
  }
  try {
    connectRealtime((name, data) => {
      const slug = location.hash.replace(/^#\//, "").split("/")[0];
      if (name === "order.created") toast("🔔 New order " + data.code + " · " + inr(data.total));
      if (name === "order.status") {
        toast("🛵 Order " + data.code + " → " + String(data.status||"").replace("_", " "));
        if (slug === "tracking" && window._reloadTracking) window._reloadTracking();
      }
      if (name === "reservation.created") toast("🪑 New reservation " + data.code);
      if (name === "inventory.low") toast("⚠️ Low stock: " + data.product + " (" + data.stock + ")");
      if (name === "menu.updated" || name === "settings.updated") loadCatalogue().catch(()=>{});
      if (["admin","backend"].includes(slug) &&
          ["order.created","order.status","reservation.created","payment.paid",
           "review.created","message.created","credit_memo.created"].includes(name)) route();
    });
  } catch(e){ console.error(e); }
})();
