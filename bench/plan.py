"""The 0.3 assignment schedule, host policy and input builder. No agent calls."""

import hashlib
import json
import sys
from functools import cache
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OLD = ROOT / "history" / "bench"
# Reuse the published workloads and comparator, never the historical package.
sys.path[:0] = [str(ROOT), str(OLD)]

import followup  # noqa: E402
import snapshot  # noqa: E402
import strong  # noqa: E402
import twins  # noqa: E402

from stillred import handoff  # noqa: E402

if Path(handoff.__file__).resolve() != ROOT / "stillred" / "handoff.py":
    raise ImportError("Run with the current checkout's package.")

COUNTS = {"history": 144, "simple": 32, "nearby": 32, "tooltip": 12}
FIELDS = ("order", "series", "block", "project", "stage", "arm")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def packed(data):
    return sha(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())


@cache
def evidence(name):
    return json.loads((OLD / "evidence" / (name + ".json")).read_bytes())


def schedule():
    """Counterbalance arms within the original blocks and preserve all assignments."""
    for block, project, stage, arm in twins.plan("twins"):
        yield "history", block, project, stage, "J" if arm == "K" else arm
    for near in (False, True):
        for block, project, stage, arm in followup.plan(near):
            if project == "zero":
                yield (
                    "nearby" if near else "simple",
                    block,
                    project,
                    stage,
                    "D" if arm == "K" else arm,
                )
    for block, pair in enumerate(("AD", "DA", "DA", "AD", "AD", "DA"), 1):
        for arm in pair:
            yield "tooltip", block, "tooltip", 1, arm


def tooltip():
    """Rebuild the six synthetic lanes and require the original input digest."""
    files = {}
    for lane in ("linux", "windows", "macos", "nightly", "payments", "preview"):
        for n, cases in enumerate(("append! refresh! keep", "append refresh? keep", "keep"), 1):
            suite = ET.Element("testsuite")
            for token in cases.split():
                node = ET.SubElement(
                    suite, "testcase", classname="checkout", name="test_" + token.rstrip("!?")
                )
                if token.endswith(("!", "?")):
                    ET.SubElement(node, "failure" if token.endswith("!") else "skipped")
            files[f"reports/{n}-{lane}.xml"] = ET.tostring(
                suite, encoding="utf-8", xml_declaration=True
            )
    original = evidence("tooltip")
    task = original["task"].encode()
    manifest = {k: sha(v) for k, v in files.items()}
    if sha(json.dumps(manifest, sort_keys=True).encode()) != original["inputs_sha256"]:
        raise ValueError("Tooltip inputs differ from the earlier case.")
    if sha(task) != original["task_sha256"]:
        raise ValueError("Tooltip question changed.")
    return task, files, (None, None)


def material(series, project, stage, block):
    if series == "history":
        return snapshot.material(evidence("repeat")["writer"], project, stage, block)
    if series in {"simple", "nearby"}:
        return followup.material(project, stage, block)
    if series == "tooltip":
        return tooltip()
    raise ValueError(series)


def prepare(arm, task, root):
    """The trusted host sets the route before seeing any results."""
    if arm == "A":
        return task, "native"
    if arm == "D":
        return handoff.preview(task, root / "reports"), "no_add"
    if arm == "J":
        return handoff.preview(task, root / "reports", needs_history=True, may_share=True), "added"
    if arm == "S":
        return strong.prepare(task, root / "reports")
    raise ValueError(arm)


def assignments():
    for number, (series, block, project, stage, arm) in enumerate(schedule(), 1):
        task, files, expected = material(series, project, stage, block)
        shift = 0 if series == "history" else stage
        address = f"{series}-{block}-{project}-{shift}-{arm}"
        workspace = sha(address.encode())[:12]
        identity = dict(zip(FIELDS, (number, series, block, project, stage, arm), strict=True))
        spec = dict(
            **identity,
            task=task.decode(),
            inputs={k: sha(data) for k, data in files.items()},
            workspace=workspace,
            expected=expected,
        )
        yield identity, task, files, expected, workspace, spec


def sources():
    # Freeze all runtime files, task generators, decision rules and grading inputs.
    paths = [
        *sorted((ROOT / "stillred").glob("*.py")),
        HERE / "plan.py",
        HERE / "protocol.md",
        *sorted(OLD.glob("*.py")),
        *sorted((OLD / "data").glob("*.json")),
        OLD / "wording.json",
        OLD / "alternate.json",
        OLD / "probe.json",
        *(OLD / "evidence" / f"{k}.json" for k in ("twin-jobs", "repeat", "tooltip")),
    ]
    return {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in paths}


if __name__ == "__main__":
    for row, task, files, _, workspace, _ in assignments():
        print(*row.values(), workspace, len(task), "task bytes", len(files), "inputs")
