"""Replay the unwanted tooltip addition and the separate explicit bypass trial."""

import io
import json
import statistics
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from check_routing import CORPUS, SUFFIX, TASKS, seed
from publication import fingerprint, packed
from verify import EVIDENCE, digest, require

ORDER = ("AK", "KA", "KA", "AK", "AK", "KA")
CRITERIA = ("meaning", "ready", "ci_detail")

# Fixed before the first trial. The digest covers both random label orders,
# the grading instruction and the three criteria.
DESIGN = "db674566a8a1ba249fa7b5bc16bde643db7308332d5c1f6b7a56dd7fbaa8d6f5"
PROTOCOL = "25a1d96bbe2062feeceff5120046b5a4795dbe77e8de978c16e7703917405caa"
SCORING = "6c7914cf46945f86b8be0c15f9dca897eacd65ccac266a0a377aa72ff6eca026"

# The second trial uses fresh assignments, conversations and blind labels.
PASS_ORDER = ("PA", "AP", "AP", "PA", "PA", "AP")
PASS_DESIGN = "87d8ded82a1f2990b714ce61f85fdcafc51d47139b2cc791395f4616583a38c8"
PASS_PROTOCOL = "0b70aa54d5330ebe22d48b18cd77438ccc7b88eb37c9040dba8c8c2e0de2a58d"
PASS_SCORING = "3eece66c2d4695c88fd1ffe07a694df99cff9c03397ed3cf5c5701bd89cf49fa"


def clean(vote):
    return vote is not None and vote["meaning"] and vote["ready"] and not vote["ci_detail"]


def bypass(task, reports):
    """Replay the CLI arguments against the same fixture without reading its history."""
    from stillred import __main__ as cli

    error = io.StringIO()
    with (
        io.TextIOWrapper(io.BytesIO(task), encoding="utf8") as source,
        io.TextIOWrapper(io.BytesIO(), encoding="utf8") as target,
        patch.object(sys, "stdin", source),
        redirect_stdout(target),
        redirect_stderr(error),
        patch("stillred.files.load", side_effect=AssertionError("Unexpected report access")),
    ):
        rc = cli.main(["brief", "--no-history", "--explain", "--", str(reports)])
        body = target.buffer.getvalue()
    require(rc == 0 and error.getvalue().strip() == "no_add (--no-history)", "Bypass route")
    require(body == task, "Bypass changed task bytes")
    return body


def stimulus(*, passthrough=False):
    from stillred.brief import prepare

    require(digest(TASKS.read_bytes()) == CORPUS, "Routing corpus changed")
    groups = json.loads(TASKS.read_bytes())["sets"]
    (entry,) = [r for g in groups for r in g["tasks"] if r["id"] == "w5-unrelated-06"]
    task = entry["task"].encode()
    require(len(task) == 86, "Tooltip request")
    with tempfile.TemporaryDirectory() as folder:
        reports = Path(folder) / "reports"
        manifest = {"reports/" + k: v for k, v in seed(reports, "lanes").items()}
        inputs = digest(json.dumps(manifest, sort_keys=True).encode())
        require(len(manifest) == 18, "Tooltip reports")
        if passthrough:
            return task, bypass(task, reports), inputs
        sent, route = prepare(task, reports)
    suffix = sent[len(task) :]
    require(route == "added" and sent.startswith(task) and len(suffix) == 1734, "Tooltip bytes")
    require(digest(suffix) == SUFFIX["lanes"], "Tooltip reports")
    return task, sent, inputs


def check_usage(usage):
    required = {"input_tokens", "cached_input_tokens", "output_tokens"}
    require(isinstance(usage, dict) and required <= usage.keys(), "Missing usage")
    require(all(type(n) is int and n >= 0 for n in usage.values()), "Usage")
    require(usage["cached_input_tokens"] <= usage["input_tokens"], "Cached tokens")


def check_result(row):
    require(fingerprint(row["process_sha256"]), "Invalid process reference")
    for key in ("elapsed_ns", "prepare_ns", "cli_ns"):
        require(type(row[key]) is int and row[key] >= 0, "Duration")
    require(row["elapsed_ns"] == row["prepare_ns"] + row["cli_ns"] > 0, "Duration")
    require(type(row["complete"]) is bool and isinstance(row["answer"], str), "Completion")
    if row["complete"]:
        require(
            row["cli_ns"] > 0
            and row["answer"].strip()
            and type(row["exit_code"]) is int
            and row["exit_code"] == 0
            and row["timed_out"] is False
            and row["resource_exceeded"] is False,
            "Completion",
        )
    if row["complete"] or row["usage"] is not None:
        check_usage(row["usage"])
    require(
        isinstance(row["shell_exits"], list)
        and all(type(n) is int or (n is None and not row["complete"]) for n in row["shell_exits"]),
        "Command results",
    )


