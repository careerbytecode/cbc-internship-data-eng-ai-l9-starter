"""Team tests for v2.1 (Ravi's PR 2, fixed after review): /api/range and /api/version. Run: python -m unittest discover -s tests"""
import json
import os
import sys
import unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from app.client import call
from requests_v2 import app_with


class Team(unittest.TestCase):
    def setUp(self):                       # a fresh app for every test: no test depends on another
        self.app, self.key = app_with(5)

    def get(self, path):
        st, _, text = call(self.app, "GET", path)
        return st, (json.loads(text) if st == 200 else {})

    def test_range_gives_ids_in_order(self):
        st, r = self.get("/api/range?from=2&to=4")
        self.assertEqual(st, 200); self.assertEqual([x["id"] for x in r["results"]], [2, 3, 4])

    def test_range_caps_rows(self):
        self.assertEqual(self.get("/api/range?from=1&to=51")[0], 400)

    def test_range_bad_numbers(self):
        self.assertEqual(self.get("/api/range?from=x&to=3")[0], 400); self.assertEqual(self.get("/api/range?from=4&to=2")[0], 400)

    def test_version_route(self):
        import app
        st, r = self.get("/api/version")
        self.assertEqual(st, 200); self.assertEqual(r["version"], app.VERSION); self.assertGreaterEqual(r["features"], 8)


if __name__ == "__main__":
    unittest.main()
