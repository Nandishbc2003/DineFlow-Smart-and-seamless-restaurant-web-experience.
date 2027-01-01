from ..realtime import hub
from ..router import ApiError
from ..utils import one, rows, now, code, current_user, audit, notify

SLOTS = ["12:00","12:30","13:00","13:30","19:00","19:30","20:00","20:30","21:00","21:30"]
CAPACITY_PER_SLOT = 40  # seats per outlet per slot

def outlets(ctx):
    return 200, {"items": rows(ctx.db.execute("SELECT * FROM outlets ORDER BY id")), "slots": SLOTS}

def availability(ctx):
    outlet, date = ctx.query.get("outlet", "Koramangala"), ctx.query.get("date", "")
    result = []
    for slot in SLOTS:
        booked = ctx.db.execute(
            "SELECT COALESCE(SUM(guests),0) n FROM reservations WHERE outlet=? AND date=? AND time=?"
            " AND status='confirmed'", (outlet, date, slot)).fetchone()["n"]
        result.append({"time": slot, "seats_left": max(0, CAPACITY_PER_SLOT - booked)})
    return 200, {"outlet": outlet, "date": date, "slots": result}

def create(ctx):
    user = current_user(ctx)
    ctx.require("name", "phone", "outlet", "date", "time", "guests")
    guests = int(ctx.body["guests"])
    if guests < 1 or guests > 30:
        raise ApiError(422, "bad_guests", "Guests must be 1-30")
    booked = ctx.db.execute(
        "SELECT COALESCE(SUM(guests),0) n FROM reservations WHERE outlet=? AND date=? AND time=?"
        " AND status='confirmed'",
        (ctx.body["outlet"], ctx.body["date"], ctx.body["time"])).fetchone()["n"]
    if booked + guests > CAPACITY_PER_SLOT:
        raise ApiError(409, "slot_full", "That slot is full. Pick another time.")
    rcode = code("RSV")
    ctx.db.execute(
        "INSERT INTO reservations(code,user_id,name,phone,outlet,date,time,guests,notes,created_at)"
        " VALUES(?,?,?,?,?,?,?,?,?,?)",
        (rcode, (user or {}).get("id"), ctx.body["name"], ctx.body["phone"], ctx.body["outlet"],
         ctx.body["date"], ctx.body["time"], guests, ctx.body.get("notes", ""), now()))
    notify(ctx, "Reservation " + rcode, f"{guests} guests at {ctx.body['outlet']}", "reservation")
    audit(ctx, "reservation.create", "reservation", rcode)
    hub.publish("reservation.created", {"code": rcode, "outlet": ctx.body["outlet"]})
    return 201, {"reservation": one(ctx.db.execute(
        "SELECT * FROM reservations WHERE code=?", (rcode,)))}

def list_reservations(ctx):
    user = current_user(ctx, required=True)
    if user["role"] in ("admin", "kitchen"):
        items = rows(ctx.db.execute("SELECT * FROM reservations ORDER BY date, time"))
    else:
        items = rows(ctx.db.execute("SELECT * FROM reservations WHERE user_id=? ORDER BY id DESC",
                                    (user["id"],)))
    return 200, {"items": items}

def update(ctx):
    current_user(ctx, required=True, roles=["admin", "kitchen"])
    status = ctx.body.get("status", "confirmed")
    if status not in ("confirmed", "seated", "completed", "cancelled", "no_show"):
        raise ApiError(422, "bad_status", "Invalid reservation status")
    ctx.db.execute("UPDATE reservations SET status=? WHERE code=?", (status, ctx.params["code"].upper()))
    hub.publish("reservation.status", {"code": ctx.params["code"].upper(), "status": status})
    return 200, {"message": "Reservation updated", "status": status}

def cancel(ctx):
    ctx.db.execute("UPDATE reservations SET status='cancelled' WHERE code=?",
                   (ctx.params["code"].upper(),))
    hub.publish("reservation.status", {"code": ctx.params["code"].upper(), "status": "cancelled"})
    return 200, {"message": "Reservation cancelled"}

def register_routes(r):
    r.get("/api/outlets", outlets, "Outlets + reservation time slots")
    r.get("/api/reservations/availability", availability, "Seats left per slot")
    r.post("/api/reservations", create, "Book a table (capacity checked)")
    r.get("/api/reservations", list_reservations, "My reservations (admin: all)")
    r.patch("/api/reservations/{code}", update, "Admin: seated/completed/no-show")
    r.post("/api/reservations/{code}/cancel", cancel, "Cancel reservation")
