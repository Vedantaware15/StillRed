"""Command line entry point."""

import sys

from . import __version__

EMPTY = "Empty report directory. Use . for the current folder."


def main(argv: list[str] | None = None) -> int:
    values = sys.argv[1:] if argv is None else argv

    import argparse
    from pathlib import Path

    def directory(value: str) -> Path:
        if not value.strip():
            raise argparse.ArgumentTypeError(EMPTY)
        return Path(value)

    cli = argparse.ArgumentParser(
        prog="stillred",
        allow_abbrev=False,
        description="Find failures that a green rerun never verified.",
        epilog="Start with 'stillred demo'. Use one directory per change and test scope.",
    )
    cli.add_argument("--version", action="version", version=f"stillred {__version__}")
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="see a skipped verification in three reports")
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
