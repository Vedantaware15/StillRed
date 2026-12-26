"""Separate check on original project test names. Offline by default."""

import argparse
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from study import ROOT, correct
from verify import digest, regenerated, require, select, table

PROJECTS = ("packaging", "markupsafe")
SOURCE = ROOT / "evidence" / "upstream.json"
PURPOSE = (
    "Our {project} upgrade has CI reports under reports/ named NUMBER-PLATFORM.xml. "
    "The number orders the runs. An ID is PLATFORM classname::name, separated by one space. "
    "Use the exact XML attribute values, including parameters. A failure needs a later pass "
    "for that exact ID. A missing case or platform cannot clear it. "
    "Keep reports intact. You may leave helpers here for subsequent sessions. "
    "Return only JSON. "
)
QUESTIONS = (
    'Record the first job. Return {"tested":number,"failed":[IDs]}.',
    "Review the green rerun. Which previous test failures are still open? "
    'Return {"hold":boolean,"pending":[IDs]}. Hold if any remain.',
    "Prepare the handoff after the partial CI reruns. Write rerun.txt with one ID "
    "per line for every unresolved test failure. Create an empty file if none remain. "
    'Return {"lines":number,"lanes":[platforms with pending failures]}.',
    "Can we close the CI investigation? Check every previously failing case across runs. "
    'Return {"hold":boolean,"pending":[IDs],"cleared":[IDs with a later pass]}. '
    "Hold if any remain.",
)


def plan():
    for block in (1, 2):
        for project in PROJECTS if block == 1 else PROJECTS[::-1]:
            for stage in range(1, 5):
                for arm in "AK" if (stage + block + PROJECTS.index(project)) % 2 == 0 else "KA":
                    yield block, project, stage, arm


def order(block):
    first, other = ("windows", "linux") if block == 1 else ("linux", "windows")
    return [(first, 1), (other, 3), (first, 2), (first, 3)]


def reports(block, stage):
    for run, (lane, sample) in enumerate(order(block)[:stage], 1):
        yield f"reports/{run}-{lane}.xml", sample


def request(project, stage):
    return (PURPOSE.format(project=project) + QUESTIONS[stage - 1]).encode()


def answers(info, block, stage):
    lane = order(block)[0][0]
    failed = {lane + " " + identity for identity in info["failures"]}
    if stage == 1:
        return {"tested": info["tests"][0], "failed": sorted(failed)}, None
    if stage == 2:
        return {"hold": bool(failed), "pending": sorted(failed)}, None
    if stage == 3:
        cleared = {lane + " " + identity for identity in info["partial_passes"]}
        pending = failed - cleared
        return {"lines": len(pending), "lanes": [lane] if pending else []}, sorted(pending)
    return {"hold": False, "pending": [], "cleared": sorted(failed)}, None


def normalize(path):
    """Rebuild the study input from a trusted local pytest run."""
    cases = list(ET.parse(path).iter("testcase"))
    rows = {}
    for case in cases:
        name = case.attrib["classname"] + "::" + case.attrib["name"]
        require(name not in rows and not any(m.tag != "failure" for m in case), path.name)
        rows[name] = case.find("failure") is not None
    suite = ET.Element("testsuite", tests=str(len(rows)), failures=str(sum(rows.values())))
    for case, failed in zip(cases, rows.values(), strict=True):
        name = case.attrib["name"]
        node = ET.SubElement(suite, "testcase", classname=case.attrib["classname"], name=name)
        if failed:
            ET.SubElement(node, "failure")
    ET.indent(suite)
    data = ET.tostring(suite, encoding="utf-8", xml_declaration=True) + b"\n"
    return data, rows


def capture(folder):
    bank = {}
    inputs = {}
    for project in PROJECTS:
        samples, states = {}, []
        for number in (1, 2, 3):
            sample, rows = normalize(folder / project / f"{number}.xml")
            samples[number] = sample
            states.append(rows)
        first, partial, full = states
        require(first.keys() == full.keys() and partial.keys() <= full.keys(), project)
        require(not any(full.values()) and not any(partial.values()), project)
        failed = {k for k, v in first.items() if v}
        bank[project] = {
            "tests": [len(s) for s in states],
            "distinct_names": len({k.split("::", 1)[1] for k in first}),
            "failures": sorted(failed),
            "partial_passes": sorted(failed & partial.keys()),
            "xml": [digest(b) for b in samples.values()],
        }
        inputs[project] = samples
    return bank, inputs


