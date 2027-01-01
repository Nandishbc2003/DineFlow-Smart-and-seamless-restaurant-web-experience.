import os, sqlite3
from .config import DATABASE_PATH
from .security import hash_password
from .seed_data import CATEGORIES, PRODUCTS, COUPONS, OUTLETS, BLOG
from .utils import now

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
 id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, phone TEXT DEFAULT '',
 password_hash TEXT, role TEXT DEFAULT 'customer', loyalty_points INTEGER DEFAULT 0,
 address TEXT DEFAULT '', created_at TEXT);
CREATE TABLE IF NOT EXISTS categories(slug TEXT PRIMARY KEY, name TEXT, sort INTEGER);
CREATE TABLE IF NOT EXISTS products(
 id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL, mrp REAL,
 description TEXT, image TEXT, spice INTEGER DEFAULT 0, veg INTEGER DEFAULT 0,
 bestseller INTEGER DEFAULT 0, rating REAL DEFAULT 4.5, available INTEGER DEFAULT 1,
 stock INTEGER DEFAULT 100, created_at TEXT);
CREATE TABLE IF NOT EXISTS coupons(
 code TEXT PRIMARY KEY, kind TEXT, value REAL, max_discount REAL, min_order REAL,
 description TEXT, active INTEGER DEFAULT 1, used_count INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS orders(
 id INTEGER PRIMARY KEY, code TEXT UNIQUE, user_id INTEGER, customer_name TEXT,
 phone TEXT, email TEXT, address TEXT, outlet TEXT, fulfilment TEXT DEFAULT 'delivery',
 items_json TEXT, subtotal REAL, discount REAL, gst REAL, delivery_fee REAL,
 points_redeemed INTEGER DEFAULT 0, total REAL, coupon TEXT DEFAULT '',
 payment_method TEXT, payment_status TEXT DEFAULT 'pending',
 status TEXT DEFAULT 'confirmed', eta_minutes INTEGER DEFAULT 35,
 notes TEXT DEFAULT '', rider TEXT DEFAULT '', created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS payments(
 id INTEGER PRIMARY KEY, order_code TEXT, provider TEXT, provider_order_id TEXT,
 provider_payment_id TEXT DEFAULT '', amount REAL, method TEXT,
 status TEXT DEFAULT 'created', signature TEXT DEFAULT '', created_at TEXT);
CREATE TABLE IF NOT EXISTS reservations(
 id INTEGER PRIMARY KEY, code TEXT UNIQUE, user_id INTEGER, name TEXT, phone TEXT,
 outlet TEXT, date TEXT, time TEXT, guests INTEGER, notes TEXT DEFAULT '',
 status TEXT DEFAULT 'confirmed', created_at TEXT);
CREATE TABLE IF NOT EXISTS reviews(
 id INTEGER PRIMARY KEY, user_id INTEGER, name TEXT, rating INTEGER, title TEXT,
 body TEXT, product_id INTEGER, approved INTEGER DEFAULT 1, created_at TEXT);
CREATE TABLE IF NOT EXISTS wishlist(user_id INTEGER, product_id INTEGER, PRIMARY KEY(user_id,product_id));
CREATE TABLE IF NOT EXISTS loyalty_ledger(
 id INTEGER PRIMARY KEY, user_id INTEGER, points INTEGER, reason TEXT, order_code TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS blog_posts(
 id INTEGER PRIMARY KEY, title TEXT, excerpt TEXT, body TEXT, slug TEXT UNIQUE,
 published INTEGER DEFAULT 1, created_at TEXT);
CREATE TABLE IF NOT EXISTS messages(
 id INTEGER PRIMARY KEY, kind TEXT, name TEXT, email TEXT, phone TEXT DEFAULT '',
 subject TEXT DEFAULT '', body TEXT, meta_json TEXT DEFAULT '{}',
 status TEXT DEFAULT 'new', created_at TEXT);
CREATE TABLE IF NOT EXISTS outlets(
 id INTEGER PRIMARY KEY, name TEXT, address TEXT, phone TEXT, hours TEXT,
 area TEXT DEFAULT '', pincode TEXT DEFAULT '', zone TEXT DEFAULT '',
 landmark TEXT DEFAULT '', website_url TEXT DEFAULT '', maps_url TEXT DEFAULT '',
 status TEXT DEFAULT 'Open', open_now INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS credit_memos(
 id INTEGER PRIMARY KEY, code TEXT UNIQUE, order_code TEXT, user_id INTEGER,
 customer_name TEXT, email TEXT DEFAULT '', phone TEXT DEFAULT '',
 amount REAL, reason TEXT, status TEXT DEFAULT 'issued',
 issued_by TEXT DEFAULT '', created_at TEXT);
CREATE TABLE IF NOT EXISTS notifications(
 id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT, body TEXT, kind TEXT,
 is_read INTEGER DEFAULT 0, created_at TEXT);
CREATE TABLE IF NOT EXISTS audit_log(
 id INTEGER PRIMARY KEY, actor TEXT, action TEXT, entity TEXT, entity_id TEXT,
 details TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
"""

def connect():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

OUTLET_COLUMNS = {
    "area": "TEXT DEFAULT ''", "pincode": "TEXT DEFAULT ''",
    "zone": "TEXT DEFAULT ''", "landmark": "TEXT DEFAULT ''",
    "website_url": "TEXT DEFAULT ''", "maps_url": "TEXT DEFAULT ''",
    "status": "TEXT DEFAULT 'Open'",
}

def migrate(conn):
    cols = {r["name"] for r in conn.execute("PRAGMA table_info(outlets)")}
    for name, ddl in OUTLET_COLUMNS.items():
        if name not in cols:
            conn.execute(f"ALTER TABLE outlets ADD COLUMN {name} {ddl}")

def sync_catalogue(conn):
    """Add the 400 expansion dishes + 40 outlets to an existing database
    without deleting orders, users or admin edits. Safe on every boot."""
    ts = now()
    for i, (slug, name) in enumerate(CATEGORIES):
        conn.execute("INSERT INTO categories VALUES(?,?,?) "
                     "ON CONFLICT(slug) DO UPDATE SET name=excluded.name, sort=excluded.sort",
                     (slug, name, i))
    existing = {r["name"] for r in conn.execute("SELECT name FROM products")}
    for i, (name, cat, price, mrp, spice, veg, best, img, desc) in enumerate(PRODUCTS):
        if name not in existing:
            conn.execute(
                "INSERT INTO products(name,category,price,mrp,description,image,spice,veg,"
                "bestseller,rating,stock,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (name, cat, price, mrp, desc, img, spice, veg, best,
                 round(4.2 + (i % 8) * 0.1, 1), 40 + (i * 7) % 90, ts))
    for outlet in OUTLETS:
        row = conn.execute("SELECT id FROM outlets WHERE name=?", (outlet[0],)).fetchone()
        if row:
            conn.execute(
                "UPDATE outlets SET address=?,phone=?,hours=?,area=?,pincode=?,zone=?,"
                "landmark=?,website_url=?,maps_url=?,status=? WHERE id=?",
                (*outlet[1:], row["id"]))
        else:
            conn.execute(
                "INSERT INTO outlets(name,address,phone,hours,area,pincode,zone,landmark,"
                "website_url,maps_url,status) VALUES(?,?,?,?,?,?,?,?,?,?,?)", outlet)
    for key, value in {"gstin": "29AAKCC0000A1Z5 (update in Admin settings)",
                       "fssai": "11227000000000 (update in Admin settings)"}.items():
        conn.execute("INSERT OR IGNORE INTO settings VALUES(?,?)", (key, value))

def init_db():
    conn = connect()
    conn.executescript(SCHEMA)
    migrate(conn)
    if conn.execute("SELECT COUNT(*) c FROM products").fetchone()["c"] == 0:
        seed(conn)
    sync_catalogue(conn)
    conn.commit(); conn.close()

def seed(conn):
    ts = now()
    conn.executemany("INSERT INTO categories VALUES(?,?,?)",
                     [(s, n, i) for i, (s, n) in enumerate(CATEGORIES)])
    for i, (name, cat, price, mrp, spice, veg, best, img, desc) in enumerate(PRODUCTS):
        conn.execute(
            "INSERT INTO products(name,category,price,mrp,description,image,spice,veg,"
            "bestseller,rating,stock,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (name, cat, price, mrp, desc, img, spice, veg, best,
             round(4.2 + (i % 8) * 0.1, 1), 40 + (i * 7) % 90, ts))
    conn.executemany("INSERT INTO coupons(code,kind,value,max_discount,min_order,description)"
                     " VALUES(?,?,?,?,?,?)", COUPONS)
    conn.executemany("INSERT INTO outlets(name,address,phone,hours,area,pincode,zone,landmark,website_url,maps_url,status) VALUES(?,?,?,?,?,?,?,?,?,?,?)", OUTLETS)
    for title, excerpt, slug in BLOG:
        conn.execute("INSERT INTO blog_posts(title,excerpt,body,slug,created_at) VALUES(?,?,?,?,?)",
                     (title, excerpt, excerpt + " Full story from the Cluck & Crust kitchen.", slug, ts))
    users = [
        ("Admin", "admin@cluckandcrust.in", "9999999999", "admin123", "admin", 0),
        ("Kitchen Lead", "kitchen@cluckandcrust.in", "9999999998", "kitchen123", "kitchen", 0),
        ("Demo Customer", "demo@cluckandcrust.in", "9876543210", "demo123", "customer", 240),
    ]
    for name, email, phone, pw, role, pts in users:
        conn.execute("INSERT INTO users(name,email,phone,password_hash,role,loyalty_points,created_at)"
                     " VALUES(?,?,?,?,?,?,?)", (name, email, phone, hash_password(pw), role, pts, ts))
    settings = {"announcement": "CRISPY20: 20% off Rs.299+ | Free delivery above Rs.499",
                "delivery_fee": "49", "free_delivery_above": "499", "gst_percent": "5",
                "restaurant_name": "CLUCK & CRUST", "city": "Bengaluru",
                "phone": "+91 80 4719 1000", "whatsapp": "918047191000",
                "gstin": "29AAKCC0000A1Z5 (update in Admin settings)",
                "fssai": "11227000000000 (update in Admin settings)"}
    conn.executemany("INSERT INTO settings VALUES(?,?)", list(settings.items()))
    conn.execute("INSERT INTO reviews(name,rating,title,body,created_at) VALUES(?,?,?,?,?)",
                 ("Priya S.", 5, "Crunch you can hear", "The volcano drumsticks are dangerously good.", ts))
    conn.execute("INSERT INTO reviews(name,rating,title,body,created_at) VALUES(?,?,?,?,?)",
                 ("Rohan M.", 5, "Best burger in Koramangala", "Double Crunch with cheese dip. Enough said.", ts))
