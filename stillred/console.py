"""Terminal output and a self-contained example using the production parser."""

import json

from .history import History, Report, resolve
from .junit import parse

REASONS = {
    "absent": "not in the latest report",
    "lane_missing": "lane did not report",
    "ambiguous": "ambiguous result (multiple outcomes, retries or duplicate cases)",
    "skipped": "skipped on rerun",
    "failed": "failed on the latest run",
}
PREVIEW = 20


def quoted(value: str | dict) -> str:
    """Keep terminal controls and CI service prefixes out of printed data."""
    return _escape(json.dumps(value, separators=(",", ":")))


def _escape(text: str) -> str:
    return text.replace("##", r"\u0023\u0023").replace("::", r"\u003a\u003a")


def _title(row: dict) -> str:
    return f"[{row['lane']}] {quoted(row['classname'])} :: {quoted(row['name'])}"


def _outstanding(history: History, row: dict, *, markup: bool = False) -> str:
    head = history.head.get(row["lane"])
    note = REASONS[row["state"]]
    quote = "`" if markup else ""
    if head and head != row["last_failure"]:
        note += f" ({quote}{head}{quote})"
    return f"failed in {quote}{row['last_failure']}{quote} -> {note}"


def markdown(history: History) -> str:
    """A bounded checklist for a CI summary. Never turn test names into Markdown."""
    pending = history.unresolved
    lines = [
        f"**StillRed** | Run {history.latest} | {len(pending)} unverified | "
        f"{len(history.verified)} later passed",
        "",
    ]
    for row in pending[:PREVIEW]:
        # Identifiers are printable JSON strings. Escape the code span delimiter too.
        case = f"{quoted(row['classname'])} / {quoted(row['name'])}".replace("`", r"\u0060")
        lines.append(f"- [ ] `{row['lane']}` `{case}` {_outstanding(history, row, markup=True)}")
    if len(pending) > PREVIEW:
        lines.extend(
            ["", f"**{len(pending) - PREVIEW} more unverified.** See `status --json` for all."]
        )
    if pending:
        lines.append("")
    lines.append("Covers the supplied reports. Check the test runner and missing jobs separately.")
    return "\n".join(lines)


def render(history: History, *, full: bool = False) -> str:
    unit = "run" if history.runs == 1 else "runs"
    lines = [
        f"Run {history.latest}  |  {history.runs} {unit}  |  "
        f"{len(history.unresolved)} unverified  |  {len(history.verified)} later passed"
    ]
    for row in history.unresolved if full else history.unresolved[:PREVIEW]:
        lines += [f"  ? {_title(row)}", f"    {_outstanding(history, row)}"]
    if not full and len(history.unresolved) > PREVIEW:
        lines.append(f"  ... {len(history.unresolved) - PREVIEW} more. Use --all or --json.")
    if not history.unresolved:
        lines.append("  No unverified failures in this history. Build health is separate.")
    if full:
        for row in history.verified:
            lines += [
                f"  + {_title(row)}",
                f"    failed in {row['last_failure']} -> passed in {row['verified_by']}",
            ]
    return "\n".join(lines)


def demo() -> str:
    runs = []
    lines = ["StillRed  /  Can we close the checkout failure?", ""]
    for number, (name, result) in enumerate(
        [("test_coupon", "<failure/>"), ("test_guest", ""), ("test_coupon", "")], 1
    ):
        data = (
            f'<testsuite><testcase classname="checkout" name="{name}">'
            f"{result}</testcase></testsuite>"
        ).encode()
        cases, _ = parse(data)
        filename = f"{number}-linux.xml"
        runs.append(Report(number, "linux", filename, cases))
        outcome = "FAIL" if result else "PASS"
        lines.append(f"  {filename}  {outcome}  {name}")
        if number > 1:
            lines.extend(["", render(resolve(runs), full=True), ""])
    lines.extend(
        [
            "In a source checkout, try the green rerun with six missing cases.",
            "  python examples/green.py --save demo-reports",
            "  python -m stillred status demo-reports",
            "",
            "With the installed command, inspect your own numbered XML files.",
            "  stillred status reports/ --all",
        ]
    )
    return "\n".join(lines)
