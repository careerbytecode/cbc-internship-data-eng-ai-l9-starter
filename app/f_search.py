"""F2 Search: GET /api/search?label=...&limit=... gives the newest answers, only one label if you ask (limit 1 to 100)."""
import json

METHOD, PATH, NEED_KEY = "GET", "/api/search", False


def handle(ctx, query, body):
    try:
        limit = int(query.get("limit", "10"))
    except ValueError:
        return 400, {"error": "limit must be a whole number"}, "application/json"
    if not 1 <= limit <= 100:
        return 400, {"error": "limit must be between 1 and 100"}, "application/json"
    label = query.get("label")
    sql = "SELECT id, input, output FROM answers" + (" WHERE label = ?" if label is not None else "") + " ORDER BY id DESC LIMIT ?"
    args = ((label,) if label is not None else ()) + (limit,)
    rows = ctx["store"].db.execute(sql, args).fetchall()
    res = [{"id": i, "input": json.loads(a), "output": json.loads(b)} for i, a, b in rows]
    return 200, {"count": len(res), "results": res}, "application/json"
