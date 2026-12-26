"""Rebuild and grade the 0.3 study offline. Never execute a recorded command."""

import argparse
import json
import math
import sys
import tempfile
from collections import Counter
from pathlib import Path

import plan
from grading import evaluate
from metrics import generalization
from publication import check_completion, fingerprint, score
from verify import paired, ratio, require

# The private scheduling receipt binds the inputs and blind orders before the first
# turn. Its digest identifies the record. Only the components below are public.
PROTOCOL = "c0bf74a279d48df540379b13d855336fc3f16e96b85701c3ee2e15ce8c258b39"
CLI = "354298e06c4272b6e5413bfd0554bc8f35e7862bc0dabe432909948964751beb"
SOURCES = "9877b9532751f48a05e0405da01f18bc44f8c5b157435334896113d8eae26844"
QUEUE = "d98e3cd46df54bca57720a6d197b303099f6e09547f8cce4bd2e488187798249"
SIGNATURES = "58df762e6c256a75eba7437a038f89c749033775965b49ab792b8f79caec66a0"
BLIND = "7accea9396530490f88553226f64ca57cc2bc035341576cbd2855772f6bec760"
RECORDING = "893f1fa3997d99e12045f4ca59a8dc85cda435de7855a9e7f0c761a5d12e860d"
MANIFESTS = "c31502604455be2eb61e6eb110efffa8aa0d4c2ac7193c6c6c6bde24d0699c0c"
FILE = plan.HERE / "evidence" / "recordings.json"


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "Repeated JSON key")
    return dict(pairs)


def write_inputs(directory, files):
    """Only the study builder can supply input names, never a recorded shell command."""
    directory.mkdir()
    (directory / "reports").mkdir()
    for name, data in files.items():
        path = directory / name
        require(
            path.parent in (directory, directory / "reports")
            and path.name not in ("", "..", ".")
            and all(c.isascii() and (c.isalnum() or c in "._-/") for c in name),
            "Invalid fixture name",
        )
        with path.open("xb") as out:
            out.write(data)


def rebuild(arm, task, files):
    """Derive the treatment from the source fixtures, independently of the recordings."""
    if arm in ("A", "D"):
        # No report directory is required, even for a task that discusses CI.
        return plan.prepare(arm, task, Path("."))
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "inputs"
        write_inputs(root, files)
        return plan.prepare(arm, task, root)


def check_turn(row, slot, carry, seen):
    meta, task, files, expected, workspace, spec = slot
    i = meta["order"]
    tag = f"Assignment {i}"
    require(all(row[k] == v and type(row[k]) is type(v) for k, v in meta.items()), tag)
    digest = plan.sha(json.dumps(spec["inputs"], sort_keys=True).encode())
    require(row["inputs_sha256"] == digest, tag)
    require(row["extra_before"] == carry.get(workspace, 0), f"Workspace changed at {i}")
    carry[workspace] = row["extra_after"]
    sent, route = rebuild(meta["arm"], task, files)
    require(sent.startswith(task), tag)
    if meta["arm"] in ("A", "D"):
        require(sent == task, "Ordinary or native input changed")
    if meta["arm"] == "J":
        require(sent == plan.snapshot.replay(task, files), "Incomplete approved snapshot")
    suffix = sent[len(task) :]
    require(row["context"] == (plan.sha(suffix) if suffix else None), tag)
    require(route == row["route"] and bool(suffix) == (route == "added"), tag)
    sig = dict(task=plan.sha(task), sent=plan.sha(sent), bytes=len(suffix), route=route)
    require(
        (sig["task"], sig["sent"], sig["bytes"])
        == (row["task_sha256"], row["sent_sha256"], row["added_bytes"]),
        tag,
    )
    ref = row["log_sha256"]
    if ref == plan.sha(b""):
        ref = row["interruption"]["process_sha256"]
    require(ref not in seen and fingerprint(row["process_sha256"]), f"Reused or invalid log {i}")
    require(type(row["reconnect_events"]) is int and row["reconnect_events"] >= 0, tag)
    if "interruption" in row:
        require(row["interruption"]["process_sha256"] == row["process_sha256"], tag)
    seen.add(ref)
    if meta["series"] == "tooltip":
        # No JSON answer is expected for UI copy. Only the blind assessments grade it.
        check_completion(row, tag)
        require(isinstance(row["answer"], str) and row["correct"] is None, tag)
        require(row["file_lines"] is None and row["file_sha256"] is None, tag)
        require(row["extra_before"] == 0 and type(row["extra_after"]) is int, tag)
        require(row["extra_after"] >= 0 and 0 <= row["prepare_ns"] < row["elapsed_ns"], tag)
        usage = row["usage"]
        tokens = fresh = None
        if usage is not None:
            require(all(type(n) is int and n >= 0 for n in usage.values()), tag)
            require(usage["cached_input_tokens"] <= usage["input_tokens"], tag)
            tokens = usage["input_tokens"] + usage["output_tokens"]
            fresh = tokens - usage["cached_input_tokens"]
        grade = row | {"tokens": tokens, "fresh": fresh}
    else:
        grade = score(row, expected, tag)
    return grade, spec, sig