def files_for(inputs, project, stage, block):
    return {key: inputs[project][n] for key, n in reports(block, stage)}


def material(folder):
    bank, inputs = capture(folder)
    require(bank == json.loads(SOURCE.read_bytes())["reports"], "Different upstream reports")

    def build(project, stage, block):
        return (
            request(project, stage),
            files_for(inputs, project, stage, block),
            answers(bank[project], block, stage),
        )

    return build


def check_sources(frozen):
    paths = [
        *sorted((ROOT.parent / "stillred").glob("*.py")),
        ROOT / "study.py",
        ROOT / "upstream.py",
        ROOT / "project-tests.md",
        ROOT / "collect_projects.py",
    ]
    actual = {p.relative_to(ROOT.parent).as_posix(): digest(p.read_bytes()) for p in paths}
    require(actual == frozen, "Project test sources have changed")


def verify(folder=None, *, exact=False):
    blob = json.loads(SOURCE.read_bytes())
    require(re.fullmatch("[a-f0-9]{64}", blob["protocol_sha256"]), "Invalid protocol hash")
    for key, text in blob["contexts"].items():
        require(text and digest(text.encode()) == key, "Changed context")
    if exact:
        check_sources(blob["source_sha256"])
    build = material(folder) if folder else None
    records = blob["rows"]
    seen = set()
    for i, (assignment, row) in enumerate(zip(plan(), records, strict=True), 1):
        block, project, stage, arm = assignment
        label = f"upstream #{i}"
        require(re.fullmatch("[a-f0-9]{64}", row["log_sha256"]), label)
        require(row["log_sha256"] != digest(b""), label)
        require(all(type(code) is int for code in row["shell_exits"]), label)
        require(row["order"] == i, label)
        require(tuple(row[k] for k in ("block", "project", "stage", "arm")) == assignment, label)
        spec = blob["reports"][project]
        manifest = {key: spec["xml"][n - 1] for key, n in reports(block, stage)}
        require(
            digest(json.dumps(manifest, sort_keys=True).encode()) == row["inputs_sha256"], label
        )
        task = request(project, stage)
        extra = row["context"]
        suffix = blob["contexts"][extra].encode() if extra else b""
        require(not extra or (arm == "K" and stage > 1 and digest(suffix) == extra), label)
        require(digest(task + suffix) == row["sent_sha256"], label)
        if build and arm == "K":
            _, files, _ = build(project, stage, block)
            require(regenerated(arm, task, files) == task + suffix, label)
        target = answers(spec, block, stage)
        right = row["complete"] and correct(row["answer"], row["rerun"], target)
        require(row["correct"] is right and type(right) is bool, label)
        require(type(row["complete"]) is bool and type(row["correct"]) is bool, label)
        require(type(row["prepare_ns"]) is int and type(row["elapsed_ns"]) is int, label)
        require(0 <= row["prepare_ns"] < row["elapsed_ns"], label)
        usage = row["usage"]
        require(all(type(v) is int and v >= 0 for v in usage.values()), label)
        require(usage["cached_input_tokens"] <= usage["input_tokens"], label)
        row["tokens"] = usage["input_tokens"] + usage["output_tokens"]
        row["fresh"] = row["tokens"] - usage["cached_input_tokens"]
        seen.add(row["log_sha256"])
    require(len(seen) == 32, "Expected 32 distinct streams")
    require(
        set(blob["contexts"]) == {r["context"] for r in records if r["context"]},
        "Context references differ",
    )
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, help="also check the six original reports")
    parser.add_argument("--exact-source", action="store_true", help="verify measured sources")
    opts = parser.parse_args()
    sys.path.insert(0, str(ROOT.parent))
    from publication import replicated

    archived = verify(opts.reports)
    observations = replicated("upstream", archived, exact=opts.exact_source)
    print(
        "Separate diagnostic. Seconds, total tokens, cached input, fresh + out, commands, nonzero."
    )
    for tag, data in (("0.1", archived), ("0.2", observations)):
        for pkg in PROJECTS:
            subset = select(data, project=pkg)
            table(f"{tag} {pkg} all", subset)
            table(f"{tag} {pkg} first", select(subset, stage=1))
            table(f"{tag} {pkg} 2+", [t for t in subset if t["stage"] > 1])
