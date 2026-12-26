"""Optional offline capture from pinned sdists. This executes upstream code. Isolate it."""

import argparse
import json
import os
import re
import subprocess
import sys
import tarfile
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

# Each test suite comes from the newer source archive. Both runners use those files.
ARCHIVES = {
    "click": [
        ("click-8.1.8", "ed53c9d8990d83c2a27deae68e4ee337473f6330c040a31d4225c9574d16096a"),
        ("click-8.2.1", "27c491cc05d968d271d5a1db13e3b5a184636d9d930f148c50b038f0d0646202"),
    ],
    "more-itertools": [
        (
            "more-itertools-10.5.0",
            "5482bfef7849c25dc3c6dd53a6173ae4795da2a41a80faea6700d9f5846c5da6",
        ),
        (
            "more_itertools-10.8.0",
            "f638ddf8a1a0d134181275fb5d58b086ead7c6a72429ad725c67503f13ba30bd",
        ),
    ],
    "tomlkit": [
        ("tomlkit-0.13.0", "08ad192699734149f5b97b45f1f18dad7eb1b6d16bc72ad0c2335772650d7b72"),
        ("tomlkit-0.14.0", "cf00efca415dbd57575befb1f6634c4f42d2d87dbba376128adb42c121b87064"),
    ],
    "humanize": [
        ("humanize-4.12.0", "87ff7b43591370b12a1d103c9405849d911d4b039ed22d80b718b62c76eec8a3"),
        ("humanize-4.15.0", "1dd098483eb1c7ee8e32eb2e99ad1910baefa4b75c3aff3a82f4d78688993b10"),
    ],
}
TESTS = {
    "click": "test_basic test_context conftest",
    "more-itertools": "test_more test_recipes",
    "tomlkit": "test_items test_utils test_build __init__ util conftest",
    "humanize": "test_filesize test_lists test_number",
}
SUBSET = {
    "click": "test_choice_argument",
    "more-itertools": "InterleaveRandomlyTests",
    "tomlkit": "custom_encoders",
    "humanize": "test_filesize",
}
ITERATORS = (
    "Interleave or Chunked or SampleTests or LoopsTests or TransposeTests or SplitWhenTests "
    "or ZipEqualTest or ZipOffsetTest or PartitionTests"
)
JOBS = {
    "click": ("old", "new", "old-subset", "new-subset", "old-rest"),
    "more-itertools": ("old-subset", "new", "old-rest", "new-double", "new-subset"),
    "tomlkit": ("old", "new-rest", "new-quarantine", "new-subset"),
    "humanize": ("old", "new-subset", "new"),
}

# Observe terminal pytest events independently of its JUnit writer. The quarantine
# is an explicit scheduling decision. No failing or passing outcome is injected.
HOOK = """import sys, json
from pathlib import Path
root = Path.cwd()
sys.path.insert(0, str(root))
import pytest
package, quarantine, *options = sys.argv[1:]
subject = __import__(package)
assert Path(subject.__file__).is_relative_to(root)
events = []
class Recorder:
    def pytest_collection_modifyitems(self, items):
        if quarantine:
            for item in items:
                if quarantine not in item.nodeid:
                    item.add_marker(pytest.mark.skip(reason='quarantined group'))
    def pytest_runtest_logreport(self, report):
        if report.when == 'call' or report.outcome != 'passed':
            events.append([report.nodeid, report.when, report.outcome])
code = pytest.main(['-q', '--tb=line', '-p', 'no:cacheprovider', '--disable-warnings',
                    '--junitxml=out/raw.xml', *options], plugins=[Recorder()])
(root/'out/events.json').write_bytes(json.dumps(events,separators=(',',':')).encode())
(root/'out/runtime.json').write_text(json.dumps([sys.version, pytest.__version__, int(code)]))
sys.exit(code)
"""


