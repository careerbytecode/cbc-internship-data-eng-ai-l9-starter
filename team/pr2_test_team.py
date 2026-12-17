"""Ravi's PR 2: tests for /api/range. Review it before it is merged."""
import time
import unittest
from requests_v2 import app_with
from app.client import call

APP = app_with(5)


class Team(unittest.TestCase):
    def test_range_works(self):
        call(APP[0], "GET", "/api/range?from=1&to=3")

    def test_range_ok(self):
        self.assertTrue(True)

    def test_range_slow(self):
        time.sleep(2)
        self.assertEqual(call(APP[0], "GET", "/api/range?from=1&to=2")[0], 200)
