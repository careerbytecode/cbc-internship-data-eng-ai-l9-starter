"""The 6 feature requests for v2.0, each with its acceptance check (True = the feature works as the customer asked).
Run all: python requests_v2.py   One: python requests_v2.py F3   (exit code 0 = accepted)."""
import csv
import io
import json
import os
import sys
from urllib.parse import quote_plus
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from app.auth import make_key
from app.check import validate
from app.client import call
from app.core import FIELDS, sample
from app.my_set import SET


def good(n, start=0):
    """The first n inputs of your set that pass the input check (some practice inputs are wrong on purpose)."""
    out, k = [], start
    while len(out) < n and k < start + 300:
        x = sample(SET, k); k += 1
        if not validate(x, FIELDS)[1]:
            out.append(x)
    return out


def app_with(n):
    """A fresh v2 app with n answers saved through the real API. Returns (app, key)."""
    from app.v2 import make_app2
    os.makedirs("data", exist_ok=True)
    if os.path.exists("data/req.db"):
        os.remove("data/req.db")
    key = make_key(); app = make_app2("data/req.db", keys=[key])
    for x in good(n):
        call(app, "POST", "/api/predict", x, {"X-API-Key": key})
    return app, key


def has(name):
    return os.path.exists(os.path.join(ROOT, "app", f"f_{name}.py"))


def r_export():              # F1: every answer as CSV, only with the key
    app, key = app_with(3)
    st, _, text = call(app, "GET", "/api/export.csv", None, {"X-API-Key": key})
    rows = list(csv.reader(io.StringIO(text)))
    return st == 200 and len(rows) == 4 and rows[0][0] == "id" and call(app, "GET", "/api/export.csv")[0] == 401


def r_search():              # F2: newest first, a label filter, a safe limit
    app, key = app_with(5)
    st, _, text = call(app, "GET", "/api/search?limit=2")
    res = json.loads(text)["results"] if st == 200 else []
    lab = res[0]["output"]["label"] if res else ""
    same = json.loads(call(app, "GET", "/api/search?limit=100&label=" + quote_plus(lab))[2])["results"]
    return (st == 200 and len(res) == 2 and res[0]["id"] > res[1]["id"] and all(r["output"]["label"] == lab for r in same)
            and call(app, "GET", "/api/search?limit=0")[0] == 400 and call(app, "GET", "/api/search?limit=abc")[0] == 400)


def r_stats():               # F3: totals that add up
    app, key = app_with(4)
    st, _, text = call(app, "GET", "/api/stats")
    s = json.loads(text) if st == 200 else {}
    return st == 200 and s["total"] == 4 and sum(s["labels"].values()) == 4


def r_batch():               # F4: up to 20 at once, each with its own answer or errors
    app, key = app_with(0)
    st, _, text = call(app, "POST", "/api/batch", [good(1)[0], {}], {"X-API-Key": key})
    r = json.loads(text) if st == 200 else {}
    return (st == 200 and r["results"][0]["ok"] and not r["results"][1]["ok"] and r["done"] == 1
            and call(app, "POST", "/api/batch", good(1) * 21, {"X-API-Key": key})[0] == 400
            and call(app, "POST", "/api/batch", good(1))[0] == 401)


def r_answer():              # F5: one answer by id, clear errors
    app, key = app_with(2)
    st, _, text = call(app, "GET", "/api/answer?id=1")
    return (st == 200 and json.loads(text)["id"] == 1 and call(app, "GET", "/api/answer?id=999")[0] == 404
            and call(app, "GET", "/api/answer?id=x")[0] == 400)


def r_docs():                # F6: every route is listed
    app, key = app_with(0)
    st, _, text = call(app, "GET", "/api/docs")
    paths = {r["path"] for r in json.loads(text)["routes"]} if st == 200 else set()
    return st == 200 and {"/api/predict", "/api/export.csv", "/api/search", "/api/stats", "/api/batch", "/api/answer", "/api/docs"} <= paths


REQUESTS = [  # (id, what the customer asked, feature file, check)
    ("F1", "Can I download all answers for a spreadsheet?", "export", r_export),
    ("F2", "Can I search the answers by label, newest first?", "search", r_search),
    ("F3", "How many answers of each kind do we have?", "stats", r_stats),
    ("F4", "Can I send 20 inputs in one call?", "batch", r_batch),
    ("F5", "Can I open one answer by its number?", "answer", r_answer),
    ("F6", "Which routes does the API have?", "docs", r_docs),
]


def run(rid):
    for i, _, name, fn in REQUESTS:
        if i == rid:
            if not has(name):
                return False
            try:
                return bool(fn())
            except Exception:
                return False
    raise SystemExit(f"no request {rid}")


if __name__ == "__main__":
    ids = sys.argv[1:] or [r[0] for r in REQUESTS]
    res = {i: run(i) for i in ids}
    for i in ids:
        print(("DONE " if res[i] else "TODO ") + i)
    sys.exit(0 if all(res.values()) else 1)