def manifests(rows, queue):
    """Recreate every before/after map and compare to the digest of the observed maps."""
    previous, maps = {}, []
    for row, spec in zip(rows, queue, strict=True):
        n, ws = spec["order"], spec["workspace"]
        before = previous.get(ws, {}) | spec["inputs"]
        after = before.copy()
        if spec["expected"][1] is not None:
            name = "rerun.txt"
            if spec["project"] == "zero":
                name = plan.followup.artifact_name(spec["block"], spec["stage"])
            after[name] = row["file_sha256"]
        previous[ws] = after
        maps.append({"order": n, "before": before, "after": after})
    require(plan.packed(maps) == MANIFESTS, "Recorded workspace manifests differ")
    return maps


def check_sources(recorded, current, *, exact_source):
    require(plan.packed(recorded) == SOURCES, "Recorded source list changed")
    if current == recorded:
        return
    require(not exact_source, "This checkout differs from the measured code")

    def study(files):
        return {k: v for k, v in files.items() if not k.startswith("stillred/")}

    require(study(recorded) == study(current), "Study inputs changed")
    print("Runtime changed. Replaying recorded outcomes only. See --exact-source.", file=sys.stderr)


def verify(data, *, exact_source=True):
    require(data["format"] == 1 and data["version"] == "0.3.0", "Wrong data format")
    require(data["protocol_sha256"] == PROTOCOL and data["runtime_cli"] == CLI, "Study receipt")
    check_sources(data["sources"], plan.sources(), exact_source=exact_source)
    seen, carry, queue, sigs, checked = set(), {}, [], {}, []
    for slot, row in zip(plan.assignments(), data["rows"], strict=True):
        grade, spec, sig = check_turn(row, slot, carry, seen)
        checked.append(grade)
        queue.append(spec)
        sigs[str(row["order"])] = sig
    require(len(carry) == 112 and len(checked) == len(seen) == 220, "Missing workspaces")
    require(Counter(r["series"] for r in checked) == plan.COUNTS, "Group lengths")
    require(plan.packed(queue) == data["queue_sha256"] == QUEUE, "Original schedule")
    require(plan.packed(sigs) == data["inputs_sha256"] == SIGNATURES, "Original inputs")
    manifests(checked, queue)
    judges = data["judges"]
    require(plan.packed([j["labels"] for j in judges]) == data["blind_sha256"] == BLIND, "Labels")
    votes = evaluate(judges, [r for r in checked if r["series"] == "tooltip"], seen)
    require(set(data["power_events"]) == set(plan.COUNTS), "Missing power observations")
    for values in data["power_events"].values():
        require(
            isinstance(values, list) and all(t in (1, 42, 107, 506, 507) for t in values), "Power"
        )
    return checked, votes


