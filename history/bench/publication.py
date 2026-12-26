"""Validate the 0.2 recordings, including the two earlier calibration builds.

Never use an evidence field as a path or command. All schedules, files to
read, task builders and scoring rules are selected by local code.
"""

import json
import re
import tempfile
from pathlib import Path

import lastfailed
import policy
import strong
import twins
import upstream
from artifacts import matches
from design import project_key
from followup import material
from study import ROOT, correct
from verify import EVIDENCE, assignments, digest, require

SECTIONS = {
    "calibration": {"pre1": 12, "pre2": 12, "frozen": 12},
    "replication": {"release": 104, "guard": 32, "rollback": 32, "upstream": 32, "policy": 8},
    "twins": {"twins": 144},
    "limits": {"limits": 8},
}
FIELDS = ("order", "block", "project", "stage", "arm")
BENCH = (
    "alternate.json artifacts.py capture.py collect_projects.py contracts.py controls.py "
    "design.py evidence/lastfailed-input.json followup.md followup.py lastfailed.py native.py "
    "policy.py probe.json project-tests.md protocol.md release.md replication.md rerun.py "
    "routing.md scope.md startup.md strong.py study.py upstream.py"
).split()
ADDITIONAL = "collect_twins.py twins.py twins.md evidence/twin-jobs.json wording.json".split()


def packed(data):
    return digest(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())


