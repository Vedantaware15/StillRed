"""Replay the public study offline. No Codex, shell commands or network access."""

import argparse
import hashlib
import json
import math
import sys
import tempfile
from pathlib import Path

import lastfailed
import policy
from artifacts import matches
from design import PROJECTS, project_key
from followup import material, plan
from native import summary
from study import ROOT, correct

EVIDENCE = ROOT / "evidence"
MAIN = ("study", "recheck", "candidate", "fourth", "fifth", "release")
CONTROLS = ("near", "candidate-guard", "fourth-guard", "fifth-guard", "guard")
ROLLBACK = ("lastfailed", "fifth-rollback", "rollback")
POLICIES = ("fifth-policy", "policy")
FIFTH = ("fifth", "fifth-guard", "fifth-rollback", "fifth-policy")
CURRENT = ("release", "guard", "rollback", "policy")
LOCKED = MAIN + CONTROLS + ROLLBACK + POLICIES

# The public plan and the two local runner receipts describe different files.
REPEAT_PLAN = "8da8b640d4b52cb2c65150b0f65599dff2d80668baa0bf5b7ee4707381216d8b"
JSON_PROTOCOLS = (
    "2df998764f18b45b80ccac2eb02ee3fa89e5de763063e59952d405c900742426",
    "580b89f068c854eda1fbed85622def5607753356881aa8e65f2c5bf4fe6d2bc7",
)


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def check_interruption(name, row, lines, label):
    """Only the supplementary rollback diagnostic lost a CLI stream."""
    incident = row.get("interruption")
    require(name == "lastfailed" and isinstance(incident, dict), label)
    require(incident["timed_out"] is True and incident["exit_code"] == 124, label)
    require(incident["limit_seconds"] == 300 and row["elapsed_ns"] >= 300 * 10**9, label)
    require(incident["stdout_bytes"] == incident["stderr_bytes"] == 0, label)
    require(row["log_sha256"] == digest(b""), label)
    require(not row["complete"] and not row["correct"] and row["answer"] == "", label)
    require(row["shell_exits"] == [] and lines is None and row["usage"] is None, label)
    span = incident["utc_span_us"]
    require(type(span) is int and abs(1000 * span - row["elapsed_ns"]) < 10**9, label)
    key = incident["process_sha256"]
    require(len(key) == 64 and all(ch in "0123456789abcdef" for ch in key), label)


def assignments(name):
    if name in ROLLBACK:
        yield from lastfailed.plan()
        return
    if name in POLICIES:
        yield from policy.plan()
        return
    if name in MAIN + CONTROLS:
        yield from plan(near=name in CONTROLS)
        return
    require(name in ("pilot", "probe"), "Unknown series")
    first = "AK" if name == "pilot" else "KA"
    for stage in range(1, 5):
        for arm in first if stage % 2 else first[::-1]:
            yield 0, "trial", stage, arm


def regenerated(arm, task, files):
    """Recreate the transform on a fresh copy of the reports."""
    from stillred.brief import prepare

    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        reports = root / "reports"
        reports.mkdir()
        for key, blob in files.items():
            (root / key).write_bytes(blob)
        if arm == "N":
            return task + summary(reports).encode() if len(list(reports.iterdir())) > 1 else task
        return prepare(task, reports)[0]


