"""F5 One answer: GET /api/answer?id=N gives one saved answer (400 for a bad id, 404 when there is no such answer)."""
import json

METHOD, PATH, NEED_KEY = "GET", "/api/answer", False


def handle(ctx, query, body):
    try:
        no = int(query.get("id", ""))
    except ValueError:
        return 400, {"error": "id must be a whole number"}, "application/json"
    row = ctx["store"].db.execute("SELECT id, input, output FROM answers WHERE id = ?", (no,)).fetchone()
    if row is None:
        return 404, {"error": f"no answer {no}"}, "application/json"
    return 200, {"id": row[0], "input": json.loads(row[1]), "output": json.loads(row[2])}, "application/json"
