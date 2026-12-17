METHOD, PATH, NEED_KEY = "GET", "/api/range", False


def handle(ctx, query, body):
    a = query.get("from", "1")
    b = query.get("to", "10")
    print("range called", a, b)
    try:
        rows = ctx["store"].db.execute(f"SELECT id, input, output FROM answers WHERE id BETWEEN {a} AND {b}").fetchall()
    except Exception as e:
        return 500, {"error": str(e)}, "application/json"
    return 200, [{"id": r[0]} for r in rows], "application/json"