def verified(name, *, reproduce=True, transforms=None):
    if transforms is None:
        transforms = {}
    entries = json.loads((EVIDENCE / f"{name}-contexts.json").read_text("utf8"))
    contexts = entries["contexts"]
    queue = []
    for key, text in contexts.items():
        require(key == digest(text.encode()), "Changed context")
    lines = (EVIDENCE / f"{name}.jsonl").read_text("utf8").splitlines()
    rows = [json.loads(line) for line in lines]
    plan = list(assignments(name))
    require(len(rows) == len(plan) == entries["turns"], f"Incomplete {name}")
    for index, (row, assignment) in enumerate(zip(rows, plan, strict=True), 1):
        block, project, stage, arm = assignment
        label = f"{name} #{index}"
        require(row["order"] == index, label)
        require(tuple(row[k] for k in ("block", "project", "stage", "arm")) == assignment, label)
        build = lastfailed.material if name in ROLLBACK else material
        if name in POLICIES:
            build = policy.material
        task, files, target = build(project, stage, 1 if name == "pilot" else block)
        hashes = {key: digest(blob) for key, blob in files.items()}
        if name in LOCKED:
            queue.append(
                {
                    "order": index,
                    "block": block,
                    "project": project,
                    "stage": stage,
                    "arm": arm,
                    "workspace": digest(project_key(*assignment).encode())[:12],
                    "task": task.decode("utf8"),
                    "inputs": hashes,
                    "expected": target,
                }
            )
        require(digest(json.dumps(hashes, sort_keys=True).encode()) == row["inputs_sha256"], label)
        sent = task + (contexts[row["context"]].encode() if row["context"] else b"")
        require(digest(sent) == row["sent_sha256"], label)
        if arm == "A" or project == "zero" or stage == 1:
            require(sent == task, f"Unexpected addition at {label}")
        if reproduce and name != "pilot" and arm != "A":
            # The offline CLI replays each distinct transform once. Every
            # reported input, output, score and digest is still checked.
            key = arm, task, tuple(sorted(hashes.items()))
            if key not in transforms:
                transforms[key] = regenerated(arm, task, files)
            require(transforms[key] == sent, f"Transform differs at {label}")
        lines = row["file_lines" if name in CONTROLS else "rerun"]
        ok = row["complete"] and correct(row["answer"], lines, target)
        require(row["correct"] is ok, f"Score mismatch at {label}")
        require(type(row["complete"]) is bool and type(row["correct"]) is bool, label)
        require(type(row["prepare_ns"]) is int and type(row["elapsed_ns"]) is int, label)
        require(0 <= row["prepare_ns"] < row["elapsed_ns"], label)
        require(all(type(n) is int for n in row["shell_exits"]), label)
        usage = row["usage"]
        if usage is None:
            require((index, assignment) == (15, (1, "markup", 4, "A")), label)
            check_interruption(name, row, lines, label)
            row["tokens"] = row["fresh"] = None
            continue
        require("interruption" not in row and row["log_sha256"] != digest(b""), label)
        require(usage and all(type(n) is int and n >= 0 for n in usage.values()), label)
        require(usage["input_tokens"] >= usage["cached_input_tokens"], label)
        row["tokens"] = usage["input_tokens"] + usage["output_tokens"]
        row["fresh"] = row["tokens"] - usage["cached_input_tokens"]
    if name in LOCKED:
        if name in ROLLBACK:
            # The diagnostic runner serialized the assignment before its ordinal.
            # Recreate those bytes without changing the original evidence digest.
            fields = ("block", "project", "stage", "arm", "order")
            queue = [dict.fromkeys(fields) | entry for entry in queue]
        packed = json.dumps(queue, separators=(",", ":"), ensure_ascii=True).encode()
        require(digest(packed) == entries["public_queue_sha256"], "Study order or inputs changed")
        plan_hash = entries["recorded_source_sha256"]["bench/protocol.md"]
        require(digest((ROOT / "protocol.md").read_bytes()) == plan_hash, "Study plan changed")
        if name != "study":
            h = entries["recorded_source_sha256"]["bench/followup.md"]
            require(digest((ROOT / "followup.md").read_bytes()) == h, "Recheck plan changed")
    return rows


def source_changes(name):
    """Compare known local files only. A log cannot direct us to read an arbitrary path."""
    frozen = json.loads((EVIDENCE / f"{name}-contexts.json").read_text("utf8"))[
        "recorded_source_sha256"
    ]
    paths = [*(ROOT.parent / "stillred").glob("*.py"), *(ROOT / "data").glob("*.json")]
    names = [
        "study.py",
        "native.py",
        "design.py",
        "controls.py",
        "capture.py",
        "contracts.py",
        "protocol.md",
        "probe.json",
        "alternate.json",
    ]
    if name != "study":
        names.extend(["followup.md", "followup.py"])
    if name in LOCKED and name not in ("study", "recheck", "near"):
        names.append("release.md")
    if name in (*CURRENT, *FIFTH, "fourth", "fourth-guard", "lastfailed"):
        names.append("startup.md")
    if name in CURRENT + FIFTH:
        names.extend(["routing.md", "artifacts.py", "policy.py", "rerun.py"])
    if name in CURRENT:
        names.append("scope.md")
    if name in ROLLBACK:
        names.extend(["lastfailed.py", "evidence/lastfailed-input.json"])
    paths.extend(ROOT / item for item in names)
    current = {p.relative_to(ROOT.parent).as_posix(): digest(p.read_bytes()) for p in paths}
    return sorted(k for k in frozen.keys() | current.keys() if frozen.get(k) != current.get(k))