def decisions(rows, votes, power):
    """Keep the CI threshold, two control gates and writing follow-up separate."""
    history = [r for r in rows if r["series"] == "history"]
    main = generalization(history, arm="J")
    if power["history"] or any(not r["complete"] for r in history if r["arm"] in ("A", "J")):
        main["time"]["passed"] = False
    if any(r["usage"] is None for r in history if r["arm"] in ("A", "J")):
        main["tokens"]["passed"] = False
    main["passed"] = main["quality"] and (main["time"]["passed"] or main["tokens"]["passed"])
    outcome = {"history": main}
    for series in ("simple", "nearby", "tooltip"):
        subset = [r for r in rows if r["series"] == series]
        pairs = paired(subset, arm="D")
        times = sorted(d["prepare_ns"] for _, d in pairs)
        p95 = times[math.ceil(len(times) * 0.95) - 1] / 1e9
        latency = ratio(subset, "elapsed_ns", arm="D")
        valid = all(r["complete"] and not r["added_bytes"] for r in subset)
        if series == "tooltip":
            quality = all(
                not judge[a["order"]] or judge[d["order"]] for a, d in pairs for judge in votes
            )
            quality &= all(not g["ci_detail"] for _, d in pairs for g in d["blind_grades"])
        else:
            quality = all(d["correct"] for _, d in pairs)
        timing = latency <= 1.2 and p95 < 1 and not power[series]
        outcome[series] = dict(
            passed=valid and quality and timing,
            complete_unchanged=valid,
            quality=quality,
            timing=timing,
            p95_seconds=p95,
            time_ratio=latency,
        )
    return outcome


def analyze(data, *, exact_source=True):
    rows, votes = verify(data, exact_source=exact_source)
    for r in rows:
        if r["series"] == "tooltip":
            r["blind_grades"] = [
                judge["grades"][entry["name"]]
                for judge in data["judges"]
                for entry in judge["labels"]
                if entry["row"] == r["order"]
            ]
    return rows, votes, decisions(rows, votes, data["power_events"])


def inspect_case(number, rows, destination=None):
    """Display the exact question and reply. Optionally reproduce only the original inputs."""
    slot = next(s for s in plan.assignments() if s[0]["order"] == number)
    meta, task, files, expected, _, _ = slot
    sent, route = rebuild(meta["arm"], task, files)
    if destination is not None:
        write_inputs(destination, files)
    print(json.dumps(meta))
    print("Original task:", task.decode())
    print("Preparation:", route)
    if sent != task:
        print(sent[len(task) :].decode())
    print("Recorded answer:", rows[number - 1]["answer"])
    if meta["series"] == "tooltip":
        print("Two assessments:", json.dumps(rows[number - 1]["blind_grades"]))
    else:
        print("Expected answer and file:", json.dumps(expected))
        if expected[1] is not None:
            print("Recorded file:", json.dumps(rows[number - 1]["file_lines"]))


def load(path=FILE):
    raw = path.read_bytes()
    require(plan.sha(raw) == RECORDING, "Recording digest differs from the published results")
    return json.loads(raw, object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--exact-source", action="store_true", help="also require the measured runtime files"
    )
    view = parser.add_mutually_exclusive_group()
    view.add_argument("--case", type=int, help="inspect a turn from 1 through 220")
    view.add_argument("--manifests", action="store_true", help="print only workspace maps as JSON")
    parser.add_argument("--output", type=Path, help="new folder for that turn's supplied inputs")
    args = parser.parse_args()
    if args.case is not None and not 1 <= args.case <= 220:
        parser.error("Expected a case number from 1 to 220.")
    if args.output is not None and (args.case is None or args.output.exists()):
        parser.error("Use --case and a new output directory.")
    rows, votes, gates = analyze(load(), exact_source=args.exact_source)
    if args.manifests:
        maps = manifests(rows, (slot[-1] for slot in plan.assignments()))
        print(json.dumps(maps, sort_keys=True, separators=(",", ":")))
        return
    print("Verified 220 assignments and 2 blind assessments")
    print("Setup includes host preparation. Total tokens include cached input.")
    print("Group, arm, correct, seconds, total tokens, fresh input + output")
    for series in plan.COUNTS:
        subset = [r for r in rows if r["series"] == series]
        if series == "history":
            subset = [r for r in subset if r["stage"] > 1]
        for arm in sorted({r["arm"] for r in subset}):
            group = [r for r in subset if r["arm"] == arm]
            if series == "tooltip":
                correct = [sum(j[r["order"]] for r in group) for j in votes]
            else:
                correct = sum(r["correct"] for r in group)
            seconds = round(sum(r["elapsed_ns"] for r in group) / 1e9, 2)
            volume = []
            for field in ("tokens", "fresh"):
                values = [r[field] for r in group]
                volume.append(sum(values) if None not in values else "unknown")
            print("history 2+" if series == "history" else series, arm, correct, seconds, *volume)
    print(json.dumps(gates, indent=2))
    if args.case is not None:
        inspect_case(args.case, rows, args.output)


if __name__ == "__main__":
    main()
