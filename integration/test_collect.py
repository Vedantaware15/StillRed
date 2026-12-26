"""Exercise the CLI across separate pytest jobs with overlapping test selections."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SUITE = """from pathlib import Path
import pytest


@pytest.fixture
def checkout():
    yield
    if not Path("fixed").exists():
        pytest.fail("private cleanup details")


@pytest.mark.parametrize("action", ["capture", "refund"])
def test_payment(action, checkout):
    assert action
"""


# Observe the real collector in its own process. A bad inventory must fail
# before opening any XML, even when only the last filename is wrong.
CHECK_INVENTORY = """import runpy, sys

def check_open(event, args):
    if event == "open" and isinstance(args[0], str) and args[0].endswith(".xml"):
        raise AssertionError("Read XML before checking the full inventory")

sys.argv = sys.argv[1:]
sys.addaudithook(check_open)
runpy.run_path(sys.argv[0], run_name="__main__")
"""


class HandoffTests(unittest.TestCase):
    def test_attempt_inventory_before_reading_downloaded_reports(self):
        collector = Path(__file__).resolve().parents[1] / "examples" / "collect.py"
        with tempfile.TemporaryDirectory() as temp:
            inbox = Path(temp) / "incoming"
            inbox.mkdir()

            def copy(n, name, outcome=""):
                slot = f"{n}-linux-py314"
                folder = inbox / f"junit-9601-{slot}"
                folder.mkdir()
                report = folder / f"{slot}.xml"
                report.write_text(
                    f'<testsuite><testcase classname="shop" name="{name}">'
                    f"{outcome}</testcase></testsuite>",
                    encoding="utf8",
                )
                return report

            def check(attempt, expected, run="9601", *, inventory_only=False):
                probe = ["-c", CHECK_INVENTORY] if inventory_only else []
                proc = subprocess.run(
                    [sys.executable, "-IB", *probe, collector, inbox],
                    env=dict(os.environ, GITHUB_RUN_ID=run, GITHUB_RUN_ATTEMPT=str(attempt)),
                    cwd=temp,
                    capture_output=True,
                    timeout=30,
                )
                self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
                self.assertNotIn(b"Traceback", proc.stderr)
                if expected == 2:
                    self.assertEqual(proc.stdout, b"")
                    self.assertTrue(proc.stderr)
                else:
                    self.assertEqual(proc.stderr, b"")
                return proc.stdout + proc.stderr

            second = copy(2, "guest")
            self.assertIn(b"Missing artifact junit-9601-1-", check(2, 2))
            first = copy(1, "coupon", "<failure/>")
            self.assertIn(b"1 unverified", check(2, 1))
            self.assertIn(b"Unexpected artifacts", check(1, 2))
            self.assertIn(b"Missing artifact", check(2, 2, run="9602"))
            check("0", 2)
            check("513", 2)
            wrong = second.with_name("2-other.xml")
            second.rename(wrong)
            self.assertIn(b"Expected exactly", check(2, 2, inventory_only=True))
            wrong.rename(second)
            final = copy(3, "coupon")
            original = {p: p.read_bytes() for p in (first, second, final)}
            self.assertIn(b"0 unverified | 1 later passed", check(3, 0))
            self.assertEqual(original, {p: p.read_bytes() for p in original})
            extra = final.parent / "stale.xml"
            extra.write_bytes(first.read_bytes())
            self.assertIn(b"Expected exactly", check(3, 2, inventory_only=True))
            extra.unlink()
            final.write_bytes(b"<testsuite>")
            self.assertIn(b"Malformed XML", check(3, 2))

    def test_teardown_errors_need_a_complete_same_lane_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "pytest.ini").write_text("[pytest]\n", encoding="utf8")
            reports = root / "reports"
            reports.mkdir()
            (root / "test_payment.py").write_text(SUITE, encoding="utf8")

            def collect(expected, *selection):
                # Stage the XML separately until the runner has finished.
                incoming = root / "incoming.xml"
                result = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        "-m",
                        "pytest",
                        "-q",
                        "--tb=no",
                        "--junitxml=incoming.xml",
                        *selection,
                    ],
                    cwd=root,
                    env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS=""),
                    capture_output=True,
                    timeout=60,
                )
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                return incoming

            def check(expected):
                result = subprocess.run(
                    [sys.executable, "-B", "-m", "stillred", "check", reports, "--json"],
                    capture_output=True,
                    timeout=30,
                )
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                self.assertNotIn(b"private cleanup details", result.stdout + result.stderr)
                if expected == 2:
                    self.assertEqual(result.stdout, b"")
                    return None
                return json.loads(result.stdout)

            collect(1).rename(reports / "1-primary.xml")
            (root / "fixed").touch()
            collect(0).rename(reports / "2-preview.xml")
            collect(0, "-k", "capture").rename(reports / "2-primary.xml")
            pending = check(1)
            (refund,) = pending["unresolved"]
            self.assertEqual(refund["name"], "test_payment[refund]")
            self.assertEqual(refund["last_failure"], "1-primary.xml")
            self.assertEqual(refund["state"], "absent")
            self.assertIsNone(refund["verified_by"])

            incoming = collect(0, "-k", "refund")
            last = reports / "3-primary.xml"
            last.write_bytes(incoming.read_bytes()[:64])
            check(2)
            last.unlink()
            incoming.rename(last)
            done = check(0)
            self.assertEqual(
                {row["name"]: row["verified_by"] for row in done["verified"]},
                {"test_payment[capture]": "2-primary.xml", "test_payment[refund]": last.name},
            )
