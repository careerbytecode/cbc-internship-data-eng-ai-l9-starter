"""Rollback (Level 8 Deployer): one command puts the previous GOOD release back live (CURRENT moves back one step). Data and
migrations stay: migrations are additive, so the older code still works on the newer database.
Usage: python tools/rollback.py"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools.deploy import AREA, current, good   # noqa: E402


def rollback(area=AREA):
    """Returns (from, to); to == '' when there is nothing older to go back to."""
    g, cur = good(area), current(area)
    if cur not in g or g.index(cur) == 0:
        return cur, ""
    to = g[g.index(cur) - 1]
    open(os.path.join(area, "CURRENT"), "w").write(to + "\n")
    return cur, to


if __name__ == "__main__":
    a, b = rollback()
    print(f"rollback: {a} -> {b}" if b else f"rollback: nothing older than {a or 'none'} to go back to")
    sys.exit(0 if b else 1)
