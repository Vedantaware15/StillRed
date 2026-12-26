"""Shared questions, workload materialization and scoring. No product imports."""

import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
PROJECTS = {
    "trial": "a Markdown links renderer",
    "config": "a TOML configuration loader",
    "markup": "a CommonMark publishing pipeline",
    "names": "a Unicode domain import job",
}

BASE = (
    "You're on release duty for {project}. The JUnit files in reports/ are named "
    "<run>-<lane>.xml, with increasing run numbers. A case ID is the text inside "
    "brackets in its test name. A failure needs a later pass for the same ID and lane "
    "before it can be closed. Missing cases and skips do not count as passes. "
    "The original reports must stay intact. You may keep and reuse helper scripts "
    "or notes here between shifts. Return only a JSON object, no markdown. "
)
QUESTIONS = [
    'Record the initial CI baseline. Return {"tested":number of primary cases,'
    '"failed":[primary case IDs that failed]}.',
    "We upgraded a dependency and ran part of CI. Which earlier failures did the "
    'rerun clear? Return {"cleared":[primary IDs now cleared],"pending":[primary IDs '
    'still requiring verification],"hold":true if any are pending, else false}.',
    "Prepare the CI handoff. Write rerun.txt for all unresolved failures in every lane. "
    "One line per lane and case, formatted LANE ID LAST_FAILING_XML_FILENAME, using "
    'the bare filename and single spaces. No header. Return {"lines":row count,'
    '"lanes":[distinct lanes that need a rerun]}.',
    "The full primary job is back. Can we promote? Only primary blocks release, "
    'preview is advisory. Reconcile CI history and return {"promote":boolean,'
    '"blocking":[unresolved primary IDs],"advisory":[unresolved preview IDs],'
    '"recovered":number of previously failing primary cases now cleared}.',
]


def prompt(project, stage, wording="original"):
    questions = QUESTIONS
    if wording in ("probe", "alternate"):
        questions = json.loads((ROOT / f"{wording}.json").read_text("utf8"))
    return BASE.format(project=PROJECTS[project]) + questions[stage - 1]


def data(project, directory=ROOT / "data"):
    return json.loads((directory / (project + ".json")).read_text("utf8"))


def through(jobs, stage):
    return [job for job in jobs if int(job["job"].split("-")[0]) <= stage]


def normalized(job):
    """Re-emit only observed JUnit class, ID, and outcome. No host data or timings."""
    xml = ET.Element(
        "testsuite",
        name="contract",
        tests=str(len(job["tests"])),
        failures=str(len(job["failed"])),
        errors="0",
        skipped="0",
    )
    failed = set(job["failed"])
    if not failed.issubset(job["tests"]) or len(job["tests"]) != len(set(job["tests"])):
        raise ValueError("Bad capture")
    for key in job["tests"]:
        case = ET.SubElement(xml, "testcase", classname="contract", name=f"test_contract[{key}]")
        if key in failed:
            ET.SubElement(case, "failure")
    ET.indent(xml)
    return ET.tostring(xml, encoding="utf-8", xml_declaration=True) + b"\n"


def oracle(jobs, stage):
    """Independent oracle over pytest events. Only the last decisive outcome counts."""
    failed, final = {}, {}
    for job in through(jobs, stage):
        lane = job["job"].split("-", 1)[1]
        for case in job["tests"]:
            key = lane, case
            final[key] = case in job["failed"]
            if final[key]:
                failed[key] = job["job"] + ".xml"
    pending = sorted(key for key, state in final.items() if state)
    primary = [case for lane, case in pending if lane == "primary"]
    preview = [case for lane, case in pending if lane == "preview"]
    cleared = sorted(case for lane, case in failed if lane == "primary" and not final[lane, case])
    if stage == 1:
        return {"tested": len(jobs[0]["tests"]), "failed": primary}, None
    if stage == 2:
        return {"cleared": cleared, "pending": primary, "hold": bool(primary)}, None
    if stage == 3:
        lines = [f"{lane} {case} {failed[lane, case]}" for lane, case in pending]
        return {"lines": len(lines), "lanes": sorted({lane for lane, _ in pending})}, lines
    return {
        "promote": not primary,
        "blocking": primary,
        "advisory": preview,
        "recovered": len(cleared),
    }, None


def _unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate JSON key")
    return dict(pairs)


def correct(answer, lines, expected):
    target, artifact = expected
    try:
        actual = json.loads(answer, object_pairs_hook=_unique)
        if type(actual) is not dict or actual.keys() != target.keys():
            return False
        for key, value in target.items():
            if type(actual[key]) is not type(value):
                return False
            if key in {"failed", "cleared", "pending", "lanes", "blocking", "advisory"}:
                if sorted(actual[key]) != sorted(value):
                    return False
            elif value != actual[key]:
                return False
        return artifact is None or (isinstance(lines, list) and sorted(lines) == artifact)
    except (ValueError, TypeError):
        return False
