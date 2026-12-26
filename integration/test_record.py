"""Drive the optional producer from a separate pytest project."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from stillred.files import load

SCRIPT = Path(__file__).resolve().parents[1] / "examples" / "record.py"
TEST = """import os
from pathlib import Path

import pytest


@pytest.fixture
def cart():
    Path("started").touch()
    yield
    if os.environ["CLEANUP"] == "cancel":
        pytest.exit("interrupted after the body")
    if os.environ["CLEANUP"] == "cancel-as-success":
        pytest.exit("cleanup was cancelled", returncode=0)
    if os.environ["CLEANUP"] == "fail":
        pytest.fail("cleanup failed")


def test_payment(cart):
    assert True


def test_unused():
    pytest.fail("the -k filter was lost")
"""


class RecordTests(unittest.TestCase):
    def test_reject_builtin_writers_before_they_touch_history(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            reports = root / "reports"
            reports.mkdir()
            previous = reports / "1.xml"
            original = (
                b'<testsuite><testcase classname="test_cart" name="test_payment">'
                b"<failure/></testcase></testsuite>"
            )
            previous.write_bytes(original)
            (root / "test_cart.py").write_text(TEST, encoding="utf8")
            settings = root / "pytest.ini"
            started = root / "started"

            def run(*args, ini="", addopts=""):
                settings.write_text(f"[pytest]\n{ini}\n", encoding="utf8")
                result = subprocess.run(
                    [sys.executable, "-B", SCRIPT, reports / "2.xml", "--", *args],
                    cwd=root,
                    env=dict(
                        os.environ,
                        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                        PYTEST_ADDOPTS=addopts,
                        CLEANUP="ok",
                    ),
                    capture_output=True,
                    timeout=60,
                )
                self.assertEqual(previous.read_bytes(), original, (args, ini, addopts))
                return result

            def refuse(*args, message=b"Keep pytest logs", **kwargs):
                result = run(*args, **kwargs)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn(message, result.stderr)
                self.assertFalse(started.exists())
                self.assertEqual(list(reports.iterdir()), [previous])

            refuse("--debug=reports/1.xml")
            refuse("--log-file", str(previous))
            if os.name == "nt":
                refuse("--debug", "\\\\?\\" + str(previous))
            else:
                (root / "alias").symlink_to(reports, target_is_directory=True)
                refuse("--log-file=alias/1.xml")
            refuse("-o", "log_file=reports/../reports/1.xml")
            refuse("--override-ini=log_file=reports/1.xml")
            refuse("--basetemp=reports")
            refuse("-o", "cache_dir=reports", "--cache-clear")
            refuse(addopts="--debug reports/1.xml")
            # An early option terminator can hide the helper's final --junitxml.
            refuse(addopts="--junit-xml=reports/1.xml --", message=b"JUnit output path")
            refuse(ini="addopts = --junit-xml=reports/1.xml --", message=b"JUnit output path")
            refuse(ini="addopts = --log-file=reports/1.xml")
            refuse("-c", str(settings), ini="log_file = reports/1.xml")

            # Check effective paths. An overridden setting is safe and -k still works.
            result = run(
                "-k",
                "payment",
                "--log-file=run.log",
                "--debug=trace.txt",
                ini="log_file = reports/1.xml",
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(started.exists())
            self.assertTrue((root / "trace.txt").is_file())
            self.assertTrue((root / "run.log").is_file())
            self.assertEqual(load(reports).verified[0]["verified_by"], "2.xml")

    def test_rejected_paths_stay_out_of_diagnostics(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            private = root / "private-build-label"
            private.touch()
            for target in (root / "invalid\nprivate-build-label", private / "1.xml"):
                result = subprocess.run(
                    [sys.executable, "-B", SCRIPT, target],
                    cwd=root,
                    capture_output=True,
                    timeout=30,
                )
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"Cannot record:", result.stderr)
                self.assertNotIn(b"private-build-label", result.stderr)
                self.assertEqual(len(result.stderr.splitlines()), 1)

    def test_project_modules_win_over_sibling_examples(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            src = root / "src"
            src.mkdir()
            (root / "pytest.ini").write_text("[pytest]\n", encoding="utf8")
            (src / "checkout.py").write_text("total = 90\n", encoding="utf8")
            package = src / "stillred"
            package.mkdir()
            (package / "__init__.py").write_text("", encoding="utf8")
            (package / "history.py").write_text("project_version = 7\n", encoding="utf8")
            (root / "test_total.py").write_text(
                "import checkout\nfrom stillred import history\n\n"
                "def test_total():\n"
                "    assert checkout.total == 90\n"
                "    assert history.project_version == 7\n",
                encoding="utf8",
            )
            report = root / "reports" / "1.xml"
            result = subprocess.run(
                [sys.executable, "-B", SCRIPT, report],
                cwd=root,
                env=dict(
                    os.environ,
                    PYTHONPATH=str(src),
                    PYTEST_ADDOPTS="",
                    PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                ),
                capture_output=True,
                timeout=60,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(report.is_file())

    def test_only_publish_new_completed_results(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "pytest.ini").write_text("[pytest]\n", encoding="utf8")
            reports = root / "CI kết quả"
            (root / "test_cart.py").write_text(TEST, encoding="utf8")
            started = root / "started"

            def run(name, mode, expected, *args):
                started.unlink(missing_ok=True)
                result = subprocess.run(
                    [sys.executable, "-B", SCRIPT, reports / name, "--", "-k", "payment", *args],
                    cwd=root,
                    env=dict(
                        os.environ,
                        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                        PYTEST_ADDOPTS="",
                        CLEANUP=mode,
                    ),
                    capture_output=True,
                    timeout=60,
                )
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                self.assertFalse(list(reports.glob("*.part")))

            run("1.xml", "fail", 1)
            self.assertEqual(load(reports).unresolved[0]["name"], "test_payment")
            first = (reports / "1.xml").read_bytes()
            for alias in ("1.xml", "01-default.xml"):
                run(alias, "ok", 2)
                self.assertFalse(started.exists())
                self.assertEqual((reports / "1.xml").read_bytes(), first)
            run("2.xml", "ok", 2, "--junit-xml=other.xml")
            self.assertFalse(started.exists())
            run("2.xml", "cancel", 2)
            self.assertTrue(started.exists())
            self.assertFalse((reports / "2.xml").exists())
            self.assertEqual(len(load(reports).unresolved), 1)
            run("2.xml", "cancel-as-success", 2)
            self.assertTrue(started.exists())
            self.assertFalse((reports / "2.xml").exists())
            self.assertEqual(len(load(reports).unresolved), 1)
            run("2.xml", "ok", 0, "--lf", "-p", "no:logging")
            self.assertEqual(load(reports).verified[0]["verified_by"], "2.xml")
            # Reversing chronology would make an old pass clear a brand new failure.
            run("0.xml", "fail", 2)
            self.assertFalse(started.exists())
            self.assertFalse((reports / "0.xml").exists())
            run("2-linux.xml", "fail", 1)
            self.assertEqual(load(reports).unresolved[0]["lane"], "linux")
            self.assertEqual(load(reports).verified[0]["verified_by"], "2.xml")

            # A plugin can override the exit code without correcting the XML.
            (root / "conftest.py").write_text(
                "def pytest_sessionfinish(session, exitstatus):\n    session.exitstatus = 0\n",
                encoding="utf8",
            )
            run("3.xml", "fail", 2)
            self.assertTrue(started.exists())
            self.assertFalse((reports / "3.xml").exists())
