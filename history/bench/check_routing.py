"""Replay the 0.2.0 wording study offline with the checkout's real CLI and XML reader."""

import hashlib
import io
import json
import os
import sys
import tempfile
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stillred import __main__ as cli
from stillred import files

HERE = Path(__file__).resolve().parent
TASKS = HERE / "evidence" / "tasks.json"
CORPUS = "c7f48a61ddee8a3fce5b20b535ed4ab5fced37c559a6b0dd160e6f35fc01466f"
LANES = ("linux", "windows", "macos", "nightly", "payments", "preview")
MIXED = {
    "1-linux": "checkout! refund! tax! cart! stock! fee! gift!",
    "1-windows": "tax fee! windows!",
    "1-preview": "preview!",
    "2-linux": "checkout? refund tax? stock stock fee gift!",
    "2-windows": "tax fee windows!",
    "3-linux": "checkout refund! fee gift!",
    "3-windows": "tax fee windows",
    "4-linux": "checkout refund! tax? stock stock fee gift! discount! other?",
    "4-windows": "tax fee windows new!",
}
# Exact expected suffixes, including the table, delimiters and whitespace.
SUFFIX = {
    "mixed": "ab1e827cd5dfdcc50fab1e0db25bd45b5c9d1346633d7be2432bf0ba0a561e63",
    "lanes": "0ceb9b97c76d45d1e4f12597342027d1d966ee867bba332535f06ce43fc6e4ff",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(folder):
    return {p.name: digest(p.read_bytes()) for p in sorted(folder.iterdir())}


def seed(folder, kind):
    """Rebuild the original synthetic reports. ! means failure, ? means skipped."""
    folder.mkdir()
    mixed = kind == "mixed"
    runs = ("append! refresh! keep", "append refresh? keep", "keep")
    reports = MIXED
    if not mixed:
        reports = {f"{n}-{lane}": tests for lane in LANES for n, tests in enumerate(runs, 1)}
    for report, tests in reports.items():
        suite = ET.Element("testsuite")
        if mixed:
            suite.attrib.update(name="payments", time="12.4")
        for token in tests.split():
            case = ET.SubElement(
                suite,
                "testcase",
                classname="Payments" if mixed else "checkout",
                name="test_" + token.rstrip("!?"),
            )
            if token[-1] in "!?":
                ET.SubElement(case, "failure" if token.endswith("!") else "skipped")
        data = ET.tostring(suite, encoding="utf-8", xml_declaration=not mixed)
        (folder / f"{report}.xml").write_bytes(data)
    return snapshot(folder)


class Monitor:
    """Observe attempts, opens and returned bytes separately. Never replace a read result."""

    active = False

    def note(self, event, path):
        if self.active and isinstance(path, (str, bytes, os.PathLike)):
            source = Path(os.path.abspath(os.fsdecode(path)))
            if source.is_relative_to(self.folder):
                self.touched = True
                if event == "open":
                    self.opened.append(source.name)

    def audit(self, event, args):
        if self.active and event in ("open", "os.scandir", "os.listdir"):
            self.note(event, args[0])

    def trace(self, frame, event, arg):
        if event == "call" and frame.f_code is files.load.__code__:
            self.touched = True
        if event == "return" and frame.f_code is files._read.__code__ and isinstance(arg, bytes):
            self.read.append((frame.f_locals["path"].name, digest(arg)))

    def metadata(self, method):
        def call(path, *args, **kwargs):
            self.note("metadata", path)
            return method(path, *args, **kwargs)

        return call

    def observe(self, folder, task, no_history=False):
        args = ["brief", "--explain", str(folder)]
        if no_history:
            args.append("--no-history")
        self.folder, self.touched, self.opened, self.read = folder, False, [], []
        error = io.StringIO()
        with (
            io.TextIOWrapper(io.BytesIO(task), encoding="utf-8") as source,
            io.TextIOWrapper(io.BytesIO(), encoding="utf-8") as target,
            patch.object(sys, "stdin", source),
            redirect_stdout(target),
            redirect_stderr(error),
        ):
            previous = sys.getprofile()
            self.active = True
            sys.setprofile(self.trace)
            try:
                rc = cli.main(args)
            finally:
                sys.setprofile(previous)
                self.active = False
            output = target.buffer.getvalue()
        require(rc == 0 and output.startswith(task), "CLI failure or changed task bytes")
        extra = output[len(task) :]
        reason = error.getvalue().strip()
        if no_history:
            require(reason == "no_add (--no-history)", "Missing explicit bypass")
        else:
            require(reason == "added" if extra else reason.startswith("no_add"), reason)
        return extra


def observe_all(groups):
    monitor = Monitor()
    sys.addaudithook(monitor.audit)
    with tempfile.TemporaryDirectory() as temp, ExitStack() as stack:
        for method in ("stat", "lstat", "access", "readlink"):
            observer = monitor.metadata(getattr(os, method))
            stack.enter_context(patch.object(os, method, observer))
        root = Path(temp).resolve()
        fixtures = {kind: seed(root / kind, kind) for kind in SUFFIX}
        # A positive control also shows the distinction between a read and an addition.
        short = root / "single"
        short.mkdir()
        name = "1-linux.xml"
        (short / name).write_bytes((root / "mixed" / name).read_bytes())
        extra = monitor.observe(short, b"Which CI failures remain unverified?")
        require(
            monitor.touched
            and monitor.opened == [name]
            and monitor.read == [(name, fixtures["mixed"][name])]
            and not extra,
            "Expected a read followed by abstention on a single report",
        )

        for group in groups:
            kind = group["fixture"]
            folder, reports = root / kind, fixtures[kind]
            ending = {"none": b"", "CRLF": b"\r\n"}[group["ending"]]
            for row in group["tasks"]:
                task = row["task"].encode("utf-8") + ending
                extra = monitor.observe(folder, task)
                if monitor.opened or monitor.read or extra:
                    require(
                        monitor.touched
                        and sorted(monitor.opened) == sorted(reports)
                        and sorted(monitor.read) == sorted(reports.items()),
                        f"{row['id']} incomplete reads",
                    )
                if extra:
                    require(digest(extra) == SUFFIX[kind], f"{row['id']} unexpected suffix")
                observation = {
                    "access": monitor.touched,
                    "opens": len(monitor.opened),
                    "reads": len(monitor.read),
                    "appended_bytes": len(extra),
                }
                bypass = monitor.observe(folder, task, no_history=True)
                require(
                    not (monitor.touched or monitor.opened or monitor.read or bypass),
                    f"{row['id']} --no-history touched reports or changed stdin",
                )
                yield row, observation
        for kind, before in fixtures.items():
            require(snapshot(root / kind) == before, "Changed report contents")


def summary(name, rows):
    wanted = [r for r in rows if r["expect"] == "attach"]
    forbidden = [r for r in rows if r["expect"] == "no_read"]
    added = [r for r in rows if r["observed"]["appended_bytes"]]
    unexpected = [r for r in added if r["expect"] != "attach"]
    missed = [r for r in wanted if not r["observed"]["appended_bytes"]]
    accesses = [r for r in forbidden if r["observed"]["access"]]
    reads = sum(bool(r["observed"]["reads"]) for r in rows)
    print(
        f"{name:16} n={len(rows):3} read={reads:2} added={len(added):2} "
        f"wanted={len(wanted) - len(missed)}/{len(wanted)} "
        f"unexpected={len(unexpected)}/{len(rows) - len(wanted)} "
        f"no_read violations={len(accesses)}/{len(forbidden)}"
    )
    return list(dict.fromkeys(r["id"] for r in missed + unexpected + accesses))


def main():
    blob = TASKS.read_bytes().replace(b"\r\n", b"\n")
    require(digest(blob) == CORPUS, "Wording or recorded observations changed")
    record = json.loads(blob)
    for filename, expected in record["runtime_sha256"].items():
        data = (HERE.parent / "stillred" / filename).read_bytes().replace(b"\r\n", b"\n")
        require(digest(data) == expected, f"{filename} differs from the measured source")
    groups = record["sets"]
    rows = [row for group in groups for row in group["tasks"]]
    require(len(rows) == len({r["id"] for r in rows}) == 376, "Unexpected task set")
    for row, observed in observe_all(groups):
        require(row["observed"] == observed, f"{row['id']} changed behavior to {observed}")
    for group in groups:
        summary(group["id"], group["tasks"])
        for language in ("en", "vi"):
            summary(f"  {language}", [r for r in group["tasks"] if r["language"] == language])
    for role in ("regression", "post-lock"):
        subset = [r for group in groups if group["role"] == role for r in group["tasks"]]
        exceptions = summary(role, subset)
        print("  Mismatches", ", ".join(exceptions))
        for language in ("en", "vi"):
            summary(f"  {language}", [r for r in subset if r["language"] == language])
    prior = {r["task"] for group in groups[:-1] for r in group["tasks"]}
    summary("new strings", [r for r in groups[-1]["tasks"] if r["task"] not in prior])
    print(f"Reproduced {len(rows)} observations including known errors. All bypasses passed.")


if __name__ == "__main__":
    main()
