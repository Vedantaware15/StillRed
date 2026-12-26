"""Produce three JUnit reports using pytest and an isolated checkout example."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TESTS = """from checkout import due


def test_coupon():
    assert due(100, 10) == 90


def test_guest():
    assert due(100, 0) == 100
"""


def main():
    with TemporaryDirectory() as directory:
        project = Path(directory)
        (project / "pytest.ini").write_text("[pytest]\n", encoding="utf8")
        folder = project / "reports"
        folder.mkdir()
        (project / "test_checkout.py").write_text(TESTS, encoding="utf-8")
        code = project / "checkout.py"
        code.write_text("def due(total, coupon):\n    return total\n", encoding="utf-8")
        env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="")
        for run, chosen in enumerate(("test_coupon", "test_guest", "test_coupon"), 1):
            if run == 3:
                code.write_text(
                    "def due(total, coupon):\n    return total - coupon\n", encoding="utf-8"
                )
            target = folder / f"{run}-linux.xml"
            result = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "pytest",
                    "-q",
                    "--tb=no",
                    "-k",
                    chosen,
                    "--junitxml",
                    str(target),
                    "test_checkout.py",
                ],
                env=env,
                cwd=project,
                capture_output=True,
                timeout=60,
            )
            if result.returncode != int(run == 1) or not target.is_file():
                raise SystemExit(
                    result.stderr.decode(errors="replace") or "Unexpected pytest result"
                )
            verdict = "FAIL" if result.returncode else "PASS"
            print(f"{target.name}  {verdict}  {chosen}", flush=True)
            if run > 1:
                command = [sys.executable, "-B", "-m", "stillred", "check", str(folder), "--all"]
                checked = subprocess.run(command, timeout=15)
                if checked.returncode != int(run == 2):
                    raise SystemExit("Unexpected verification result")


if __name__ == "__main__":
    main()
