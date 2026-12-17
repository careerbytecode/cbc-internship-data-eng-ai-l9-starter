"""F4 Batch: POST /api/batch with the API key and a JSON list of up to 20 inputs gives one answer (or the errors) for each."""
import json

from app.check import validate
from app.core import FIELDS, predict

METHOD, PATH, NEED_KEY = "POST", "/api/batch", True
MAX_ITEMS = 20


def handle(ctx, query, body):
    try:
        items = json.loads(body or b"null")
    except ValueError:
        return 400, {"error": "the body is not JSON"}, "application/json"
    if not isinstance(items, list) or not items:
        return 400, {"error": "send a JSON list of inputs"}, "application/json"
    if len(items) > MAX_ITEMS:
        return 400, {"error": f"at most {MAX_ITEMS} inputs in one batch"}, "application/json"
    out = []
    for raw in items:
        clean, errs = validate(raw, FIELDS)
        if errs:
            out.append({"ok": False, "errors": errs}); continue
        ans = predict(clean); ans["id"] = ctx["store"].save(clean, ans); out.append(dict(ans, ok=True))
    return 200, {"done": sum(x["ok"] for x in out), "failed": sum(not x["ok"] for x in out), "results": out}, "application/json"
