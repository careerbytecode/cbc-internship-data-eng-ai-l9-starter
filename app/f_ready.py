"""Ready check: GET /ready says 200 only when the database answers and every setting is there; else 503 with the missing names (never values)."""
from app import config

METHOD, PATH, NEED_KEY = "GET", "/ready", False


def handle(ctx, query, body):
    try:
        ctx["store"].db.execute("SELECT 1").fetchone(); db = True
    except Exception:
        db = False
    miss = config.missing()
    ok = db and not miss
    return (200 if ok else 503), {"ready": ok, "database": db, "missing": miss}, "application/json"
