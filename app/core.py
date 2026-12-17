"""The core of the event gate: the data contract of your Level 2 pipeline in plain Python. Every event is checked BEFORE it
enters: allowed operations and statuses, a known customer, no negative amount, real times; late ones go to the backfill.
No web code here."""
import random
from datetime import datetime

import cdc_data as DD

from app.my_set import SET   # Day 1 writes app/my_set.py with your set number;      # your set number: the shop whose stream sample() uses
TITLE = "Event gate"
OPS = {"create", "update", "cancel"}; STATUS = {"paid", "packed", "delivered", "cancelled"}; LATE_HOURS = 24
FIELDS = {"op": {"type": "str", "max_len": 20}, "order_id": {"type": "str", "max_len": 20}, "customer_id": {"type": "str", "max_len": 20},
          "status": {"type": "str", "max_len": 20}, "amount": {"type": "int", "min": -1_000_000, "max": 1_000_000},
          "ts": {"type": "str", "max_len": 19}, "arrived": {"type": "str", "max_len": 19}}
CUSTOMERS = {f"C{i:03d}" for i in range(1, DD.shop(SET)["customers"] + 1)}


def normalize(e):
    """Producer v2 renamed amount to amount_rs (Level 2): map it back so both versions pass the same contract."""
    e = dict(e)
    if "amount_rs" in e:
        e["amount"] = e.pop("amount_rs"); e.pop("currency", None)
    return {k: e.get(k) for k in FIELDS}


def _time(t):
    try:
        return datetime.strptime(str(t), DD.FMT)
    except ValueError:
        return None


def predict(x):
    """x = one change event. Returns label (accept / late: backfill / reject), score (0-100) and the why."""
    bad = []
    if x.get("op") not in OPS:
        bad.append(f"op {x.get('op')!r} is not create, update or cancel")
    if x.get("status") not in STATUS:
        bad.append(f"status {x.get('status')!r} is unknown")
    if x.get("customer_id") not in CUSTOMERS:
        bad.append("unknown or missing customer")
    if not isinstance(x.get("amount"), int) or x["amount"] < 0:
        bad.append("amount must be 0 or more")
    ts, arrived = _time(x.get("ts")), _time(x.get("arrived"))
    if ts is None or arrived is None:
        bad.append("ts and arrived must look like 2026-11-05 14:30:00")
    if bad:
        return {"label": "reject", "score": 100, "why": bad}
    hours = (arrived - ts).total_seconds() / 3600
    if hours > LATE_HOURS:
        return {"label": "late: backfill", "score": 60, "why": [f"arrived {hours:.0f} hours after it happened: rebuild that day"]}
    return {"label": "accept", "score": 0, "why": [f"order {x['order_id']}: {x['op']} {x['status']}, Rs {x['amount']}"]}


def sample(s, k):
    """A real event of set s's stream (producer v2 events mapped back)."""
    ev = DD.make(s)[0]
    return normalize(ev[random.Random(2900 + 13 * s + k).randrange(len(ev))])


CASES = [   # 8 events a senior data engineer checked
    ({"op": "create", "order_id": "O0001", "customer_id": "C001", "status": "paid", "amount": 480, "ts": "2026-11-03 10:00:00", "arrived": "2026-11-03 10:05:00"}, "accept"),
    ({"op": "update", "order_id": "O0001", "customer_id": "C001", "status": "packed", "amount": 480, "ts": "2026-11-03 14:00:00", "arrived": "2026-11-03 14:20:00"}, "accept"),
    ({"op": "cancel", "order_id": "O0002", "customer_id": "C010", "status": "cancelled", "amount": 900, "ts": "2026-11-21 09:00:00", "arrived": "2026-11-21 09:01:00"}, "accept"),
    ({"op": "update", "order_id": "O0003", "customer_id": "C020", "status": "delivered", "amount": 150, "ts": "2026-11-10 18:00:00", "arrived": "2026-11-12 08:00:00"}, "late: backfill"),
    ({"op": "refund", "order_id": "O0004", "customer_id": "C002", "status": "paid", "amount": 300, "ts": "2026-11-21 10:00:00", "arrived": "2026-11-21 10:05:00"}, "reject"),
    ({"op": "update", "order_id": "O0005", "customer_id": "C003", "status": "paid", "amount": -300, "ts": "2026-11-22 10:00:00", "arrived": "2026-11-22 10:05:00"}, "reject"),
    ({"op": "update", "order_id": "O0006", "customer_id": "C999", "status": "paid", "amount": 300, "ts": "2026-11-23 10:00:00", "arrived": "2026-11-23 10:05:00"}, "reject"),
    ({"op": "create", "order_id": "O0007", "customer_id": "C004", "status": "paid", "amount": 240, "ts": "yesterday", "arrived": "2026-11-23 10:05:00"}, "reject"),
]