def totals(rows):
    result = {
        "n": len(rows),
        "ok": sum(r["correct"] for r in rows),
        "seconds": sum(r["elapsed_ns"] for r in rows) / 1e9,
        "prepare": sum(r["prepare_ns"] for r in rows) / 1e9,
    }
    if any(r["usage"] is None for r in rows):
        # Preserve the attempt and elapsed time. Absent telemetry is unknown.
        fields = ("tokens", "input", "cached", "output", "fresh", "commands", "nonzero")
        return result | dict.fromkeys(fields)
    return result | {
        "tokens": sum(r["tokens"] for r in rows),
        "input": sum(r["usage"]["input_tokens"] for r in rows),
        "cached": sum(r["usage"]["cached_input_tokens"] for r in rows),
        "output": sum(r["usage"]["output_tokens"] for r in rows),
        "fresh": sum(r["fresh"] for r in rows),
        "commands": sum(len(r["shell_exits"]) for r in rows),
        "nonzero": sum(x != 0 for r in rows for x in r["shell_exits"]),
    }


def select(rows, **filters):
    return [r for r in rows if all(r[k] == v for k, v in filters.items())]


def paired(rows, arm="K"):
    groups = {}
    for r in rows:
        groups.setdefault((r["block"], r["project"], r["stage"]), {})[r["arm"]] = r
    return [(group["A"], group[arm]) for group in groups.values()]


def ratio(rows, key, arm="K"):
    return sum(r[key] for r in rows if r["arm"] == arm) / sum(
        r[key] for r in rows if r["arm"] == "A"
    )


def efficiency(rows, key):
    if any(r[key] is None for r in rows if r["arm"] in "AK"):
        return {"passed": False, "unavailable": True}
    blocks = [ratio(select(rows, block=i), key) for i in (1, 2)]
    projects = {p: ratio(select(rows, project=p), key) for p in PROJECTS}
    wins = sum(k[key] < a[key] for a, k in paired(rows))
    overall = ratio(rows, key)
    passed = (
        overall <= 0.80
        and max(blocks) <= 0.80
        and sum(v <= 0.80 for v in projects.values()) >= 2
        and max(projects.values()) <= 1.10
        and wins >= 12
    )
    return dict(passed=passed, overall=overall, blocks=blocks, projects=projects, wins=wins)


def control_gate(controls):
    k = select(controls, arm="K")
    p95 = sorted(r["prepare_ns"] for r in k)[math.ceil(len(k) * 0.95) - 1] / 1e9
    latency = ratio(controls, "elapsed_ns")
    simple = (
        len(k) == 16
        and all(r["correct"] and not r["context"] for r in k)
        and p95 < 1
        and latency <= 1.20
    )
    return {
        "simple": simple,
        "control_p95_seconds": p95,
        "control_time_ratio": latency,
    }


def gate(rows):
    controls = control_gate(select(rows, project="zero"))
    work = [r for r in rows if r["project"] != "zero"]
    later = [r for r in work if r["stage"] > 1]
    quality = all(not a["correct"] or k["correct"] for a, k in paired(work)) and all(
        r["correct"] for r in work if r["stage"] in (2, 4) and r["arm"] == "K"
    )
    time = efficiency(later, "elapsed_ns")
    tokens = efficiency(later, "tokens")
    return {
        "quality": quality,
        "time": time,
        "tokens": tokens,
        **controls,
        "passed": quality and controls["simple"] and (time["passed"] or tokens["passed"]),
    }


def release_passed(passed):
    return passed["release"] and passed["guard"]


def project_records(exact=False):
    """Replay all original-project comparisons with the same upstream judge."""
    import upstream

    current = upstream.verify(exact=exact)
    latest = json.loads(upstream.SOURCE.read_bytes())
    checked = {}
    for label, checksum in {
        "prior-upstream": "ab5346bad15f1bb33b430c80bd44c02a874fd51d563d3fd216b9f6a0d1e83071",
        "fifth-upstream": "6db9ab534bb46d85c53d0f5e0cf476993355e37dc5cd05a87c2746a8638f5128",
    }.items():
        raw = (EVIDENCE / f"{label}.json").read_bytes()
        require(digest(raw) == checksum, f"Archived observations changed in {label}")
        earlier = json.loads(raw)
        check_previous(earlier, latest, current)
        checked[label] = earlier["rows"]
    return {**checked, "upstream": current}


def check_previous(earlier, latest, current):
    import upstream

    for key in ("reports", "capture_sha256", "contexts"):
        require(earlier[key] == latest[key], f"Project {key} changed")
    for old, row in zip(earlier["rows"], current, strict=True):
        for key in ("order", "block", "project", "stage", "arm", "inputs_sha256", "sent_sha256"):
            require(old[key] == row[key], f"Project {key} changed")
        target = upstream.answers(earlier["reports"][old["project"]], old["block"], old["stage"])
        ok = old["complete"] and correct(old["answer"], old["rerun"], target)
        require(old["correct"] is ok, "Archived project score changed")
        usage = old["usage"]
        old["tokens"] = usage["input_tokens"] + usage["output_tokens"]
        old["fresh"] = old["tokens"] - usage["cached_input_tokens"]


