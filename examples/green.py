"""Replay the TOML dependency upgrade from the public study, entirely offline."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "history" / "bench"))
from study import data, normalized  # noqa: E402


def replay(directory):
    for job in data("config")[:2]:
        target = directory / (job["job"] + ".xml")
        with target.open("xb") as file:
            file.write(normalized(job))
        print(
            f"{target.name}  {job['package']}  {len(job['tests'])} cases  {len(job['failed'])} failed"
        )

    command = [sys.executable, "-B", "-m", "stillred", "check", str(directory), "--json"]
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, timeout=15)
    if result.returncode != 1:
        raise SystemExit("Expected an unverified failure in the two-report history.")
    doc = json.loads(result.stdout)
    print(f"\nLater passed: {doc['verified_count']}   Still unverified: {doc['unresolved_count']}")
    for item in doc["unresolved"]:
        print(f"  {item['name']}  failed in {item['last_failure']}  ({item['state']})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path, help="keep both XML reports in a new directory")
    args = parser.parse_args()
    if args.save is not None:
        try:
            args.save.mkdir(parents=True)
        except OSError:
            parser.error("Choose a new, writable directory. Existing folders are never replaced.")
        replay(args.save.resolve())
        return
    with TemporaryDirectory() as temp:
        replay(Path(temp))


if __name__ == "__main__":
    main()