def extract(archives, folder, project, edition, *, tests):
    stem, checksum = ARCHIVES[project][edition]
    path = archives / (stem + ".tar.gz")
    if sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError(f"Wrong source archive for {stem}")
    module = project.replace("-", "_")
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            if not member.isfile():
                continue
            name = member.name.partition("/")[2]
            if tests:
                if name not in {f"tests/{n}.py" for n in TESTS[project].split()} and not (
                    project == "tomlkit"
                    and re.fullmatch(
                        r"tests/(?:examples/(?:0\.5\.0|example)\.toml|"
                        r"toml-test/tests/(?:invalid|valid)/[\w./-]+)",
                        name,
                    )
                ):
                    continue
            else:
                if not re.fullmatch(rf"(?:src/)?{module}/[a-zA-Z_]\w*\.py", name):
                    continue
                name = name.removeprefix("src/")
            dest = folder / name
            if member.size > 1_048_576 or not dest.resolve().is_relative_to(folder.resolve()):
                raise ValueError("Unexpected archive member")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as out:
                out.write(archive.extractfile(member).read())


def options(project, job):
    subset = SUBSET[project]
    if job.endswith("-double"):
        return ["--keep-duplicates", "tests/test_more.py", "tests/test_more.py", "-k", subset]
    selection = ITERATORS if project == "more-itertools" else ""
    if job.endswith("-subset"):
        selection = subset
    if job.endswith("-rest"):
        selection = (f"({selection}) and " if selection else "") + f"not {subset}"
    return ["tests", "-k", selection] if selection else ["tests"]


def prepare(archives, folder, project, job):
    (folder / "out").mkdir(parents=True)
    extract(archives, folder, project, int(job.startswith("new")), tests=False)
    extract(archives, folder, project, 1, tests=True)
    (folder / "probe.py").write_bytes(HOOK.encode())
    (folder / "pytest.ini").write_bytes(b"[pytest]\njunit_family=xunit2\n")
    quarantine = SUBSET[project] if job.endswith("-quarantine") else ""
    return [
        "-IB",
        "-X",
        "utf8",
        "probe.py",
        project.replace("-", "_"),
        quarantine,
        *options(project, job),
    ]


def observations(folder):
    """Require one real call or skip per testcase. Keep duplicates in collection order."""
    xml = (folder / "out/raw.xml").read_bytes()
    events = (folder / "out/events.json").read_bytes()
    runtime = json.loads((folder / "out/runtime.json").read_bytes())
    seen = []
    for node, when, state in json.loads(events):
        if state not in {"passed", "failed", "skipped"} or (
            when != "call" and (when != "setup" or state != "skipped")
        ):
            raise ValueError("Unexpected pytest event")
        base, opening, param = node.partition("[")
        module, name = base.rsplit("::", 1)
        cls = module.replace(".py", "").replace("/", ".").replace("::", ".")
        seen.append([cls, name + opening + param, state])
    tree = ET.fromstring(xml)
    observed = []
    for case in tree.iter("testcase"):
        outcome = {(): "passed", ("failure",): "failed", ("skipped",): "skipped"}
        observed.append(
            [
                case.attrib["classname"],
                case.attrib["name"],
                outcome[tuple(child.tag for child in case)],
            ]
        )
    if seen != observed or not seen or runtime[2] != int(any(r[2] == "failed" for r in seen)):
        raise ValueError("Hook, XML or pytest exit disagree")
    return {
        "cases": seen,
        "events_sha256": sha256(events).hexdigest(),
        "junit_sha256": sha256(xml).hexdigest(),
        "exit": runtime[2],
    }


def collect(archives, target):
    results = {}
    for project, jobs in JOBS.items():
        results[project] = {}
        for job in jobs:
            folder = target / project / job
            argv = prepare(archives, folder, project, job)
            proc = subprocess.run(
                [sys.executable, *argv],
                cwd=folder,
                env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS=""),
                timeout=180,
            )
            if proc.returncode not in (0, 1):
                raise RuntimeError("Runner error")
            results[project][job] = observations(folder)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    args.destination.mkdir()
    bank = collect(args.archives, args.destination)
    (args.destination / "bank.json").write_text(
        json.dumps(bank, separators=(",", ":")) + "\n", encoding="utf8", newline="\n"
    )
