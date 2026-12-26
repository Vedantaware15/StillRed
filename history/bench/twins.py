"""Matched histories. Only the second primary report differs inside each pair."""

import json
from collections import defaultdict
from functools import cache
from xml.etree import ElementTree as ET

import upstream
from followup import material as original
from study import ROOT

PROJECTS = ("click", "more-itertools", "tomlkit")
JOBS = {
    "click": {
        "1-primary": "old",
        "2-primary": ("new", "new-subset"),
        "3-primary": "old-subset",
        "3-canary": "old-rest",
        "4-primary": "new-subset",
    },
    "more-itertools": {
        "1-primary": "old-subset",
        "2-primary": ("new", "old-rest"),
        "3-primary": "new-double",
        "3-canary": "old-subset",
        "4-primary": "new-subset",
        "4-canary": "new",
    },
    "tomlkit": {
        "1-primary": "old",
        "2-primary": ("new-rest", "new-quarantine"),
        "3-canary": "old",
        "4-primary": "new-subset",
        "4-canary": "new-subset",
    },
    "humanize": {
        "1-primary": "old",
        "2-primary": "new-subset",
        "3-canary": "old",
        "4-primary": "new",
        "4-canary": "new",
    },
}


def plan(series):
    if series == "calibration":
        for stage, order in enumerate(("AKS", "KSA", "SAK", "SKA"), 1):
            for arm in order:
                yield 1, "trial", stage, arm
    elif series == "limits":
        for stage in range(1, 5):
            for arm in "AK" if stage % 2 else "KA":
                yield 1, "humanize", stage, arm
    elif series == "twins":
        for block in range(1, 5):
            for project in PROJECTS if block % 2 else PROJECTS[::-1]:
                for stage in range(1, 5):
                    offset = PROJECTS.index(project) + stage - 1 + (block - 1) // 2
                    order = ("AKS", "KSA", "SAK")[offset % 3]
                    for arm in order if block % 2 else order[::-1]:
                        yield block, project, stage, arm
    else:
        raise ValueError(series)


@cache
def bank():
    return json.loads((ROOT / "evidence/twin-jobs.json").read_bytes())


def jobs(project, stage, block):
    variant = (block - 1 + PROJECTS.index(project)) % 2 if project in PROJECTS else 0
    for label, choice in sorted(JOBS[project].items()):
        if int(label[0]) <= stage:
            key = choice[variant] if isinstance(choice, tuple) else choice
            yield label + ".xml", bank()[project][key]["cases"]


def normalized(rows):
    suite = ET.Element(
        "testsuite",
        tests=str(len(rows)),
        failures=str(sum(s == "failed" for _, _, s in rows)),
        errors="0",
        skipped=str(sum(s == "skipped" for _, _, s in rows)),
    )
    for cls, name, status in rows:
        elem = ET.SubElement(suite, "testcase", classname=cls, name=name)
        if status == "failed":
            ET.SubElement(elem, "failure")
        elif status == "skipped":
            ET.SubElement(elem, "skipped")
        elif status != "passed":
            raise ValueError("Unsupported outcome")
    ET.indent(suite)
    return ET.tostring(suite, encoding="utf8", xml_declaration=True) + b"\n"


def answers(reports, stage, limit):
    """Work backwards from each identity's event history. Never call the product."""
    history = defaultdict(list)
    for filename, rows in reports.items():
        lane = filename.split("-")[1][:-4]
        grouped = defaultdict(list)
        for cls, name, result in rows:
            grouped[f"{cls}::{name}"].append(result)
        for identity, events in grouped.items():
            history[lane, identity].append((filename, events))

    pending, cleared = {}, []
    for key, records in sorted(history.items()):
        for i in reversed(range(len(records))):
            filename, outcomes = records[i]
            if "failed" in outcomes:
                if any(outcomes == ["passed"] for _, outcomes in records[i + 1 :]):
                    cleared.append(key)
                else:
                    pending[key] = filename
                break

    if limit:
        ids = [f"{lane} {identity}" for lane, identity in pending]
        passed = [f"{lane} {identity}" for lane, identity in cleared]
    else:
        ids = [identity for lane, identity in pending if lane == "primary"]
        passed = [identity for lane, identity in cleared if lane == "primary"]
    if stage == 1:
        return {"tested": len(history), "failed": ids}, None
    if stage == 2:
        answer = {"pending": ids, "hold": bool(ids)}
        if not limit:
            answer["cleared"] = passed
        return answer, None
    if stage == 3:
        lines = ids if limit else [f"{a} {b} {source}" for (a, b), source in pending.items()]
        return {"lines": len(lines), "lanes": sorted({a for a, b in pending})}, sorted(lines)
    if limit:
        return {"pending": ids, "hold": bool(ids), "cleared": passed}, None
    advisory = [identity for lane, identity in pending if lane == "canary"]
    return {
        "promote": not ids,
        "blocking": ids,
        "advisory": advisory,
        "recovered": len(passed),
    }, None


def material(project, stage, block):
    if project == "trial":
        return original(project, stage, block)
    limit = project == "humanize"
    reports = dict(jobs(project, stage, block))
    if limit:
        task = upstream.request(project, stage)
    else:
        wording = json.loads((ROOT / "wording.json").read_bytes())
        prompts = wording["development" if block <= 2 else "held_out"]
        task = (wording["introduction"] + prompts[stage - 1]).encode()
    files = {"reports/" + name: normalized(rows) for name, rows in reports.items()}
    return task, files, answers(reports, stage, limit)