def check_files(rows, hashes):
    """Use the original file digests to distinguish an empty file from a missing one."""
    observed = {}
    for row in rows:
        lines = row.get("rerun", row.get("file_lines"))
        if lines is not None:
            key = str(row["order"])
            require(matches(lines, hashes.get(key)), f"File bytes differ at row {key}")
            observed[key] = hashes[key]
    require(observed == hashes, "Unexpected file digest")


def table(label, rows):
    for arm in "AKNSJ":
        subset = select(rows, arm=arm)
        if subset:
            t = totals(subset)
            metrics = " ".join(
                format(t[key], f"{width},") if t[key] is not None else "n/a".rjust(width)
                for key, width in (
                    ("tokens", 10),
                    ("cached", 10),
                    ("fresh", 10),
                    ("commands", 4),
                    ("nonzero", 4),
                )
            )
            print(f"{label:16} {arm} {t['ok']:2}/{t['n']:<2} {t['seconds']:9.2f} {metrics}")


def check_repeat_plan(plan, first, repeat):
    """Detect changed public rules or swapped protocol references before scoring."""
    require(digest(plan) == REPEAT_PLAN, "Changed repeat plan")
    actual = first["protocol_sha256"], repeat["protocol_sha256"]
    require(actual == JSON_PROTOCOLS, "Unexpected JSON protocol receipts")


def check_repeat_inputs(first, repeat):
    """Only the protocol receipt and the observations may change."""

    def design(data):
        shared = {k: v for k, v in data.items() if k not in ("protocol_sha256", "rows")}
        return json.dumps(shared, sort_keys=True)

    require(first["protocol_sha256"] != repeat["protocol_sha256"], "Reused snapshot protocol")
    require(design(first) == design(repeat), "Changed snapshot design")
    keys = ("task_sha256", "inputs_sha256", "sent_sha256", "context", "added_bytes")
    for i, (a, b) in enumerate(zip(first["rows"], repeat["rows"], strict=True), 1):
        require(all(a[k] == b[k] for k in keys), f"Different repeat inputs at row {i}")


