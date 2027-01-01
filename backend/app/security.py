import base64, hashlib, hmac, json, os, time
from .config import SECRET_KEY, TOKEN_HOURS

def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def _unb64(data: str) -> bytes:
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))

def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return f"pbkdf2_sha256$200000${_b64(salt)}${_b64(digest)}"

def verify_password(password: str, stored: str) -> bool:
    try:
        _, rounds, salt, digest = stored.split("$")
        calc = hashlib.pbkdf2_hmac("sha256", password.encode(), _unb64(salt), int(rounds))
        return hmac.compare_digest(_b64(calc), digest)
    except Exception:
        return False

def create_token(user: dict) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {"sub": user["id"], "email": user["email"], "role": user["role"],
               "name": user["name"], "exp": int(time.time()) + TOKEN_HOURS * 3600,
               "iat": int(time.time())}
    signing = f"{_b64(json.dumps(header).encode())}.{_b64(json.dumps(payload).encode())}"
    sig = hmac.new(SECRET_KEY.encode(), signing.encode(), hashlib.sha256).digest()
    return f"{signing}.{_b64(sig)}"

def decode_token(token: str):
    try:
        head, payload, sig = token.split(".")
        signing = f"{head}.{payload}"
        expected = _b64(hmac.new(SECRET_KEY.encode(), signing.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(expected, sig):
            return None
        data = json.loads(_unb64(payload))
        if data.get("exp", 0) < time.time():
            return None
        return data
    except Exception:
        return None

def razorpay_signature(order_id: str, payment_id: str, secret: str) -> str:
    return hmac.new(secret.encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()
