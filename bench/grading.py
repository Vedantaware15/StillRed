"""Blinded UI-copy rubric shared with the original tooltip experiment."""

import json
import re

from plan import evidence, sha
from publication import fingerprint
from verify import require

ORDERS = set(range(209, 221))


def prompt(labels, answers):
    """Render the question and answers without revealing treatment or study order."""
    example = evidence("tooltip")
    require(len(labels) == 12, "Expected twelve candidates")
    require(set(answers) == ORDERS, "Tooltip assignments")
    view = {}
    for entry in labels:
        key = entry["name"]
        require(re.fullmatch("[a-f0-9]{10}", key) and key not in view, "Opaque labels")
        require(type(entry["row"]) is int, "Label row")
        view[key] = answers[entry["row"]]
    require({x["row"] for x in labels} == ORDERS, "Blind permutation")
    data = {"original_request": example["task"], "rubric": example["rubric"], "answers": view}
    return "\n".join(
        (
            example["instruction"],
            example["rubric_instructions"],
            json.dumps(data, ensure_ascii=True, indent=2),
        )
    )


def unblind(labels, grades):
    require(isinstance(grades, dict), "Expected a grading object")
    require(set(grades) == {r["name"] for r in labels}, "Missing grade")
    result = {}
    for mapping in labels:
        g = grades[mapping["name"]]
        require(isinstance(g, dict) and set(g) == {"meaning", "ready", "ci_detail"}, "Rubric")
        require(all(type(v) is bool for v in g.values()), "Nonboolean grade")
        result[mapping["row"]] = g["meaning"] and g["ready"] and not g["ci_detail"]
    return result


def evaluate(judges, rows, seen):
    require(len(judges) == 2, "Both reviews required")
    answers = {r["order"]: r["answer"] for r in rows}
    labels = set()
    orders = set()
    analyses = []
    for assessment in judges:
        assignment = assessment["labels"]
        message = prompt(assignment, answers)
        require(sha(message.encode()) == assessment["prompt_sha256"], "Grading prompt")
        orders.add(tuple(t["row"] for t in assignment))
        labels.update(t["name"] for t in assignment)
        stream = assessment["log_sha256"]
        require(fingerprint(stream) and stream not in seen and stream != sha(b""), "Grading log")
        seen.add(stream)
        usage = assessment["usage"]
        require(all(type(v) is int and v >= 0 for v in usage.values()), "Grading usage")
        require(usage["cached_input_tokens"] <= usage["input_tokens"], "Grading cache")
        require(usage["output_tokens"] > 0 and assessment["elapsed_seconds"] > 0, "Grading cost")
        analyses.append(unblind(assignment, assessment["grades"]))
    require(len(labels) == 24 and len(orders) == 2, "Reused labels or order")
    return analyses
