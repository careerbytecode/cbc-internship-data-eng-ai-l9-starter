"""Version 2 of your app: the v1.1 app plus every feature file app/f_*.py (each file adds one route). Nothing to install.
Run it: python -m app.serve2 (PORT and APP_KEY come from the environment). Test it: from app.v2 import make_app2."""
import importlib
import json
import os
import pkgutil
from urllib.parse import parse_qs

import app as _pkg
from app.auth import RateLimit, key_hash, key_ok
from app.obs import timer
from app.web import MAX_BODY, make_app


def features():
    """Every feature module app/f_*.py, sorted by name. A feature has METHOD, PATH, NEED_KEY and handle(ctx, query, body)."""
    names = sorted(m.name for m in pkgutil.iter_modules(_pkg.__path__) if m.name.startswith("f_"))
    return [importlib.import_module("app." + n) for n in names]


def make_app2(db_path=None, keys=None, per_minute=30, clock=None):
    base = make_app(db_path, keys, per_minute, clock)
    raw_keys = keys if keys is not None else [k for k in os.environ.get("APP_KEY", "").split(",") if k]
    hashes = [key_hash(k) for k in raw_keys]; limit = RateLimit(per_minute, clock)
    routes = {(m.METHOD, m.PATH): m for m in features()}
    ctx = {"store": base.store, "routes": routes}

    def send(start, status, body, ctype="application/json"):
        data = (json.dumps(body) if ctype == "application/json" else body).encode("utf-8")
        start(f"{status} {'OK' if status < 400 else 'Error'}", [("Content-Type", ctype + "; charset=utf-8"), ("Content-Length", str(len(data))),
                                                                 ("X-Content-Type-Options", "nosniff")])
        return [data], status

    def app(env, start):
        method = env.get("REQUEST_METHOD", "GET"); path = env.get("PATH_INFO", "/"); qs = env.get("QUERY_STRING", "")
        if "?" in path:
            path, qs = path.split("?", 1)
        m = routes.get((method, path))
        if m is None:
            env = dict(env, PATH_INFO=path)
            return base(env, start)          # every v1 route works as before
        done = timer()
        try:
            size = int(env.get("CONTENT_LENGTH") or 0)
            if size > MAX_BODY:
                out, status = send(start, 413, {"error": f"body too big (max {MAX_BODY} bytes)"})
            elif m.NEED_KEY and not key_ok(env.get("HTTP_X_API_KEY", ""), hashes):
                out, status = send(start, 401, {"error": "send your API key in the X-API-Key header"})
            elif m.NEED_KEY and not limit.allow(key_hash(env.get("HTTP_X_API_KEY", ""))):
                out, status = send(start, 429, {"error": "too many calls, wait a minute"})
            else:
                body = env["wsgi.input"].read(size) if size else b""
                query = {k: v[0] for k, v in parse_qs(qs).items()}
                hdrs = {k[5:].replace('_', '-').title(): v for k, v in env.items() if k.startswith('HTTP_')}   # v2.2: features can read request headers
                status, res, ctype = m.handle(dict(ctx, headers=hdrs), query, body)
                out, status = send(start, status, res, ctype)
        except Exception:                     # never show a stack trace to a user
            out, status = send(start, 500, {"error": "something went wrong, it is logged"})
        base.metrics.record(method, path, status, done())
        return out

    app.metrics = base.metrics; app.store = base.store; app.routes = routes
    return app
