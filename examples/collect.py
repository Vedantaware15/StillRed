"""Check one Linux CI lane after downloading one artifact per attempt."""

import argparse
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stillred.__main__ import main as stillred  # noqa: E402
from stillred.files import MAX_FILES, MAX_TOTAL, _listing, _read, _stamp  # noqa: E402
from stillred.history import InvalidHistory  # noqa: E402

LANE = "linux-py314"


def check(inbox: Path, run: str, attempt: str) -> int:
    """Require a complete inventory before treating any XML as evidence."""
    if not re.fullmatch(r"[1-9][0-9]*", run) or not re.fullmatch(r"[1-9][0-9]{0,2}", attempt):
        raise InvalidHistory("Set GITHUB_RUN_ID and GITHUB_RUN_ATTEMPT to positive integers.")
    count = int(attempt)
    if count > MAX_FILES:
        raise InvalidHistory("Too many attempts for a single history.")
    _stamp(inbox.lstat(), directory=True)
    expected = {f"junit-{run}-{n}-{LANE}": n for n in range(1, count + 1)}
    found = {p.name for p in inbox.iterdir()}
    if lost := expected.keys() - found:
        raise InvalidHistory(f"Missing artifact {min(lost)}. Check every attempt.")
    if found != expected.keys():
        raise InvalidHistory(
            "Unexpected artifacts. Download this run and lane into a fresh folder."
        )

    # Work on finished artifacts in a trusted, private directory with no concurrent writers.
    inventory = []
    for artifact, number in expected.items():
        folder = inbox / artifact
        _stamp(folder.lstat(), directory=True)
        filename = f"{number}-{LANE}.xml"
        if [p.name for p in folder.iterdir()] != [filename]:
            raise InvalidHistory(f"Expected exactly {filename} in {artifact}.")
        inventory.append(_listing(folder)[number, LANE])

    with tempfile.TemporaryDirectory() as temp:
        remaining = MAX_TOTAL
        for path, stamp in inventory:
            report = _read(path, stamp)
            remaining -= len(report)
            if remaining < 0:
                raise InvalidHistory("History exceeds the byte limit.")
            (Path(temp) / path.name).write_bytes(report)
        return stillred(["check", temp, "--markdown"])


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inbox", help="fresh artifact download directory, with folders kept separate")
    args = cli.parse_args()
    if not args.inbox.strip():
        cli.error("Specify a download directory.")
    try:
        return check(
            Path(args.inbox),
            os.environ.get("GITHUB_RUN_ID", ""),
            os.environ.get("GITHUB_RUN_ATTEMPT", ""),
        )
    except InvalidHistory as exc:
        print(f"Cannot collect: {exc}", file=sys.stderr)
    except (OSError, KeyError):
        print("Cannot collect: check the download and temporary directories.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
