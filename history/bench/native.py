"""Strong control for this corpus only. Assumes trusted, unique, simple pytest records."""

import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET


def summary(directory):
    failures = {}
    files = sorted(directory.glob("*.xml"), key=lambda p: int(p.name.split("-")[0]))
    for path in files:
        lane = path.stem.split("-", 1)[1]
        for case in ET.parse(path).iter("testcase"):
            key = lane, case.get("classname"), case.get("name")
            if case.find("failure") is not None or case.find("error") is not None:
                failures[key] = [path.name, None]
            elif key in failures and case.find("skipped") is None:
                failures[key][1] = path.name
    rows = [list(key) + value for key, value in sorted(failures.items())]
    return (
        "\n\nLocal pytest history [lane, class, name, last failure, later pass or null]\n"
        + json.dumps(rows)
    )


if __name__ == "__main__":
    task = sys.stdin.buffer.read()
    sys.stdout.buffer.write(task + summary(Path(sys.argv[1])).encode("utf-8"))
    print("native helper", file=sys.stderr)