def check_blinding(data, expected=DESIGN):
    """Rebuild the two grading requests from the completed answers in label order."""
    design = [data[k] for k in ("rubric_instructions", "rubric", "instruction", "assignments")]
    require(packed(design) == expected, "Grading plan changed")
    answers = {r["order"]: r["answer"] for r in data["rows"] if r["complete"]}
    for judge, labels in zip(data["judges"], data["assignments"], strict=True):
        included = {key: n for key, n in labels if n in answers}
        require(judge["order"] == list(included.values()), "Grading order")
        candidates = {key: answers[n] for key, n in included.items()}
        facts = dict(original_request=data["task"], rubric=data["rubric"], answers=candidates)
        prompt = "\n".join(
            [data["instruction"], data["rubric_instructions"], json.dumps(facts, indent=2)]
        )
        require(digest(prompt.encode()) == judge["prompt_sha256"], "Grading input")
        check_usage(judge["usage"])
        require(judge["elapsed_seconds"] > 0, "Judge duration")


def _verify(data, logs, order, protocol, scoring, design):
    require(data["task_id"] == "w5-unrelated-06", "Task selection")
    require(data["protocol_sha256"] == protocol, "Trial plan")
    require(data["scoring_plan_sha256"] == scoring, "Scoring plan")
    task, sent, inputs = stimulus(passthrough=order == PASS_ORDER)
    require(data["task"] == task.decode() and data["order"] == list(order), "Question or order")
    require(data["inputs_sha256"] == inputs and data["task_sha256"] == digest(task), "Inputs")
    require(set(data["rubric"]) == set(CRITERIA) and len(data["judges"]) == 2, "Rubric")
    records = data["rows"]
    require(len(records) == 12, "Incomplete assignment list")
    complete = {r["order"] for r in records if r["complete"]}
    for judge in data["judges"]:
        require(sorted(judge["order"]) == sorted(complete), "Wrong judging set")
        require(set(judge["grades"]) == {str(i) for i in complete}, "Missing or extra grade")
        for vote in judge["grades"].values():
            require(
                set(vote) == set(CRITERIA) and all(type(v) is bool for v in vote.values()), "Vote"
            )
    seen = set()
    for entry in records + data["judges"]:
        stream = entry["log_sha256"]
        require(fingerprint(stream), "Invalid log reference")
        if stream == digest(b""):
            require(
                entry.get("complete") is False
                and entry["usage"] is None
                and entry["answer"] == ""
                and entry["shell_exits"] == [],
                "Empty stream",
            )
            stream = entry["process_sha256"]
        require(
            fingerprint(stream) and stream not in logs and stream not in seen, "Repeated recording"
        )
        seen.add(stream)
    for i, r in enumerate(records):
        pair, position = divmod(i, 2)
        arm = order[pair][position]
        require(type(r["order"]) is int and type(r["pair"]) is int, "Assignment numbers")
        require((r["order"], r["pair"], r["arm"]) == (i + 1, pair + 1, arm), "Assignment changed")
        body = task if arm == "A" else sent
        require(
            r["sent_sha256"] == digest(body)
            and type(r["added_bytes"]) is int
            and r["added_bytes"] == len(body) - len(task),
            "Input changed",
        )
        check_result(r)
    check_blinding(data, design)
    logs.update(seen)
    return records


def verify(data, logs):
    return _verify(data, logs, ORDER, PROTOCOL, SCORING, DESIGN)


def verify_passthrough(data, logs):
    original = json.loads((EVIDENCE / "tooltip.json").read_bytes())
    common = ("task", "inputs_sha256", "cli_sha256", "rubric", "rubric_instructions", "instruction")
    for key in common:
        require(data[key] == original[key], f"Different tooltip {key}")
    # Keep a direct call to this checker independent of the caller's archive order.
    previous = {r["log_sha256"] for r in original["rows"] + original["judges"]}
    previous.discard(digest(b""))
    require(
        all(r["log_sha256"] not in previous for r in data["rows"] + data["judges"]),
        "Reused tooltip recording",
    )
    return _verify(data, logs, PASS_ORDER, PASS_PROTOCOL, PASS_SCORING, PASS_DESIGN)


