"""HTTP server: JSON API + static frontend + SSE real-time, stdlib only."""
import json, mimetypes, os, queue, secrets, time
from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

from .config import FRONTEND_DIR, HOST, PORT, CORS_ORIGIN
from .database import connect, init_db
from .realtime import hub
from .router import Router, Context, ApiError
from .routes import auth, menu, orders, reservations, content, admin, system, ai, documents

router = Router()
for module in (system, auth, menu, orders, reservations, content, admin, ai, documents):
    module.register_routes(router)
system.ROUTER = router

_hits = defaultdict(deque)  # simple per-IP rate limit: 300 req / minute

def rate_limited(ip):
    now = time.time()
    bucket = _hits[ip]
    while bucket and bucket[0] < now - 60:
        bucket.popleft()
    bucket.append(now)
    return len(bucket) > 300

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "CluckCrust/2.0"

    def log_message(self, fmt, *args):
        print(f"[{time.strftime('%H:%M:%S')}] {self.address_string()} {fmt % args}")

    # ---- helpers ----
    def send_json(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", CORS_ORIGIN)
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,PATCH,PUT,DELETE,OPTIONS")
        self.send_header("X-Request-Id", secrets.token_hex(6))
        self.end_headers()
        self.wfile.write(body)

    def send_binary(self, status, body, filename, content_type="application/pdf"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Access-Control-Allow-Origin", CORS_ORIGIN)
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,PATCH,PUT,DELETE,OPTIONS")
        self.send_header("Access-Control-Expose-Headers", "Content-Disposition")
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > 1_000_000:
            raise ApiError(413, "too_large", "Body over 1 MB")
        raw = self.rfile.read(length) if length else b""
        if not raw:
            return {}
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            raise ApiError(400, "bad_json", "Request body must be valid JSON")

    # ---- verbs ----
    def do_OPTIONS(self):
        self.send_json(204, {})

    def do_GET(self): self.handle_all()
    def do_POST(self): self.handle_all()
    def do_PATCH(self): self.handle_all()
    def do_PUT(self): self.handle_all()
    def do_DELETE(self): self.handle_all()

    def handle_all(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        query = {k: v[0] for k, v in parse_qs(parsed.query).items()}
        try:
            if rate_limited(self.client_address[0]):
                raise ApiError(429, "rate_limited", "Too many requests, slow down")
            if path == "/api/events" and self.command == "GET":
                return self.stream_events()
            if path.startswith("/api/"):
                return self.handle_api(path, query)
            return self.serve_static(path)
        except ApiError as e:
            self.send_json(e.status, {"error": {"code": e.code, "message": e.message}})
        except BrokenPipeError:
            pass
        except Exception as e:  # never leak stack traces to clients
            print("ERROR", repr(e))
            self.send_json(500, {"error": {"code": "server_error", "message": "Something went wrong"}})

    def handle_api(self, path, query):
        handler, params = router.match(self.command, path)
        if not handler:
            raise ApiError(404, "not_found", f"No route {self.command} {path}. See /api/docs")
        body = self.read_body() if self.command in ("POST", "PATCH", "PUT") else {}
        headers = {k.lower(): v for k, v in self.headers.items()}
        db = connect()
        try:
            ctx = Context(self.command, path, query, body, headers, params, db)
            status, payload = handler(ctx)
            db.commit()
            if isinstance(payload, dict) and "_binary" in payload:
                self.send_binary(status, payload["_binary"],
                                 payload.get("_filename", "download.pdf"),
                                 payload.get("_content_type", "application/pdf"))
            else:
                self.send_json(status, payload)
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def stream_events(self):
        q = hub.subscribe()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("Access-Control-Allow-Origin", CORS_ORIGIN)
        self.end_headers()
        try:
            self.wfile.write(hub.format({"event": "connected",
                                          "data": {"live": hub.online}}))
            self.wfile.flush()
            while True:
                try:
                    payload = q.get(timeout=20)
                    self.wfile.write(hub.format(payload))
                except queue.Empty:
                    self.wfile.write(b": heartbeat\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            hub.unsubscribe(q)

    def serve_static(self, path):
        if path == "/":
            path = "/index.html"
        target = os.path.normpath(os.path.join(FRONTEND_DIR, path.lstrip("/")))
        if not target.startswith(FRONTEND_DIR) or not os.path.isfile(target):
            target = os.path.join(FRONTEND_DIR, "index.html")  # SPA fallback
        with open(target, "rb") as f:
            body = f.read()
        self.send_response(200)
        self.send_header("Content-Type",
                         mimetypes.guess_type(target)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "public, max-age=3600"
                         if "/assets/" in target else "no-cache")
        self.end_headers()
        self.wfile.write(body)

def make_server(host=HOST, port=PORT):
    init_db()
    return ThreadingHTTPServer((host, port), Handler)

def main():
    server = make_server()
    print(f"Cluck & Crust running at http://localhost:{PORT}")
    print(f"API catalogue:  http://localhost:{PORT}/api/docs")
    print(f"Health check:   http://localhost:{PORT}/api/health")
    print("Admin login: admin@cluckandcrust.in / admin123")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")

if __name__ == "__main__":
    main()
