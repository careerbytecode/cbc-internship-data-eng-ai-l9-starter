"""Integration tests for v2.2: the partner client and the webhook. Run: python -m unittest discover -s tests"""
import json
import os
import sys
import unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from app import partner
from app.client import call
from partner.partner_api import TOKEN, sign, start
from requests_v2 import app_with


class Integration(unittest.TestCase):
    def use(self, mode):
        s, url, p = start(mode); self.addCleanup(s.shutdown)
        os.environ.update(PARTNER_URL=url, PARTNER_TOKEN=TOKEN, WEBHOOK_SECRET="whsec-test"); partner._CACHE.clear()
        return p

    def test_retry_on_503(self):
        p = self.use("flaky")
        self.assertIsNotNone(partner.send_notice("hello")); self.assertEqual(len(p.notices), 1)

    def test_wait_on_429(self):
        p = self.use("limit")
        ids = [partner.send_notice(f"m{i}") for i in range(5)]
        self.assertTrue(all(ids)); self.assertEqual(len(p.notices), 5)

    def test_idempotency_key(self):
        p = self.use("ok")
        a = partner.send_notice("once", key="k-1"); b = partner.send_notice("once", key="k-1")
        self.assertEqual(a, b); self.assertEqual(len(p.notices), 1)

    def test_etag_cache(self):
        self.use("ok")
        self.assertEqual(partner.get_rates()[1], "partner"); self.assertEqual(partner.get_rates()[1], "cache")

    def test_webhook_signature(self):
        self.use("ok"); app, key = app_with(0)
        body = json.dumps({"id": "e1", "type": "delivered"}).encode()
        self.assertEqual(call(app, "POST", "/hooks/partner", body, {"X-Signature": sign("whsec-test", body)})[0], 200)
        self.assertEqual(call(app, "POST", "/hooks/partner", body, {"X-Signature": "0" * 64})[0], 401)

    def test_ready_needs_settings(self):
        self.use("ok"); app, key = app_with(0)
        self.assertEqual(call(app, "GET", "/ready")[0], 200)
        old = os.environ.pop("WEBHOOK_SECRET")
        try:
            st, _, text = call(app, "GET", "/ready")
            self.assertEqual(st, 503); self.assertEqual(json.loads(text)["missing"], ["WEBHOOK_SECRET"])
        finally:
            os.environ["WEBHOOK_SECRET"] = old


if __name__ == "__main__":
    unittest.main()
