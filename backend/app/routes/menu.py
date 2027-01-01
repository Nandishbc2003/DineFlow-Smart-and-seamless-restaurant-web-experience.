from ..router import ApiError
from ..utils import one, rows, current_user, audit, paginate
from ..services import quote
from ..realtime import hub

def categories(ctx):
    cats = rows(ctx.db.execute("SELECT * FROM categories ORDER BY sort"))
    for c in cats:
        c["count"] = ctx.db.execute(
            "SELECT COUNT(*) n FROM products WHERE category=?", (c["slug"],)).fetchone()["n"]
    return 200, {"items": cats}

def products(ctx):
    q, args = "SELECT * FROM products WHERE 1=1", []
    if ctx.query.get("category"):
        q += " AND category=?"; args.append(ctx.query["category"])
    if ctx.query.get("search"):
        q += " AND (name LIKE ? OR description LIKE ?)"
        args += [f"%{ctx.query['search']}%"] * 2
    if ctx.query.get("veg") == "1": q += " AND veg=1"
    if ctx.query.get("bestseller") == "1": q += " AND bestseller=1"
    if ctx.query.get("min_spice"):
        q += " AND spice>=?"; args.append(int(ctx.query["min_spice"]))
    if ctx.query.get("max_price"):
        q += " AND price<=?"; args.append(float(ctx.query["max_price"]))
    sort = {"price_asc": "price ASC", "price_desc": "price DESC",
            "rating": "rating DESC", "name": "name ASC"}.get(ctx.query.get("sort"), "bestseller DESC, rating DESC")
    items = rows(ctx.db.execute(q + f" ORDER BY {sort}", args))
    return 200, paginate(ctx, items)

def product_detail(ctx):
    p = one(ctx.db.execute("SELECT * FROM products WHERE id=?", (ctx.params["id"],)))
    if not p: raise ApiError(404, "not_found", "Product not found")
    related = rows(ctx.db.execute(
        "SELECT * FROM products WHERE category=? AND id!=? LIMIT 4", (p["category"], p["id"])))
    reviews = rows(ctx.db.execute(
        "SELECT * FROM reviews WHERE product_id=? AND approved=1 ORDER BY id DESC", (p["id"],)))
    return 200, {"product": p, "related": related, "reviews": reviews}

def cart_quote(ctx):
    user = current_user(ctx)
    result = quote(ctx.db, ctx.body.get("items", []), ctx.body.get("coupon", ""),
                   ctx.body.get("points", 0), ctx.body.get("fulfilment", "delivery"), user)
    return 200, result

def coupons(ctx):
    return 200, {"items": rows(ctx.db.execute("SELECT * FROM coupons WHERE active=1"))}

def validate_coupon(ctx):
    ctx.require("code")
    c = one(ctx.db.execute("SELECT * FROM coupons WHERE code=? AND active=1",
                           (ctx.body["code"].upper(),)))
    if not c: raise ApiError(422, "invalid_coupon", "Coupon not found")
    return 200, {"coupon": c}

# --- Admin product management ---
def product_create(ctx):
    current_user(ctx, required=True, roles=["admin"])
    ctx.require("name", "category", "price")
    b = ctx.body
    cur = ctx.db.execute(
        "INSERT INTO products(name,category,price,mrp,description,image,spice,veg,bestseller,stock,created_at)"
        " VALUES(?,?,?,?,?,?,?,?,?,?,datetime('now'))",
        (b["name"], b["category"], b["price"], b.get("mrp", b["price"]), b.get("description", ""),
         b.get("image", "fried-chicken.jpg"), b.get("spice", 0), b.get("veg", 0),
         b.get("bestseller", 0), b.get("stock", 50)))
    audit(ctx, "product.create", "product", cur.lastrowid, b)
    hub.publish("menu.updated", {"product_id": cur.lastrowid})
    return 201, {"product": one(ctx.db.execute("SELECT * FROM products WHERE id=?", (cur.lastrowid,)))}

def product_update(ctx):
    current_user(ctx, required=True, roles=["admin"])
    allowed = {"name","price","mrp","description","image","spice","veg","bestseller","available","stock","category"}
    updates = {k: v for k, v in ctx.body.items() if k in allowed}
    if not updates: raise ApiError(422, "no_fields", "Nothing to update")
    sql = ", ".join(f"{k}=?" for k in updates)
    ctx.db.execute(f"UPDATE products SET {sql} WHERE id=?", (*updates.values(), ctx.params["id"]))
    audit(ctx, "product.update", "product", ctx.params["id"], updates)
    hub.publish("menu.updated", {"product_id": int(ctx.params["id"])})
    return 200, {"product": one(ctx.db.execute("SELECT * FROM products WHERE id=?", (ctx.params["id"],)))}

def product_delete(ctx):
    current_user(ctx, required=True, roles=["admin"])
    ctx.db.execute("DELETE FROM products WHERE id=?", (ctx.params["id"],))
    audit(ctx, "product.delete", "product", ctx.params["id"])
    hub.publish("menu.updated", {"deleted": int(ctx.params["id"])})
    return 200, {"message": "Product deleted"}

def register_routes(r):
    r.get("/api/menu/categories", categories, "Categories with product counts")
    r.get("/api/menu/products", products, "Search/filter/sort/paginate products")
    r.get("/api/menu/products/{id}", product_detail, "Product + related + reviews")
    r.post("/api/cart/quote", cart_quote, "Server-side cart pricing (GST, delivery, coupon, points)")
    r.get("/api/coupons", coupons, "Active coupons")
    r.post("/api/coupons/validate", validate_coupon, "Validate a coupon code")
    r.post("/api/admin/products", product_create, "Admin: create product")
    r.patch("/api/admin/products/{id}", product_update, "Admin: edit price/stock/availability")
    r.delete("/api/admin/products/{id}", product_delete, "Admin: delete product")
