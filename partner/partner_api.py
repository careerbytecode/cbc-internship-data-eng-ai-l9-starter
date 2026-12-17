"""A practice partner API (like an SMS or email provider) that runs on your laptop, so Level 7 needs no account and no money.
It behaves like real partners do: it needs a Bearer token, sometimes fails (503), sometimes says slow down (429 + Retry-After),
remembers Idempotency-Key values, answers GET /v1/rates with an ETag, and sends signed webhooks. Start: start() -> (server, url)."""
import hashlib
import hmac
import json
import threading
from wsgiref.simple_server import WSGIRequestHandler, make_server

TOKEN = "partner-dev-token"           # the dev token; your app reads it from PARTNER_TOKEN
RATES = {"notice": 0.10, "currency": "INR", "per": "message"}


class Quiet(WSGIRequestHandler):
    def log_message(self, *a):
        pass


class Partner:
    def __init__(self, mode="ok"):
        self.mode = mode; self.calls = 0; self.notices = []; self.keys = {}; self.lock = threading.Lock()

    def __call__(self, env, start):
        def send(status, body, extra=()):
            data = json.dumps(body).encode()
            start(f"{status} X", [("Content-Type", "application/json"), ("Content-Length", str(len(data)))] + list(extra))
            return [data]
        path = env.get("PATH_INFO", "/"); method = env.get("REQUEST_METHOD", "GET")
        if env.get("HTTP_AUTHORIZATION", "") != "Bearer " + TOKEN:
            return send(401, {"error": "bad token"})
        if method == "GET" and path == "/v1/rates":
            etag = '"' + hashlib.sha256(json.dumps(RATES, sort_keys=True).encode()).hexdigest()[:16] + '"'
            if env.get("HTTP_IF_NONE_MATCH") == etag:
                start("304 Not Modified", [("ETag", etag)]); return [b""]
            return send(200, RATES, [("ETag", etag)])
        if method == "POST" and path == "/v1/notify":
            with self.lock:
                self.calls += 1; n = self.calls
                if self.mode == "flaky" and n % 3 == 1:
                    return send(503, {"error": "busy, try again"})
                if self.mode == "limit" and n % 4 == 0:
                    return send(429, {"error": "slow down"}, [("Retry-After", "0.05")])
                size = int(env.get("CONTENT_LENGTH") or 0)
                body = json.loads(env["wsgi.input"].read(size) or b"{}")
                key = env.get("HTTP_IDEMPOTENCY_KEY", "")
                if key and key in self.keys:
                    return send(200, {"id": self.keys[key], "again": True})
                nid = f"n{len(self.notices) + 1}"; self.notices.append(dict(body, id=nid))
                if key:
                    self.keys[key] = nid
                return send(200, {"id": nid})
        return send(404, {"error": "no such route"})


def start(mode="ok"):
    """Start the practice partner on a free port. Returns (server, base_url, partner)."""
    p = Partner(mode); s = make_server("127.0.0.1", 0, p, handler_class=Quiet)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f"http://127.0.0.1:{s.server_port}", p


def sign(secret, body):
    """How the partner signs a webhook: hex HMAC-SHA256 of the raw body with the shared secret."""
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
