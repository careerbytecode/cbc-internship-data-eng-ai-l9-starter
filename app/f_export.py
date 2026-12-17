"""F1 Export: GET /api/export.csv with the API key gives every answer as a CSV file (opens in any spreadsheet)."""
import csv
import io
import json

METHOD, PATH, NEED_KEY = "GET", "/api/export.csv", True


def safe(v):
    """A text cell that starts with = + - or @ could run as a formula in a spreadsheet: put a ' in front."""
    return "'" + v if isinstance(v, str) and v[:1] in ("=", "+", "-", "@") else v


def handle(ctx, query, body):
    rows = ctx["store"].db.execute("SELECT id, input, output FROM answers ORDER BY id").fetchall()
    data = [(i, json.loads(a), json.loads(b)) for i, a, b in rows]
    names = sorted({k for _, x, _ in data for k in x})
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(["id"] + names + ["label", "score"])
    for i, x, y in data:
        w.writerow([i] + [safe(x.get(n, "")) for n in names] + [safe(y.get("label", "")), y.get("score", "")])
    return 200, buf.getvalue(), "text/csv"
