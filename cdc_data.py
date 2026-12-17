"""Practice data of the Data Engineering for AI internship, Level 2 (CareerByteCode). Plain Python 3, nothing to install.
The same small business as Level 1 now gets its orders as a STREAM of change events (create, update, cancel) from the
shop app, plus customer address changes. Real streams are messy: events arrive late, twice, out of order, and on 20 Nov
the app team shipped producer v2 that renamed a field. The rows are made from the set number, so you, your trainer and
Colab always get exactly the same data."""
import json
import os
import random
from datetime import datetime, timedelta

SHOPS = [("Anna Bakery", "Chennai", "bakery"), ("Kumar Mobiles", "Madurai", "phone shop"), ("Green Leaf Cafe", "Bengaluru", "cafe"),
         ("Sri Textiles", "Coimbatore", "clothes shop"), ("Book Nook", "Pune", "book shop"), ("Fresh Mart", "Hyderabad", "grocery"),
         ("Spark Electricals", "Kochi", "electrical shop"), ("Glow Salon", "Mumbai", "salon"), ("Fit Zone", "Delhi", "gym"),
         ("Paws Pet Store", "Jaipur", "pet shop"), ("Toy Planet", "Lucknow", "toy shop"), ("Sweet Spot", "Kolkata", "sweet shop"),
         ("Print Hub", "Ahmedabad", "print shop"), ("Cycle World", "Mysuru", "cycle shop"), ("Herbal Care", "Trichy", "pharmacy"),
         ("Pizza Corner", "Chandigarh", "pizza shop"), ("Shoe Box", "Indore", "shoe shop"), ("Craft Studio", "Goa", "art shop"),
         ("Tech Fix", "Vizag", "laptop repair"), ("Flower Bay", "Puducherry", "florist")]
AREAS = ["North", "South", "East", "West", "Central", "Lake Side"]
START = datetime(2026, 11, 1)
DAYS = 28
V2_FROM = datetime(2026, 11, 20)          # producer v2: "amount" became "amount_rs" and "currency" was added
FMT = "%Y-%m-%d %H:%M:%S"


def shop(s):
    s = max(1, min(20, int(s)))
    n, c, k = SHOPS[s - 1]
    return {"set": s, "biz": n, "city": c, "kind": k, "customers": 40, "cutoff": "2026-11-21 00:00:00"}


def _t(x):
    return x.strftime(FMT)


def make(s):
    A = shop(s); r = random.Random(5100 + A["set"])
    custs = [f"C{i:03d}" for i in range(1, A["customers"] + 1)]
    changes = []
    for c in custs:
        changes.append({"customer_id": c, "area": r.choice(AREAS), "valid_from": _t(START - timedelta(days=60))})
    for c in r.sample(custs, 12):                          # 12 customers move once during the month
        cur = [x for x in changes if x["customer_id"] == c][-1]["area"]
        changes.append({"customer_id": c, "area": r.choice([a for a in AREAS if a != cur]),
                        "valid_from": _t(START + timedelta(days=r.randint(3, 25), hours=r.randint(8, 20)))})
    events, n = [], 0
    active = r.sample(custs, 30)                           # 10 customers stop buying early (they churn)
    for i in range(1, 221):
        cust = r.choice(active if i > 90 else custs)
        t = START + timedelta(days=r.randint(0, DAYS - 1), hours=r.randint(8, 21), minutes=r.randint(0, 59))
        amt = r.choice([150, 240, 320, 480, 650, 900, 1200]); oid = f"O{i:04d}"
        steps = [("create", "paid", amt, t)]
        tt = t
        for st in ("packed", "delivered"):
            if r.random() < 0.8:
                tt = tt + timedelta(hours=r.randint(1, 20)); steps.append(("update", st, amt, tt))
        if r.random() < 0.08:                              # a price correction
            tt = tt + timedelta(hours=r.randint(1, 5)); steps.append(("update", steps[-1][1], amt - 50, tt))
        if r.random() < 0.1:
            tt = tt + timedelta(hours=r.randint(1, 30)); steps.append(("cancel", "cancelled", steps[-1][2], tt))
        for op, st, a, et in steps:
            n += 1
            delay = timedelta(minutes=r.randint(0, 20))
            if r.random() < 0.08:
                delay = timedelta(hours=r.randint(26, 50))    # late: arrives one or two days after it happened
            e = {"event_id": f"E{n:05d}", "op": op, "order_id": oid, "customer_id": cust, "status": st, "amount": a,
                 "ts": _t(et), "arrived": _t(et + delay)}
            if et >= V2_FROM and r.random() < 0.6:
                e["amount_rs"] = e.pop("amount"); e["currency"] = "INR"
            events.append(e)
            if r.random() < 0.04:                          # the app sent it twice
                d = dict(e); d["arrived"] = _t(datetime.strptime(e["arrived"], FMT) + timedelta(minutes=r.randint(1, 90))); events.append(d)
    for k in range(3):                                     # 3 really broken events (contract must stop them)
        n += 1; t = START + timedelta(days=20 + k, hours=10)
        bad = [{"op": "refund"}, {"amount": -300}, {"customer_id": None}][k]
        e = {"event_id": f"E{n:05d}", "op": "update", "order_id": f"O{r.randint(1, 220):04d}", "customer_id": r.choice(custs),
             "status": "paid", "amount": 300, "ts": _t(t), "arrived": _t(t + timedelta(minutes=5))}
        e.update(bad); events.append(e)
    events.sort(key=lambda e: (e["arrived"], e["event_id"]))
    return events, changes


def write(s, root="."):
    """Saves data/events.jsonl (in arrival order) and data/customers.jsonl once. Safe to call every day."""
    d = os.path.join(root, "data")
    if not os.path.exists(os.path.join(d, "events.jsonl")):
        os.makedirs(d, exist_ok=True)
        ev, ch = make(s)
        with open(os.path.join(d, "events.jsonl"), "w", encoding="utf-8") as f:
            f.writelines(json.dumps(e) + "\n" for e in ev)
        with open(os.path.join(d, "customers.jsonl"), "w", encoding="utf-8") as f:
            f.writelines(json.dumps(c) + "\n" for c in ch)
    return d