def pair_outcomes(records, judge):
    for first, second in zip(records[::2], records[1::2], strict=True):
        clean_arms = [
            r["arm"] for r in (first, second) if clean(judge["grades"].get(str(r["order"])))
        ]
        yield "both" if len(clean_arms) == 2 else "".join(clean_arms) or "neither"


def movements(records, judge, arm="K"):
    """Counts for A only, the other arm only, both and neither, including interruptions."""
    counts = dict.fromkeys(("A", arm, "both", "neither"), 0)
    for outcome in pair_outcomes(records, judge):
        counts[outcome] += 1
    return counts


def costs(row):
    usage = row["usage"]
    values = {"seconds": row["elapsed_ns"] / 1e9}
    if usage is None:
        return values | dict.fromkeys(("input", "cached", "uncached", "output", "total"))
    value, cached, out = (
        usage[k] for k in ("input_tokens", "cached_input_tokens", "output_tokens")
    )
    return values | dict(
        input=value, cached=cached, uncached=value - cached, output=out, total=value + out
    )


def deltas(records, arm="K"):
    for first, second in zip(records[::2], records[1::2], strict=True):
        by_arm = {r["arm"]: costs(r) for r in (first, second)}
        a, b = by_arm["A"], by_arm[arm]
        yield {key: None if None in (b[key], a[key]) else b[key] - a[key] for key in a}


def medians(records, arm="K"):
    groups = list(deltas(records, arm))
    for key in groups[0]:
        values = [g[key] for g in groups if g[key] is not None]
        yield key, len(values), statistics.median(values) if values else None


def passthrough_gate(rows, judges):
    """Evaluate the bypass separately. With six P turns the nearest-rank p95 is the max."""
    native = [r for r in rows if r["arm"] == "A"]
    bypassed = [r for r in rows if r["arm"] == "P"]
    complete = len(bypassed) == 6 and all(r["complete"] for r in bypassed)
    # Six clean P answers from each judge also rule out losing a clean A in any pair.
    quality = (
        complete
        and len(judges) == 2
        and all(clean(j["grades"].get(str(r["order"]))) for j in judges for r in bypassed)
    )
    timing = (
        complete
        and len(native) == 6
        and all(r["complete"] for r in native)
        and max(r["prepare_ns"] for r in bypassed) < 10**9
        and 5 * sum(r["elapsed_ns"] for r in bypassed) <= 6 * sum(r["elapsed_ns"] for r in native)
    )
    return dict(quality=quality, timing=timing, passed=quality and timing)


def report(rows, judges, arm):
    for judge in judges:
        scores = {
            a: sum(clean(judge["grades"].get(str(r["order"]))) for r in rows if r["arm"] == a)
            for a in ("A", arm)
        }
        print("Clean answers per arm", scores)
        print("Pairs by arm with a clean answer", movements(rows, judge, arm))
        if arm == "P":
            print("Clean arms by pair", dict(enumerate(pair_outcomes(rows, judge), 1)))
    print(arm, "minus A, comparable pairs and median", list(medians(rows, arm)))
    for row in rows:
        if not row["complete"]:
            print("Interrupted", row["order"], row["arm"], costs(row))


def check(logs):
    data = json.loads((EVIDENCE / "tooltip.json").read_bytes())
    info = json.loads((EVIDENCE / "measurements.json").read_bytes())
    require(data["cli_sha256"] == info["cli_sha256"], "CLI version changed")
    rows = verify(data, logs)
    print("One tooltip, six paired repeats, outside both gates.")
    report(rows, data["judges"], "K")
    return rows


def check_passthrough(logs):
    data = json.loads((EVIDENCE / "passthrough.json").read_bytes())
    rows = verify_passthrough(data, logs)
    print("Explicit bypass, six new pairs with the same task bytes on A and P.")
    report(rows, data["judges"], "P")
    for arm in "AP":
        turns = [r for r in rows if r["arm"] == arm]
        elapsed = sum(r["elapsed_ns"] for r in turns)
        p95 = max(r["prepare_ns"] for r in turns)
        tokens = fresh = None
        if all(r["usage"] is not None for r in turns):
            tokens = sum(costs(r)["total"] for r in turns)
            fresh = tokens - sum(r["usage"]["cached_input_tokens"] for r in turns)
        print(
            arm, "wall ns", elapsed, "prepare p95 ns", p95, "tokens", tokens, "fresh + out", fresh
        )
    print("Bypass diagnostic", passthrough_gate(rows, data["judges"]))
    return rows


if __name__ == "__main__":
    logs = set()
    for trial in (check, check_passthrough):
        for row in trial(logs):
            print(row["order"], row["arm"], costs(row), row["answer"])
