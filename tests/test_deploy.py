"""Level 8 Deployer: 4 tests for the pipeline itself (build, migrations, secret scan, health gate). CareerByteCode Team."""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools.build import build, verify          # noqa: E402
from tools.deploy import current, deploy       # noqa: E402
from tools.migrate import migrate              # noqa: E402
from tools.secret_scan import scan             # noqa: E402


class TestDeploy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_build_manifest_catches_a_change(self):
        out, ver, man = build(out=os.path.join(self.tmp, "b"))
        self.assertEqual(verify(out), [])
        self.assertFalse(any(p.startswith("tests/") for p in man))
        with open(os.path.join(out, "app", "__init__.py"), "a") as f:
            f.write("# changed after the build\n")
        self.assertEqual(verify(out), ["app/__init__.py"])

    def test_migrations_run_once(self):
        db = os.path.join(self.tmp, "m.db")
        self.assertEqual(migrate(db), (2, 2))
        self.assertEqual(migrate(db), (0, 2))

    def test_secret_scan_finds_a_planted_key(self):
        open(os.path.join(self.tmp, "x.py"), "w").write("KEY = '" + "gh" + "p_" + "a1B2" * 9 + "'\n")
        self.assertEqual([k for _, _, k in scan(self.tmp)], ["GitHub token"])

    def test_health_gate_lets_a_good_build_go_live(self):
        out, ver, man = build(out=os.path.join(self.tmp, "b"))
        live, name, rows = deploy(out, area=os.path.join(self.tmp, "area"))
        self.assertTrue(live, rows)
        self.assertEqual(current(os.path.join(self.tmp, "area")), name)


if __name__ == "__main__":
    unittest.main()