def fingerprint(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None


def metadata(exact):
    info = json.loads((EVIDENCE / "measurements.json").read_bytes())
    require(info["format"] == 1 and fingerprint(info["cli_sha256"]), "Recording format")
    require(set(info["files"]) == {f"{k}.jsonl" for k in SECTIONS}, "Unexpected data file")
    expected = {k: n for group in SECTIONS.values() for k, n in group.items()}
    require({k: v["n"] for k, v in info["series"].items()} == expected, "Unexpected plan")
    for key, entry in info["series"].items():
        require(fingerprint(entry["protocol_sha256"]), "Protocol reference")
        if key in ("pre1", "pre2"):
            delta = entry["source_changes"]
            changed = {"stillred/brief.py", "bench/upstream.py", "bench/replication.md"}
            require(set(delta) == changed, "Unexpected calibration differences")
            require(all(fingerprint(v) and info["sources"][k] != v for k, v in delta.items()), key)
    sources = [*(ROOT.parent / "stillred").glob("*.py"), *(ROOT / "data").glob("*.json")]
    sources.extend(ROOT / name for name in BENCH)
    for kind, paths in (("sources", sources), ("extra_sources", [ROOT / n for n in ADDITIONAL])):
        current = {p.relative_to(ROOT.parent).as_posix(): digest(p.read_bytes()) for p in paths}
        frozen = info[kind]
        require(current.keys() == frozen.keys(), "Source inventory changed")
        changed = sorted(k for k in current if current[k] != frozen[k])
        if changed:
            message = "Measured source differs in " + ", ".join(changed)
            require(not exact, message)
            print(message)
    return info


def read_section(info, section):
    require(section in SECTIONS, "Unknown data set")
    path = EVIDENCE / f"{section}.jsonl"
    data = path.read_bytes()
    require(digest(data) == info["files"][path.name], f"Changed {section} observations")
    rows = [json.loads(line) for line in data.splitlines()]
    expected = [k for k, n in SECTIONS[section].items() for _ in range(n)]
    require([r["series"] for r in rows] == expected, f"Order or length differs in {section}")
    return {key: [r for r in rows if r["series"] == key] for key in SECTIONS[section]}


def source_material(series, project, stage, block):
    if series == "upstream":
        info = json.loads(upstream.SOURCE.read_bytes())["reports"][project]
        files = {k: info["xml"][n - 1] for k, n in upstream.reports(block, stage)}
        target = upstream.answers(info, block, stage)
        return upstream.request(project, stage), files, target, None
    builder = {"rollback": lastfailed.material, "policy": policy.material}.get(series, material)
    if series not in SECTIONS["replication"]:
        builder = twins.material
    task, files, target = builder(project, stage, block)
    return task, {k: digest(v) for k, v in files.items()}, target, files


def plan(series):
    if series == "upstream":
        return upstream.plan()
    if series in SECTIONS["replication"]:
        return assignments(series)
    return twins.plan("calibration" if series in SECTIONS["calibration"] else series)


def rebuilt(arm, task, files):
    """Replay K and S on a fresh local copy. Never run a recorded shell command."""
    from stillred.brief import prepare

    if arm == "A":
        return task, "native"
    with tempfile.TemporaryDirectory() as folder:
        reports = Path(folder)
        for key, blob in files.items():
            require(key == "reports/" + Path(key).name, "Unexpected report path")
            (reports / Path(key).name).write_bytes(blob)
        return (prepare if arm == "K" else strong.prepare)(task, reports)


def check_completion(row, label):
    require(type(row["complete"]) is bool and fingerprint(row["log_sha256"]), label)
    empty = row["log_sha256"] == digest(b"")
    if row["complete"]:
        require(not empty and "interruption" not in row and row["usage"] is not None, label)
        return
    detail = row.get("interruption")
    require(isinstance(detail, dict) and fingerprint(detail.get("process_sha256")), label)
    for key in ("stdout_bytes", "usage_events", "final_answers"):
        require(type(detail[key]) is int and detail[key] >= 0, label)
    require(type(detail["exit_code"]) is int, label)
    require(type(detail["timed_out"]) is bool and type(detail["resource_exceeded"]) is bool, label)
    require(
        detail["exit_code"] != 0 or detail["usage_events"] != 1 or detail["final_answers"] != 1,
        label,
    )
    require(empty == (detail["stdout_bytes"] == 0), label)
    require((row["usage"] is None) == (detail["usage_events"] == 0), label)
    if not detail["final_answers"]:
        require(row["answer"] == "", label)
    if empty:
        require(
            not detail["final_answers"] and row["usage"] is None and row["shell_exits"] == [], label
        )
    if detail["timed_out"]:
        require(row["elapsed_ns"] >= 300 * 10**9, label)


def score(row, expected, label):
    """Regrade the actual reply and the file recorded immediately after that turn."""
    lines, checksum = row["file_lines"], row["file_sha256"]
    if lines is not None:
        require(isinstance(lines, list) and all(isinstance(x, str) for x in lines), label)
        require(expected[1] is not None and matches(lines, checksum), f"File changed at {label}")
    elif checksum is not None:
        require(expected[1] is not None and fingerprint(checksum), f"Unexpected file at {label}")
    check_completion(row, label)
    require(isinstance(row["answer"], str), label)
    ok = row["complete"] and correct(row["answer"], lines, expected)
    require(row["correct"] is ok, f"Score changed at {label}")
    for k in ("prepare_ns", "elapsed_ns", "extra_before", "extra_after", "added_bytes"):
        require(type(row[k]) is int and row[k] >= 0, label)
    require(row["prepare_ns"] < row["elapsed_ns"], label)
    require(
        isinstance(row["shell_exits"], list) and all(type(n) is int for n in row["shell_exits"]),
        label,
    )
    usage = row["usage"]
    if usage is None:
        return row | {"tokens": None, "fresh": None}
    require(usage and all(type(n) is int and n >= 0 for n in usage.values()), label)
    require(usage["input_tokens"] >= usage["cached_input_tokens"], label)
    require(usage.get("reasoning_output_tokens", 0) <= usage["output_tokens"], label)
    tokens = usage["input_tokens"] + usage["output_tokens"]
    return row | {"tokens": tokens, "fresh": tokens - usage["cached_input_tokens"]}


def verified_series(series, rows, meta, archived=None):
    repeat = series in SECTIONS["replication"]
    require(repeat == (archived is not None), f"Missing or unexpected reference for {series}")
    require(len(rows) == meta["n"], series)
    if repeat:
        require(len(rows) == len(archived), series)
        filename = "upstream.json" if series == "upstream" else f"{series}-contexts.json"
        contexts = json.loads((EVIDENCE / filename).read_bytes())["contexts"]
    queue, signatures, checked, tables = [], {}, [], {}
    extras = {}
    for i, (row, choice) in enumerate(zip(rows, plan(series), strict=True), 1):
        block, project, stage, arm = choice
        label = f"{series} #{i}"
        identity = dict(zip(FIELDS, (i, *choice), strict=True))
        require(all(row[k] == v and type(row[k]) is type(v) for k, v in identity.items()), label)
        require(row["series"] == series, label)
        task, hashes, expected, files = source_material(series, project, stage, block)
        workspace = digest(project_key(*choice).encode())[:12]
        require(row["extra_before"] == extras.get(workspace, 0), f"Workspace break at {label}")
        extras[workspace] = row["extra_after"]
        queue.append(
            identity
            | {
                "workspace": workspace,
                "task": task.decode(),
                "inputs": hashes,
                "expected": expected,
            }
        )
        require(digest(json.dumps(hashes, sort_keys=True).encode()) == row["inputs_sha256"], label)
        require(digest(task) == row["task_sha256"], label)
        if repeat:
            old = archived[i - 1]
            fields = (*FIELDS, "context", "inputs_sha256", "sent_sha256")
            require(all(row[k] == old[k] for k in fields), f"Changed replication input at {label}")
            suffix = contexts[row["context"]].encode() if row["context"] else b""
            if arm == "K":
                require(
                    row["route"] == "added" if suffix else row["route"].startswith("no_add ("),
                    label,
                )
            else:
                require(row["route"] == ("native helper" if suffix else "native"), label)
        else:
            sent, route = rebuilt(arm, task, files)
            require(sent.startswith(task) and route == row["route"], label)
            suffix = sent[len(task) :]
            if arm in "KS":
                tables.setdefault(choice[:3], {})[arm] = suffix
        require(len(suffix) == row["added_bytes"], label)
        require((digest(suffix) if suffix else None) == row["context"], label)
        require(digest(task + suffix) == row["sent_sha256"], label)
        if stage == 1 or arm == "A" or project == "zero" or series == "limits":
            require(not suffix, f"Unexpected evidence at {label}")
        signatures[str(i)] = {
            "task": row["task_sha256"],
            "sent": row["sent_sha256"],
            "bytes": len(suffix),
        }
        checked.append(score(row, expected, label))
    require(packed(queue) == meta["queue_sha256"], f"Schedule differs in {series}")
    require(packed(signatures) == meta["signatures_sha256"], f"Input bytes differ in {series}")
    for pair in tables.values():
        if pair.get("K") and pair.get("S"):
            neutral = pair["S"].replace(b"[CI check |", b"[StillRed |", 1)
            require(pair["K"] == neutral, "Evidence differs beyond the two source labels")
    return checked


def replicated(series, archived, *, exact=False):
    info = metadata(exact)
    rows = read_section(info, "replication")[series]
    return verified_series(series, rows, info["series"][series], archived)


def validate(archives, logs, exact):
    """Verify all 396 assignments against the plans and the 208 original assignments."""
    info = metadata(exact)
    groups = {}
    for section in SECTIONS:
        for key, rows in read_section(info, section).items():
            ref = archives[key] if section == "replication" else None
            groups[key] = verified_series(key, rows, info["series"][key], ref)
            for row in rows:
                stream = row["log_sha256"]
                if stream == digest(b""):
                    stream = row["interruption"]["process_sha256"]
                require(stream not in logs, "Repeated stream across recordings")
                logs.add(stream)
    return groups
