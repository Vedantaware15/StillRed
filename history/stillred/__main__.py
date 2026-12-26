"""Command line entry point."""

import sys

from . import __version__

EMPTY = "Empty report directory. Use . for the current folder."
BRIEF = "append relevant JUnit evidence to a task, otherwise pass it through"
USAGE = "usage: stillred brief [--no-history] [--explain] DIRECTORY [TASK]"


def brief_command(args: list[str]) -> int:
    """Keep the pipe independent of the other commands and their startup cost."""
    explain = False
    no_history = False
    fields = []
    for index, arg in enumerate(args):
        if arg == "--":
            fields.extend(args[index + 1 :])
            break
        if arg in {"-h", "--help"}:
            print(USAGE, BRIEF, sep="\n\n")
            print("\nRead a UTF-8 task from stdin if TASK is omitted.")
            print("Use --no-history to forward the task without reading DIRECTORY.")
            print("Use --explain to print the routing decision on stderr.")
            print("Wording is a heuristic. Review names from every lane before sharing.")
            return 0
        if arg == "--explain":
            explain = True
        elif arg == "--no-history":
            no_history = True
        elif arg.startswith("-") and arg != "-":
            print(f"{USAGE}\nUse -- before values starting with a dash.", file=sys.stderr)
            return 2
        else:
            fields.append(arg)
    if len(fields) not in (1, 2):
        print(USAGE, file=sys.stderr)
        return 2
    if not fields[0].strip():
        print(f"stillred: {EMPTY}", file=sys.stderr)
        return 2

    try:
        task = sys.stdin.buffer.read() if len(fields) == 1 else fields[1].encode("utf-8")
    except UnicodeEncodeError:
        print("stillred: inline tasks must be UTF-8. Use stdin for raw bytes.", file=sys.stderr)
        return 2
    if no_history:
        output, why = task, "no_add (--no-history)"
    else:
        from .brief import prepare

        output, why = prepare(task, fields[0])
    if explain:
        print(why, file=sys.stderr)
    sys.stdout.buffer.write(output)
    return 0


def main(argv: list[str] | None = None) -> int:
    values = sys.argv[1:] if argv is None else argv
    if values and values[0] == "brief":
        return brief_command(values[1:])

    import argparse
    from pathlib import Path

    def directory(value: str) -> Path:
        if not value.strip():
            raise argparse.ArgumentTypeError(EMPTY)
        return Path(value)

    cli = argparse.ArgumentParser(
        prog="stillred",
        description="Find failures that a green rerun never verified.",
        epilog="Start with 'stillred demo'. Use one directory per change and test scope.",
    )
    cli.add_argument("--version", action="version", version=f"stillred {__version__}")
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="see a skipped verification in three reports")
    commands.add_parser("brief", help=BRIEF)
    for name, help_text, note in (
        (
            "status",
            "show failures waiting for a same-lane pass",
            "Shows up to 20 unresolved results by default. Use check for a CI exit code.",
        ),
        (
            "check",
            "like status, exit 1 when verification is missing",
            "Exits with 0 for no unverified failures, 1 for unverified, 2 for invalid input. "
            "Keep your test runner's exit code too.",
        ),
        (
            "mcp",
            "serve a read-only snapshot over stdio (optional extra)",
            'Install from the checkout with python -m pip install ".[mcp]". '
            "Restart the server after adding reports.",
        ),
    ):
        cmd = commands.add_parser(
            name, help=help_text, description=help_text, epilog=note, allow_abbrev=False
        )
        cmd.add_argument(
            "directory", type=directory, help="folder of 1.xml, 2.xml or 1-linux.xml, ..."
        )
        if name in {"status", "check"}:
            formats = cmd.add_mutually_exclusive_group()
            formats.add_argument("--json", action="store_true", help="full JSON document")
            formats.add_argument(
                "--markdown", action="store_true", help="CI checklist of up to 20 unverified cases"
            )
            formats.add_argument(
                "--all", action="store_true", help="all rows including later passes"
            )
    args = cli.parse_args(values)
    if args.command == "brief":
        cli.error("Put brief before the option separator --.")

    from .console import demo, markdown, quoted, render

    if args.command == "demo":
        print(demo())
        return 0

    from .files import load
    from .history import InvalidHistory

    try:
        history = load(args.directory)
        if args.command == "mcp":
            from .server import serve

            serve(history)
            return 0
    except InvalidHistory as exc:
        print(f"stillred: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(quoted(history.document()))
    elif args.markdown:
        print(markdown(history))
    else:
        print(render(history, full=args.all))
    return int(args.command == "check" and bool(history.unresolved))


if __name__ == "__main__":
    raise SystemExit(main())