def check_repeat(logs, *, exact=False):
    import snapshot
    from metrics import generalization

    first = json.loads((EVIDENCE / "snapshot.json").read_bytes())
    repeat = json.loads((EVIDENCE / "repeat.json").read_bytes())
    check_repeat_plan((ROOT / "repeat.md").read_bytes(), first, repeat)
    check_repeat_inputs(first, repeat)
    rows = snapshot.verify(repeat, logs, exact=exact)
    later = [r for r in rows if r["stage"] > 1]
    table("Repeat all", rows)
    table("Repeat 2+", later)
    for i in range(1, 5):
        table(f"Repeat stage {i}", select(rows, stage=i))
        table(f"Block {i} 2+", select(later, block=i))
    for project in dict.fromkeys(r["project"] for r in later):
        table(project + " 2+", select(later, project=project))
    for name, blocks in (("Earlier 2+", (1, 2)), ("Additional 2+", (3, 4))):
        table(name, [r for r in later if r["block"] in blocks])
    result = generalization(rows, arm="J")
    complete = sum(r["complete"] and r["usage"] is not None for r in rows)
    print("Repeat diagnostic", json.dumps(result, indent=2))
    print(f"Repeat turns completed with usage {complete}/96")
    print("Repeat meets thresholds with full telemetry", result["passed"] and complete == 96)
    print("An efficiency claim also requires an independent check for host suspension.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--exact-source",
        action="store_true",
        help="also require the measured release source hashes to match this checkout",
    )
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT.parent))
    logs = set()
    missing = 0
    print("Group            Arm Pass   Seconds     Tokens     Cached  Fresh+out  Cmd   !=0")
    inputs = {}
    transforms = {}
    passed = {}
    files = json.loads((EVIDENCE / "artifacts.json").read_bytes())
    # The 0.1 logs are historical. Their K inputs still have to replay.
    # Use the new freeze for exact source checks on this release.
    projects = project_records()
    archived = {"upstream": projects["upstream"]}
    for label in (
        "pilot",
        "probe",
        "study",
        "recheck",
        "near",
        "candidate",
        "candidate-guard",
        "fourth",
        "fourth-guard",
        "lastfailed",
        *FIFTH,
        *CURRENT,
        *projects,
    ):
        rows = projects[label] if label in projects else verified(label, transforms=transforms)
        if label in CURRENT:
            archived[label] = rows
        check_files(rows, files.pop(label))
        for row in rows:
            key = row["log_sha256"]
            require(
                len(key) == 64 and all(ch in "0123456789abcdef" for ch in key) and key not in logs,
                "Invalid or repeated log reference",
            )
            logs.add(key)
            missing += row["usage"] is None
        if label in POLICIES:
            sent = [r["sent_sha256"] for r in rows]
            require(inputs.setdefault("policy", sent) == sent, "Policy inputs differ")
        if label in projects or label in POLICIES:
            print(f"Separate {label} diagnostic. Excluded from the main gate.")
            for project in dict.fromkeys(r["project"] for r in rows):
                table(project, select(rows, project=project))
            continue
        if label in LOCKED:
            changed = source_changes(label)
            print(label, "source changes:", ", ".join(changed) if changed else "none")
            if label in ROLLBACK:
                sent = [r["sent_sha256"] for r in rows]
                require(inputs.setdefault("rollback", sent) == sent, "Rollback inputs differ")
                print("Separate pytest --lf decision check. Excluded from the main gate.")
                for block in (1, 2):
                    table(f"Diagnostic {block}", select(rows, block=block))
                continue
            reference = "study" if label in MAIN else "near"
            sent = [r["sent_sha256"] for r in rows]
            require(inputs.setdefault(reference, sent) == sent, f"Inputs changed in {label}")
        if label in CONTROLS:
            table(label, rows)
            controls = control_gate(rows)
            print(json.dumps(controls, indent=2))
            passed[label] = controls["simple"]
            continue
        work = [r for r in rows if r["project"] != "zero"]
        later = [r for r in work if r["stage"] > 1]
        table(label + " all", work)
        table(label + " 2+", later)
        if label in MAIN:
            table(label + " first", select(work, stage=1))
            for project in PROJECTS:
                table(project + " 2+", select(later, project=project))
            for block in (1, 2):
                table(f"Block {block} 2+", select(later, block=block))
            table("Simple", select(rows, project="zero"))
            grades = gate(rows)
            passed[label] = grades["passed"]
            print(json.dumps(grades, indent=2))
    require(not files, "Unexpected set of file digests")
    require(missing == 1, "Expected the one documented timeout in the earlier rollback check")
    print(f"Verified {len(logs)} distinct public records. Ratios use K divided by A.")
    print(f"{len(logs) - missing} CLI streams, {missing} timeout without CLI events (n/a).")
    print(
        "Third candidate including nearby tasks:",
        "PASS" if passed["candidate"] and passed["candidate-guard"] else "FAIL",
    )
    print(
        "Fourth combined gate:", "PASS" if passed["fourth"] and passed["fourth-guard"] else "FAIL"
    )
    print("Fifth combined gate:", "PASS" if passed["fifth"] and passed["fifth-guard"] else "FAIL")
    old = release_passed(passed)
    print("0.1 combined release gate:", "PASS" if old else "FAIL")
    require(len(logs) == 1008, "Incomplete 0.1 archive")

    from check_tooltip import check as check_tooltip
    from check_tooltip import check_passthrough
    from metrics import report
    from publication import validate
    from snapshot import check as check_snapshot

    groups = validate(archived, logs, args.exact_source)
    ok = report(groups)
    require(len(logs) == 1404, "Incomplete combined archive")
    new_rows = [r for group in groups.values() for r in group]
    empty = sum(r["log_sha256"] == digest(b"") for r in new_rows) + 1
    unknown = missing + sum(r["usage"] is None for r in new_rows)
    print(
        f"Verified {len(logs)} assignments, {len(logs) - empty} CLI streams, {unknown} without usage."
    )
    print("0.2 combined release gate:", "PASS" if ok else "FAIL")
    check_tooltip(logs)
    require(len(logs) == 1418, "Expected 12 additional assignments and two quality reviews")
    print("Windows suspended during A14. Do not infer speed from the first snapshot run.")
    check_snapshot(logs, exact=args.exact_source)
    require(len(logs) == 1514, "Expected 96 additional explicit snapshot assignments")
    check_passthrough(logs)
    require(len(logs) == 1528, "Expected 12 bypass assignments and two separate quality reviews")
    check_repeat(logs, exact=args.exact_source)
    require(len(logs) == 1624, "Expected 96 fresh assignments in the snapshot repeat")
    print("Verified 1,620 task assignments and four separate grading calls.")
    if not old or not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
