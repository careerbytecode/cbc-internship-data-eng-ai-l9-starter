"""Webhook: POST /hooks/partner receives events from the partner. Only a correct X-Signature (HMAC-SHA256 of the body with WEBHOOK_SECRET) is accepted; an event id seen before is ignored (no double work)."""
import hashlib
import hmac
import json

from app import config

METHOD, PATH, NEED_KEY = "POST", "/hooks/partner", False


def handle(ctx, query, body):
    secret = config.get("WEBHOOK_SECRET")
    sig = (ctx.get("headers") or {}).get("X-Signature", "")
    good = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest() if secret else ""
    if not secret or not hmac.compare_digest(sig, good):
        return 401, {"error": "bad signature"}, "application/json"
    try:
        ev = json.loads(body)
        eid = str(ev["id"]); kind = str(ev["type"])
    except (ValueError, KeyError, TypeError):
        return 400, {"error": "send JSON with id and type"}, "application/json"
    db = ctx["store"].db
    db.execute("CREATE TABLE IF NOT EXISTS hooks (eid TEXT PRIMARY KEY, kind TEXT)")
    seen = db.execute("SELECT 1 FROM hooks WHERE eid = ?", (eid,)).fetchone() is not None
    if not seen:
        db.execute("INSERT INTO hooks (eid, kind) VALUES (?, ?)", (eid, kind)); db.commit()
    return 200, {"ok": True, "again": seen}, "application/json"
