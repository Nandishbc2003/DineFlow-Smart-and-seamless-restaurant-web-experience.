"""Tiny explicit router. Handlers receive a Context and return (status, dict)."""
import re

class ApiError(Exception):
    def __init__(self, status, code, message):
        self.status, self.code, self.message = status, code, message

class Context:
    def __init__(self, method, path, query, body, headers, params, db):
        self.method, self.path, self.query = method, path, query
        self.body = body or {}
        self.headers = headers
        self.params = params
        self.db = db
        self.user = None  # filled by auth guard helpers

    def require(self, *fields):
        missing = [f for f in fields if self.body.get(f) in (None, "")]
        if missing:
            raise ApiError(422, "validation_error", f"Missing fields: {', '.join(missing)}")

class Router:
    def __init__(self):
        self.routes = []  # (method, regex, pattern, handler, summary)

    def add(self, method, pattern, handler, summary=""):
        regex = re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", pattern)
        self.routes.append((method, re.compile(f"^{regex}$"), pattern, handler, summary))

    def get(self, p, h, s=""): self.add("GET", p, h, s)
    def post(self, p, h, s=""): self.add("POST", p, h, s)
    def patch(self, p, h, s=""): self.add("PATCH", p, h, s)
    def put(self, p, h, s=""): self.add("PUT", p, h, s)
    def delete(self, p, h, s=""): self.add("DELETE", p, h, s)

    def match(self, method, path):
        allowed = []
        for m, regex, pattern, handler, summary in self.routes:
            found = regex.match(path)
            if found:
                if m == method:
                    return handler, found.groupdict()
                allowed.append(m)
        if allowed:
            raise ApiError(405, "method_not_allowed", f"Allowed: {', '.join(sorted(set(allowed)))}")
        return None, {}

    def catalogue(self):
        return [{"method": m, "path": p, "summary": s} for m, _, p, _, s in self.routes]
