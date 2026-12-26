"""Optional live Windows replication. Inspect the schedule for free with design.py."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import lastfailed
import policy
from artifacts import read_lines
from design import project_key
from followup import artifact_name, material, plan
from study import ROOT, correct


def table(mapping):
    fields = [
        json.dumps(key) + "=" + (table(v) if isinstance(v, dict) else json.dumps(v))
        for key, v in mapping.items()
    ]
    return "{" + ",".join(fields) + "}"


def arguments(exe, folder):
    """Same model defaults and common isolation settings as the recorded comparison."""
    files = {
        ":root": "read",
        str(Path.home()): "deny",
        str(folder): "write",
        str(exe.parent): "read",
        str(Path(sys.base_prefix)): "read",
    }
    env = {
        "TEMP": str(folder / ".tmp"),
        "TMP": str(folder / ".tmp"),
        "PYTHONUTF8": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    permissions = {"filesystem": files, "network": {"enabled": False}}
    return [
        str(exe),
        "--no-daemon",
        "-a",
        "never",
        "-c",
        'windows.sandbox="mxc"',
        "-c",
        'default_permissions="study"',
        "-c",
        "permissions.study=" + table(permissions),
        "-c",
        "project_doc_max_bytes=0",
        "-c",
        'web_search="disabled"',
        "-c",
        "features.memories=false",
        "-c",
        "memories.use_memories=false",
        "-c",
        "memories.generate_memories=false",
        "-c",
        'shell_environment_policy.inherit="core"',
        "-c",
        "allow_login_shell=false",
        "-c",
        "shell_environment_policy.set=" + table(env),
        "exec",
        "--ignore-user-config",
        "--no-subagents",
        "--ephemeral",
        "--skip-git-repo-check",
        "--json",
        "-C",
        str(folder),
        "-",
    ]


def transform(arm, task, reports, first):
    if arm == "A" or (arm == "N" and first):
        return task
    python = [sys.executable, "-B"]
    if arm == "K":
        command = [*python, "-m", "stillred", "brief", str(reports), "--explain"]
    elif arm == "S":
        command = [*python, str(ROOT / "strong.py"), str(reports)]
    elif arm == "N":
        command = [*python, str(ROOT / "native.py"), str(reports)]
    else:
        raise ValueError("Unknown setup")
    return subprocess.run(
        command, input=task, cwd=ROOT.parent, capture_output=True, check=True, timeout=20
    ).stdout


def ensure_workspace(folder, files, first, *, after=False):
    if first:
        folder.mkdir()
        (folder / ".tmp").mkdir()
        (folder / "reports").mkdir()
    for path in (folder, folder / "reports", folder / ".tmp"):
        if not path.is_dir() or path.resolve() != path:
            raise ValueError("Unexpected directory or link")
    for key, blob in files.items():
        path = folder / key
        if not path.exists() and not after:
            with path.open("xb") as stream:
                stream.write(blob)
        if path.resolve() != path or path.stat().st_nlink != 1 or path.read_bytes() != blob:
            raise ValueError("Input changed")
    wanted = {folder / key for key in files if key.startswith("reports/")}
    if set((folder / "reports").iterdir()) != wanted:
        raise ValueError("Unexpected report in workspace")


def attempt(exe, folder, log, task, arm, first, row):
    command = arguments(exe, folder)
    env = dict(os.environ, PYTHONUTF8="1")
    row["start"] = time.perf_counter_ns()
    sent = transform(arm, task, folder / "reports", first)
    row["prepare_ns"] = time.perf_counter_ns() - row["start"]
    row["context"] = sent != task
    # Write as events arrive. A timeout may leave a final, partial JSON line.
    with log.open("xb") as out, log.with_suffix(".stderr").open("xb") as err:
        try:
            result = subprocess.run(
                command, input=sent, cwd=folder, stdout=out, stderr=err, env=env, timeout=300
            )
            row["exit"] = result.returncode
        finally:
            row["elapsed_ns"] = time.perf_counter_ns() - row["start"]
    events = [json.loads(line) for line in log.read_bytes().splitlines() if line.strip()]
    items = [e["item"] for e in events if e["type"] == "item.completed"]
    messages = [
        e["text"]
        for e in items
        if e["type"] == "agent_message" and e.get("phase") == "final_answer"
    ]
    usage = [e["usage"] for e in events if e["type"] == "turn.completed"]
    row["answer"] = messages[0] if len(messages) == 1 else None
    row["usage"] = usage[0] if len(usage) == 1 else None
    row["shell_exits"] = [e["exit_code"] for e in items if e["type"] == "command_execution"]
    if result.returncode or row["answer"] is None or not row["usage"]:
        raise RuntimeError("Incomplete turn")


def record(exe, output, number, assignment, build=material):
    block, project, stage, arm = assignment
    key = project_key(*assignment)
    folder = output / hashlib.sha256(key.encode()).hexdigest()[:12]
    task, files, expected = build(project, stage, block)
    first = stage == 1 or project == "zero" or build is policy.material
    row = dict(
        order=number,
        block=block,
        project=project,
        stage=stage,
        arm=arm,
        answer=None,
        usage=None,
        file_lines=None,
        complete=False,
        correct=False,
    )
    try:
        ensure_workspace(folder, files, first)
        attempt(exe, folder, output / f"{number:03}.jsonl", task, arm, first, row)
        ensure_workspace(folder, files, False, after=True)
        if expected[1] is not None:
            candidate = folder / (artifact_name(block, stage) if project == "zero" else "rerun.txt")
            if (
                candidate.is_file()
                and candidate.resolve() == candidate
                and candidate.stat().st_nlink == 1
                and candidate.stat().st_size <= 65536
            ):
                row["file_lines"] = read_lines(candidate.read_bytes())
        row["correct"] = correct(row["answer"], row["file_lines"], expected)
        row["complete"] = True
    except (
        subprocess.SubprocessError,
        OSError,
        ValueError,
        RuntimeError,
        LookupError,
        TypeError,
    ) as exc:
        row["failure"] = type(exc).__name__
        raise SystemExit(
            f"Stopped at assignment {number}. Inspect private logs before retrying."
        ) from exc
    finally:
        if "start" in row:
            elapsed = time.perf_counter_ns() - row.pop("start")
            row.setdefault("elapsed_ns", elapsed)
        with (output / "results.jsonl").open("a", encoding="utf8") as stream:
            stream.write(json.dumps(row) + "\n")
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--codex", type=Path, required=True, help="trusted installed Codex executable"
    )
    parser.add_argument("--output", type=Path, required=True, help="new private scratch directory")
    parser.add_argument(
        "--live",
        required=True,
        choices=[
            "one",
            "all",
            "near",
            "lastfailed",
            "upstream",
            "policy",
            "calibration",
            "twins",
            "limits",
        ],
        help="Runs live model turns. See the study for counts and permission requirements.",
    )
    parser.add_argument("--reports", type=Path, help="matched public inputs for --live upstream")
    args = parser.parse_args()
    if (args.live == "upstream") != (args.reports is not None):
        parser.error("Use --reports with --live upstream only. See bench/project-tests.md.")
    if os.name != "nt":
        parser.error("The recorded sandbox policy targets Windows.")
    exe = args.codex.resolve(strict=True)
    if not exe.is_file() or exe.name.lower() != "codex.exe" or exe.parent == Path.home():
        parser.error("Select the installed codex.exe in its own runtime directory.")
    if args.live == "upstream":
        import upstream

        order = upstream.plan()
        build = upstream.material(args.reports)
    elif args.live == "policy":
        order = policy.plan()
        build = policy.material
    elif args.live == "lastfailed":
        order = lastfailed.plan()
        build = lastfailed.material
    elif args.live in {"calibration", "twins", "limits"}:
        import twins

        order = twins.plan(args.live)
        build = twins.material
    else:
        order = plan(near=args.live == "near")
        build = material
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    for number, assignment in enumerate(order, 1):
        row = record(exe, output, number, assignment, build)
        print(number, *assignment, row["correct"], row["elapsed_ns"] / 1e9, flush=True)
        if args.live == "one":
            break


if __name__ == "__main__":
    main()
