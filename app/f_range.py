"""Team feature (Asha's PR 1, fixed after review): GET /api/range?from=1&to=10 gives the answers with ids from..to (at most 50)."""
import json

METHOD, PATH, NEED_KEY = "GET", "/api/range", False
MAX_ROWS = 50


def handle(ctx, query, body):
    try:
        a = int(query.get("from", "1")); b = int(query.get("to", "10"))
    except ValueError:
        return 400, {"error": "from and to must be whole numbers"}, "application/json"
    if a < 1 or b < a or b - a + 1 > MAX_ROWS:
        return 400, {"error": f"from must be 1 or more, to at least from, at most {MAX_ROWS} rows"}, "application/json"
    rows = ctx["store"].db.execute("SELECT id, input, output FROM answers WHERE id BETWEEN ? AND ? ORDER BY id", (a, b)).fetchall()
    res = [{"id": i, "input": json.loads(x), "output": json.loads(y)} for i, x, y in rows]
    return 200, {"count": len(res), "results": res}, "application/json"
