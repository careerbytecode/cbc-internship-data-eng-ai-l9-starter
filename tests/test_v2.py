"""Unit tests for v2.0: 6 new features + 6 v1 rules that must never break. Run: python -m unittest discover -s tests"""
import json
import os
import sys
import unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from app.client import call
from app.core import sample
from app.my_set import SET
from requests_v2 import app_with, good


class V2(unittest.TestCase):
    def setUp(self):
        self.app, self.key = app_with(3); self.K = {"X-API-Key": self.key}

    def get(self, path, headers=None):
        st, _, text = call(self.app, "GET", path, None, headers)
        return st, text

    def test_export_csv(self):
        st, text = self.get("/api/export.csv", self.K)
        self.assertEqual(st, 200); self.assertEqual(len(text.splitlines()), 4)

    def test_export_needs_key(self):
        self.assertEqual(self.get("/api/export.csv")[0], 401)

    def test_search_limit(self):
        self.assertEqual(json.loads(self.get("/api/search?limit=2")[1])["count"], 2)
        self.assertEqual(self.get("/api/search?limit=101")[0], 400)

    def test_stats_add_up(self):
        s = json.loads(self.get("/api/stats")[1])
        self.assertEqual(sum(s["labels"].values()), s["total"])

    def test_batch_mixed(self):
        st, _, text = call(self.app, "POST", "/api/batch", [good(1)[0], {"nope": 1}], self.K)
        r = json.loads(text); self.assertEqual((st, r["done"], r["failed"]), (200, 1, 1))

    def test_answer_codes(self):
        self.assertEqual([self.get("/api/answer?id=" + x)[0] for x in ("1", "999", "x")], [200, 404, 400])

    def test_v1_health(self):
        self.assertEqual(self.get("/health")[0], 200)

    def test_v1_predict_needs_key(self):
        self.assertEqual(call(self.app, "POST", "/api/predict", sample(SET, 2))[0], 401)

    def test_v1_bad_input(self):
        self.assertEqual(call(self.app, "POST", "/api/predict", {}, self.K)[0], 400)

    def test_v1_body_limit(self):
        self.assertEqual(call(self.app, "POST", "/api/batch", "x" * 20000, self.K)[0], 413)

    def test_v1_page_escapes(self):
        form = dict(sample(SET, 3), **{"<b>x</b>": "1"})
        self.assertNotIn("<b>x</b>", call(self.app, "POST", "/", form, form=True)[2])

    def test_v1_metrics_count(self):
        self.get("/api/stats"); self.assertGreaterEqual(json.loads(self.get("/metrics")[1])["requests"], 4)


if __name__ == "__main__":
    unittest.main()
