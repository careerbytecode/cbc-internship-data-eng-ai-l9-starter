"""F3 Stats: GET /api/stats gives how many answers there are, how many of each label, and the average score."""
import json

METHOD, PATH, NEED_KEY = "GET", "/api/stats", False


def handle(ctx, query, body):
    db = ctx["store"].db
    labels = {lab: n for lab, n in db.execute("SELECT label, COUNT(*) FROM answers GROUP BY label ORDER BY label")}
    scores = [json.loads(o).get("score") for (o,) in db.execute("SELECT output FROM answers")]
    nums = [s for s in scores if isinstance(s, (int, float)) and not isinstance(s, bool)]
    avg = round(sum(nums) / len(nums), 1) if nums else None
    return 200, {"total": sum(labels.values()), "labels": labels, "avg_score": avg}, "application/json"
