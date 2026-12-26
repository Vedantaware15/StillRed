"""Regenerate public outcomes from upstream data and a real pytest runner.

No Codex calls. Run separately with a previous and a current dependency set.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

SOURCES = {
    "common.json": (
        "https://spec.commonmark.org/0.31.2/spec.json",
        "d431b29d97b6f73e69d547109cf5081578fac931e72afe95639ebe766c1b2a20",
    ),
    "toml.zip": (
        "https://codeload.github.com/toml-lang/toml-test/zip/refs/tags/v2.2.0",
        "16cb618c90fb993897aa24cebe9e1f9951e3aaeacbfd0c399c527141101395f5",
    ),
    "idna.txt": (
        "https://www.unicode.org/Public/idna/16.0.0/IdnaTestV2.txt",
        "ffcf59f6e97d765caa5ac8315e9511ba3b42955a554cbc431e4c016f20d25ca9",
    ),
}
PROJECTS = {
    "trial": ("common.json", "mistune", "3.1.3", "3.3.4"),
    "markup": ("common.json", "markdown-it-py", "3.0.0", "4.0.0"),
    "config": ("toml.zip", "tomli", "2.2.1", "2.4.0"),
    "names": ("idna.txt", "idna", "3.10", "3.19"),
}
# One original job, two partial reruns with a second job in run 3, one full rerun.
JOBS = ("1-primary", "2-primary", "3-primary", "3-preview", "4-primary")
TEST = """import pytest
from contracts import collect
import os
from pathlib import Path

cases = collect(os.environ["CORPUS"], Path(os.environ["SOURCE"]))
mod, residue = {"1-primary": (1, 0), "2-primary": (2, 0), "3-primary": (3, 1),
                "3-preview": (5, 0), "4-primary": (1, 0)}[os.environ["JOB"]]
selected = [row for i, row in enumerate(cases) if i % mod == residue]

@pytest.mark.parametrize("check", [f for _, f in selected], ids=[k for k, _ in selected])
def test_contract(check):
    assert check()
"""
HOOK = """import json
import os
from importlib.metadata import version

def pytest_sessionstart(session):
    assert version(os.environ["DIST"]) == os.environ["DIST_VERSION"]
    assert version("pytest") == "9.1.1"

def pytest_runtest_logreport(report):
    if report.when == "call":
        with open("events.jsonl", "a", encoding="utf8") as out:
            out.write(json.dumps([report.nodeid, report.outcome]) + "\\n")
"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def capture(key, job, source, modules, output):
    directory = output / key / job
    directory.mkdir(parents=True)
    (directory / "contract.py").write_text(TEST, "utf8")
    (directory / "conftest.py").write_text(HOOK, "utf8")
    (directory / "contracts.py").write_bytes(Path(__file__).with_name("contracts.py").read_bytes())
    (directory / "pytest.ini").write_text("[pytest]\njunit_family=xunit2\n", "utf8")
    filename, dist, old, new = PROJECTS[key]
    version = old if job.startswith("1-") else new
    data = source / filename
    if digest(data.read_bytes()) != SOURCES[filename][1]:
        raise ValueError(f"Unexpected data for {filename}")
    env = dict(
        os.environ,
        CORPUS=key,
        JOB=job,
        SOURCE=str(data),
        DIST=dist,
        DIST_VERSION=version,
        PYTHONPATH=str(modules),
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        PYTEST_ADDOPTS="",
        PYTHONUTF8="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "--tb=no",
            "-p",
            "no:cacheprovider",
            "--junitxml=raw.xml",
            "contract.py",
        ],
        env=env,
        cwd=directory,
        capture_output=True,
        timeout=120,
    )
    (directory / "runner.log").write_bytes(run.stdout + run.stderr)
    if run.returncode not in (0, 1):
        raise RuntimeError(f"pytest failed in {directory}. Inspect runner.log.")
    facts = []
    for line in (directory / "events.jsonl").read_text("utf8").splitlines():
        node, outcome = json.loads(line)
        identifier = node.split("[")[-1].removesuffix("]")
        facts.append([identifier, {"failed": "F", "passed": "P"}[outcome]])
    raw = (directory / "raw.xml").read_bytes()
    xml = ET.fromstring(raw)
    observations = []
    for case in xml.iter("testcase"):
        if case.attrib["classname"] != "contract" or any(x.tag != "failure" for x in case):
            raise ValueError("Unexpected runner output")
        observations.append([case.attrib["name"], "F" if len(case) else "P"])
    if not facts or observations != [[f"test_contract[{i}]", s] for i, s in facts]:
        raise ValueError("Independent hook does not match JUnit")
    if len(facts) != len({i for i, _ in facts}) or run.returncode != int(
        any(s == "F" for _, s in facts)
    ):
        raise ValueError("Unexpected duplicates or exit status")
    return {
        "job": job,
        "package": f"{dist}=={version}",
        "junit_sha256": digest(raw),
        "events_sha256": digest((directory / "events.jsonl").read_bytes()),
        "tests": [i for i, _ in facts],
        "failed": [i for i, s in facts if s == "F"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory of hash-pinned public input files")
    parser.add_argument("previous", type=Path, help="old wheels installed into this directory")
    parser.add_argument("current", type=Path, help="new wheels installed into this directory")
    parser.add_argument("output", type=Path, help="private empty output location")
    parser.add_argument("projects", nargs="+", choices=PROJECTS)
    args = parser.parse_args()
    for key in args.projects:
        reports = []
        for job in JOBS:
            modules = args.previous if job.startswith("1-") else args.current
            item = capture(
                key, job, args.source.resolve(), modules.resolve(), args.output.resolve()
            )
            reports.append(item)
            print(key, job, len(item["tests"]), len(item["failed"]), flush=True)
        filename = args.output / f"{key}.json"
        filename.write_text(json.dumps(reports, separators=(",", ":")) + "\n", "utf8")


if __name__ == "__main__":
    main()
