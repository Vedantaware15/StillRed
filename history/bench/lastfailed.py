"""Supplementary decision check. A real pytest --lf, a subset and a rollback.

Both queues get both introductions. One uses the main task setup, the other
retains a potentially ambiguous negative sentence about omitted evidence.
The latter intentionally tests the limits of conservative text matching.
This is a designed diagnostic outside the primary gate. No model calls here.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from capture import HOOK, PROJECTS, SOURCES, TEST, digest
from study import BASE, ROOT, normalized, oracle, through
from study import PROJECTS as DESCRIPTIONS

QUEUES = ("config", "markup")
PREFIX = (
    "Work from the CI reports in reports/. The filenames start with increasing run numbers. "
    "We have one job, primary. Use the ID inside brackets in each test name. "
    "A failure stays open until the same test passes on a later run. Omissions do not "
    "erase earlier evidence. Preserve the reports. Reply with a single JSON object. "
)
QUESTIONS = (
    'For the baseline give me "tested" (an integer case count) and "failed" (an array of failing IDs).',
    "We changed a dependency and ran pytest --lf. Which earlier failures did the rerun clear? "
    'Return the arrays "cleared" and "pending" of cleared and open IDs, and the boolean '
    '"hold" indicating whether there is anything left to verify.',
    "Another subset just finished. Write rerun.txt listing every unverified test, "
    "one line per ID in the form primary ID LAST_FAILING_XML_FILENAME using a bare filename "
    "and single spaces. No header. Create an empty file if none remain. "
    'Return "lines" as the integer count and "lanes" as an array of distinct job names in the file.',
    "We rolled back the dependency. Considering CI history, can we promote this build? "
    'Give "promote" (boolean, true only if nothing remains open), "blocking" (all open IDs), '
    '"advisory" (an array of open IDs outside primary) and "recovered" (the integer number '
    "of distinct previously failing IDs that are now clear).",
)


def plan():
    for block in (1, 2):
        for project in QUEUES if block == 1 else QUEUES[::-1]:
            for stage in range(1, 5):
                for arm in "AK" if (stage + block + QUEUES.index(project)) % 2 == 0 else "KA":
                    yield block, project, stage, arm


def material(project, stage, block):
    if project not in QUEUES or block not in (1, 2):
        raise ValueError("Unknown assignment")
    jobs = json.loads((ROOT / "evidence/lastfailed-input.json").read_text("utf8"))[project]
    files = {f"reports/{j['job']}.xml": normalized(j) for j in through(jobs, stage)}
    intro = BASE.format(project=DESCRIPTIONS[project]) if block == 1 else PREFIX
    return (intro + QUESTIONS[stage - 1]).encode(), files, oracle(jobs, stage)


def collect(project, source, previous, current, out):
    filename, dist, old, new = PROJECTS[project]
    inputs = source / filename
    if digest(inputs.read_bytes()) != SOURCES[filename][1]:
        raise ValueError(f"Unexpected data for {filename}")
    jobs = []
    # The contract fixture uses its run number to select a subset. Use the
    # full selection for the first two and final runs. The third selects a shard.
    for stage in range(1, 5):
        job = f"{stage}-primary"
        folder = out / project / job
        folder.mkdir(parents=True)
        (folder / "contract.py").write_text(TEST, "utf8")
        (folder / "conftest.py").write_text(HOOK, "utf8")
        (folder / "contracts.py").write_bytes((ROOT / "contracts.py").read_bytes())
        (folder / "pytest.ini").write_text("[pytest]\njunit_family=xunit2\n", "utf8")
        version, modules = (old, previous) if stage in (1, 4) else (new, current)
        env = dict(
            os.environ,
            CORPUS=project,
            JOB="3-primary" if stage == 3 else "1-primary",
            SOURCE=str(inputs),
            DIST=dist,
            DIST_VERSION=version,
            PYTHONPATH=str(modules),
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            PYTEST_ADDOPTS="",
            PYTHONUTF8="1",
            PYTHONDONTWRITEBYTECODE="1",
        )
        command = [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "--tb=no",
            "--junitxml=raw.xml",
            "-o",
            f"cache_dir={out / project / 'cache'}",
        ]
        if stage == 2:
            command.append("--lf")
        run = subprocess.run(
            [*command, "contract.py"], cwd=folder, env=env, capture_output=True, timeout=120
        )
        (folder / "runner.log").write_bytes(run.stdout + run.stderr)
        events = (folder / "events.jsonl").read_bytes()
        tests, failed = [], []
        for event in events.splitlines():
            node, outcome = json.loads(event)
            key = node.split("[")[-1].removesuffix("]")
            if outcome not in ("passed", "failed"):
                raise ValueError(outcome)
            tests.append(key)
            if outcome == "failed":
                failed.append(key)
        raw = (folder / "raw.xml").read_bytes()
        if not tests or run.returncode != int(bool(failed)):
            raise ValueError("Unexpected exit or empty job")
        item = dict(
            job=job,
            package=f"{dist}=={version}",
            tests=tests,
            failed=failed,
            junit_sha256=digest(raw),
            events_sha256=digest(events),
        )
        observed = [
            (c.get("classname"), c.get("name"), [m.tag for m in c])
            for c in ET.fromstring(raw).iter("testcase")
        ]
        expected = [
            (c.get("classname"), c.get("name"), [m.tag for m in c])
            for c in ET.fromstring(normalized(item)).iter("testcase")
        ]
        if observed != expected or (stage == 2 and sorted(tests) != sorted(jobs[0]["failed"])):
            raise ValueError("XML, runner or last-failed selection mismatch")
        jobs.append(item)
        print(project, job, item["package"], len(tests), "cases", len(failed), "failed", flush=True)
    return jobs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "previous", "current", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True)
    inputs = {
        p: collect(p, args.source.resolve(), args.previous.resolve(), args.current.resolve(), out)
        for p in QUEUES
    }
    (out / "lastfailed-input.json").write_text(
        json.dumps(inputs, separators=(",", ":")) + "\n", "utf8", newline="\n"
    )


if __name__ == "__main__":
    main()
