"""F6 API docs: GET /api/docs lists every route of the app (v1 and v2), whether it needs the key, and what it does."""
METHOD, PATH, NEED_KEY = "GET", "/api/docs", False
V1 = [("GET", "/", False, "The page: a form and the last answers"), ("POST", "/", False, "The form sends one input"),
      ("GET", "/health", False, "Is the app up? (and how many answers)"), ("GET", "/metrics", False, "Requests, errors, slowest call"),
      ("GET", "/api/recent", False, "The 10 newest answers"), ("POST", "/api/predict", True, "One answer for one JSON input")]


def handle(ctx, query, body):
    rows = [{"method": m, "path": p, "key": k, "does": d} for m, p, k, d in V1]
    for (m, p), mod in sorted(ctx["routes"].items(), key=lambda x: x[0][1]):
        rows.append({"method": m, "path": p, "key": bool(mod.NEED_KEY), "does": (mod.__doc__ or "").strip().split("\n")[0]})
    return 200, {"routes": rows, "count": len(rows)}, "application/json"
