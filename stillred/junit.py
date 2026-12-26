"""A small JUnit dialect. Ignore logs and messages, never infer a pass from totals."""

from collections import Counter
from xml.parsers import expat

from .history import Identity, InvalidHistory, Result

MAX_CASES = 250_000
MAX_LABEL = 512
SUITES = {"testsuites", "testsuite"}
SUITE_ATTRIBUTES = {
    "name",
    "package",
    "id",
    "hostname",
    "file",
    "time",
    "timestamp",
    "assertions",
    "tests",
    "errors",
    "failures",
    "skipped",
    "disabled",
}
ANNOTATIONS = {"system-out", "system-err", "properties"}
OUTCOMES = {"failure": "failures", "error": "errors", "skipped": "skipped"}
RETRIES = {"flakyFailure", "flakyError", "rerunFailure", "rerunError"}
CASE_ATTRIBUTES = {
    "classname",
    "name",
    "time",
    "file",
    "line",
    "assertions",
    "url",
    "status",
    "result",
    "id",
    "timestamp",
}


def _forbid(*_args):
    raise InvalidHistory("XML namespaces, document types and entities are unsupported.")


def _label(attrs: dict[str, str], key: str) -> str:
    label = attrs.get(key, "")
    if not label.strip() or not label.isprintable() or len(label) > MAX_LABEL:
        raise InvalidHistory(f"Expected printable testcase {key} (1-{MAX_LABEL} characters).")
    return label


def _counts(attrs: dict[str, str], seen: Counter) -> None:
    if seen["mixed"] and any(key in attrs for key in OUTCOMES.values()):
        raise InvalidHistory("Conflicting testcase outcomes cannot validate suite totals.")
    for key in ("tests", "failures", "errors", "skipped", "disabled"):
        if key in attrs:
            value = attrs[key]
            if not (value.isascii() and value.isdigit() and len(value) <= 10):
                raise InvalidHistory(f"Invalid suite {key} count.")
            if int(value) != seen[key]:
                hint = " Check for missing cases or grouped subtests." if key == "tests" else ""
                raise InvalidHistory(f"Suite {key} count disagrees with testcase records.{hint}")


def parse(data: bytes, remaining: int = MAX_CASES) -> tuple[dict[Identity, Result], int]:
    """Stream the structure without retaining output, stack traces or properties."""
    cases: dict[Identity, Result] = {}
    tags: list[str] = []
    suites: list[tuple[dict, Counter]] = []
    marks: list[str] = []
    identity: Identity
    declared_pass = False
    size = 0

    def start(tag: str, attrs: dict[str, str]) -> None:
        nonlocal identity, size, declared_pass
        parent = tags[-1] if tags else None
        if len(tags) >= 24 or len(attrs) > 64:
            raise InvalidHistory("XML nesting or attribute limit exceeded.")
        if any(" " in key for key in attrs):
            raise InvalidHistory("Namespaced attributes are unsupported.")
        if tag in SUITES and (parent is None or parent in SUITES):
            if attrs.keys() - SUITE_ATTRIBUTES:
                raise InvalidHistory("Unsupported suite attribute. Check result and count fields.")
            suites.append((attrs, Counter()))
        elif tag == "testcase" and parent == "testsuite":
            size += 1
            if size > remaining:
                raise InvalidHistory("History has too many testcases.")
            if attrs.keys() - CASE_ATTRIBUTES:
                raise InvalidHistory("Unsupported testcase attribute.")
            status = attrs.get("status", "run")
            result = attrs.get("result", "completed")
            if status not in {"run", "passed", "success"} or result not in {
                "completed",
                "passed",
                "success",
            }:
                raise InvalidHistory("Unsupported testcase status or result.")
            declared_pass = status != "run" or result != "completed"
            identity = _label(attrs, "classname"), _label(attrs, "name")
            marks.clear()
            suites[-1][1]["tests"] += 1
        elif parent == "testcase" and (tag in OUTCOMES or tag in RETRIES):
            if declared_pass and tag in OUTCOMES:
                raise InvalidHistory("Testcase outcome contradicts a declared pass.")
            if len(marks) >= 128:
                raise InvalidHistory("Too many outcomes for a single testcase.")
            marks.append(tag)
        elif tag in ANNOTATIONS and (parent in SUITES or parent == "testcase"):
            pass
        elif tag == "property" and parent == "properties":
            pass
        elif parent in RETRIES and tag in {"stackTrace", "system-out", "system-err"}:
            pass
        else:
            raise InvalidHistory("Unsupported JUnit element or nesting.")
        tags.append(tag)

    def end(tag: str) -> None:
        tags.pop()
        if tag in SUITES:
            attrs, counts = suites.pop()
            _counts(attrs, counts)
            if suites:
                suites[-1][1].update(counts)
            return
        if tag != "testcase":
            return
        # Suite counters describe cases. Two skip markers on one case must
        # never account for a pass on a different case.
        if marks:
            outcomes = {OUTCOMES[m] for m in marks if m in OUTCOMES}
            suites[-1][1].update(outcomes)
            if len(outcomes) > 1:
                suites[-1][1]["mixed"] += 1
        previous = cases.get(identity)
        failure = any(mark != "skipped" for mark in marks)
        if previous or len(marks) > 1 or any(mark in RETRIES for mark in marks):
            result = Result("ambiguous", failure or bool(previous and previous.has_failure))
        elif failure:
            result = Result("failed", True)
        elif marks:
            result = Result("skipped", False)
        else:
            result = Result("passed", False)
        cases[identity] = result

    def characters(text: str) -> None:
        if tags and (tags[-1] in SUITES or tags[-1] == "testcase") and text.strip():
            raise InvalidHistory("Unexpected text outside a JUnit result element.")

    def declaration(version, encoding, _standalone):
        if version != "1.0":
            raise InvalidHistory("Use XML 1.0 reports.")
        codec = (encoding or "utf-8").lower()
        if codec == "us-ascii" and not data.isascii():
            raise InvalidHistory("Report contains bytes outside its declared US-ASCII encoding.")
        if codec not in ("utf-8", "utf8", "us-ascii"):
            raise InvalidHistory("Use UTF-8 JUnit reports.")

    if b"\x00" in data:
        raise InvalidHistory("Use UTF-8 JUnit reports.")
    parser = expat.ParserCreate(encoding="utf-8", namespace_separator=" ")
    parser.XmlDeclHandler = declaration
    parser.StartNamespaceDeclHandler = _forbid
    parser.StartDoctypeDeclHandler = _forbid
    parser.EntityDeclHandler = _forbid
    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = characters
    try:
        parser.Parse(data, True)
    except (expat.ExpatError, LookupError, UnicodeError, ValueError) as exc:
        if isinstance(exc, InvalidHistory):
            raise
        raise InvalidHistory("Malformed XML or unsupported encoding.") from None
    if not cases:
        raise InvalidHistory("A report contains no testcases.")
    return cases, size
