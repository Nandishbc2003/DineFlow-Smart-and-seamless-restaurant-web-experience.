import json
from ..realtime import hub
from ..router import ApiError
from ..utils import one, rows, now, current_user, audit, notify

def reviews_list(ctx):
    q = "SELECT * FROM reviews WHERE approved=1"
    if ctx.query.get("min_rating"):
        q += f" AND rating>={int(ctx.query['min_rating'])}"
    items = rows(ctx.db.execute(q + " ORDER BY id DESC LIMIT 100"))
    avg = ctx.db.execute("SELECT AVG(rating) a, COUNT(*) n FROM reviews WHERE approved=1").fetchone()
    return 200, {"items": items, "average": round(avg["a"] or 0, 2), "count": avg["n"]}

def review_create(ctx):
    user = current_user(ctx)
    ctx.require("name", "rating", "body")
    rating = int(ctx.body["rating"])
    if rating < 1 or rating > 5:
        raise ApiError(422, "bad_rating", "Rating must be 1-5")
    cur = ctx.db.execute(
        "INSERT INTO reviews(user_id,name,rating,title,body,product_id,created_at) VALUES(?,?,?,?,?,?,?)",
        ((user or {}).get("id"), ctx.body["name"], rating, ctx.body.get("title", ""),
         ctx.body["body"], ctx.body.get("product_id"), now()))
    hub.publish("review.created", {"id": cur.lastrowid, "rating": rating})
    return 201, {"review": one(ctx.db.execute("SELECT * FROM reviews WHERE id=?", (cur.lastrowid,)))}

def review_moderate(ctx):
    current_user(ctx, required=True, roles=["admin"])
    if ctx.body.get("action") == "delete":
        ctx.db.execute("DELETE FROM reviews WHERE id=?", (ctx.params["id"],))
    else:
        ctx.db.execute("UPDATE reviews SET approved=? WHERE id=?",
                       (1 if ctx.body.get("approved", True) else 0, ctx.params["id"]))
    audit(ctx, "review.moderate", "review", ctx.params["id"], ctx.body)
    return 200, {"message": "Review updated"}

def blog_list(ctx):
    return 200, {"items": rows(ctx.db.execute(
        "SELECT * FROM blog_posts WHERE published=1 ORDER BY id DESC"))}

def blog_detail(ctx):
    post = one(ctx.db.execute("SELECT * FROM blog_posts WHERE slug=?", (ctx.params["slug"],)))
    if not post: raise ApiError(404, "not_found", "Post not found")
    return 200, {"post": post}

def blog_create(ctx):
    current_user(ctx, required=True, roles=["admin"])
    ctx.require("title", "body")
    slug = "-".join(ctx.body["title"].lower().split())[:60]
    cur = ctx.db.execute(
        "INSERT INTO blog_posts(title,excerpt,body,slug,created_at) VALUES(?,?,?,?,?)",
        (ctx.body["title"], ctx.body.get("excerpt", ctx.body["body"][:120]),
         ctx.body["body"], slug, now()))
    return 201, {"post": one(ctx.db.execute("SELECT * FROM blog_posts WHERE id=?", (cur.lastrowid,)))}

def message_create(kind):
    def handler(ctx):
        ctx.require("name", "email")
        cur = ctx.db.execute(
            "INSERT INTO messages(kind,name,email,phone,subject,body,meta_json,created_at)"
            " VALUES(?,?,?,?,?,?,?,?)",
            (kind, ctx.body["name"], ctx.body["email"], ctx.body.get("phone", ""),
             ctx.body.get("subject", kind.title()), ctx.body.get("body", ctx.body.get("message", "")),
             json.dumps({k: v for k, v in ctx.body.items()
                         if k not in ("name","email","phone","subject","body","message")}), now()))
        notify(ctx, f"New {kind} enquiry", ctx.body["name"], kind)
        hub.publish("message.created", {"kind": kind, "id": cur.lastrowid})
        return 201, {"message": f"Thanks {ctx.body['name']}, we received your {kind} request.",
                     "id": cur.lastrowid}
    return handler

def messages_list(ctx):
    current_user(ctx, required=True, roles=["admin"])
    q = "SELECT * FROM messages"
    if ctx.query.get("kind"):
        items = rows(ctx.db.execute(q + " WHERE kind=? ORDER BY id DESC", (ctx.query["kind"],)))
    else:
        items = rows(ctx.db.execute(q + " ORDER BY id DESC"))
    return 200, {"items": items}

def message_update(ctx):
    current_user(ctx, required=True, roles=["admin"])
    ctx.db.execute("UPDATE messages SET status=? WHERE id=?",
                   (ctx.body.get("status", "done"), ctx.params["id"]))
    return 200, {"message": "Updated"}

def register_routes(r):
    r.get("/api/reviews", reviews_list, "Approved reviews + average rating")
    r.post("/api/reviews", review_create, "Submit a review")
    r.patch("/api/admin/reviews/{id}", review_moderate, "Admin: approve/hide/delete review")
    r.get("/api/blog", blog_list, "Published blog posts")
    r.get("/api/blog/{slug}", blog_detail, "Single blog post")
    r.post("/api/admin/blog", blog_create, "Admin: publish blog post")
    r.post("/api/contact", message_create("contact"), "Contact form")
    r.post("/api/newsletter", message_create("newsletter"), "Newsletter signup")
    r.post("/api/careers/apply", message_create("careers"), "Job application")
    r.post("/api/franchise/enquiry", message_create("franchise"), "Franchise enquiry")
    r.get("/api/admin/messages", messages_list, "Admin: all enquiries")
    r.patch("/api/admin/messages/{id}", message_update, "Admin: mark enquiry done")
