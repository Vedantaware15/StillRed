"""Record one completed pytest job without overwriting a previous report."""

import argparse
import os
import sys
import tempfile
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

# Load the checkout under a private name. A project that imports stillred
# during collection must see its own installation, even in this process.
_source = Path(__file__).resolve().parents[1] / "stillred" / "__init__.py"
_spec = spec_from_file_location("_stillred_recorder", _source)
if _spec is None or _spec.loader is None:
    raise ImportError("Run the recorder from a StillRed checkout.")
_package = module_from_spec(_spec)
sys.modules[_spec.name] = _package
_spec.loader.exec_module(_package)

from _stillred_recorder.files import (  # noqa: E402
    FILENAME,
    MAX_FILE,
    MAX_FILES,
    MAX_TOTAL,
    _listing,
    _read,
    _stamp,
)
from _stillred_recorder.history import InvalidHistory  # noqa: E402
from _stillred_recorder.junit import MAX_CASES, parse  # noqa: E402


def _inside(path: Path, directory: Path) -> bool:
    if path.is_relative_to(directory):
        return True
    # Windows can spell an existing directory with or without the extended
    # path prefix. Even after resolve(), the two paths need not compare equal.
    return directory.is_dir() and any(
        part.is_dir() and part.samefile(directory) for part in (path, *path.parents)
    )


def _check_outputs(config, pending: Path) -> None:
    """Check pytest's effective built-in output paths, including ini and env options."""
    options = config.option
    xml = getattr(options, "xmlpath", None)
    # The JUnit writer expands variables even in absolute paths.
    if xml != str(pending) or os.path.expandvars(xml) != xml:
        raise InvalidHistory("The helper must control pytest's JUnit output path.")

    history = pending.parent.resolve()

    def check(value, *, directory=False):
        if not value:
            return
        # open() follows links as it encounters them. FileHandler normalizes
        # '..' before opening. Both paths must stay clear of stored reports.
        for path in (Path(value).resolve(), Path(os.path.abspath(value)).resolve()):
            if _inside(path, history) or (directory and _inside(history, path)):
                raise InvalidHistory("Keep pytest logs, cache and temp outside report history.")

    check(getattr(options, "debug", None))
    if config.pluginmanager.hasplugin("logging"):
        check(options.log_file if options.log_file is not None else config.getini("log_file"))
    check(options.basetemp, directory=True)
    if config.pluginmanager.hasplugin("cacheprovider"):
        cache = os.path.expandvars(os.path.expanduser(config.getini("cache_dir")))
        check(config.rootpath / cache, directory=True)


def _run_pytest(options: list[str], pending: Path) -> int:
    import pytest

    class Job:
        interrupted = False

        @pytest.hookimpl(wrapper=True, trylast=True)
        def pytest_cmdline_parse(self, args):
            # Resume before pytest's own wrapper opens --debug for writing.
            config = yield
            # pytest has merged project and environment addopts into args.
            # An early terminator can hide our path on some Python versions.
            if "--" in args:
                raise InvalidHistory("Remove -- from addopts to keep the JUnit output path.")
            _check_outputs(config, pending)
            return config

        def pytest_keyboard_interrupt(self):
            self.interrupted = True

        def pytest_internalerror(self):
            self.interrupted = True

    job = Job()
    code = int(pytest.main([*options, f"--junitxml={pending}"], plugins=[job]))
    if code not in (0, 1):
        raise InvalidHistory(f"pytest exited with {code}. Only completed jobs are recorded.")
    # A test can call pytest.exit with a success code during cleanup.
    if job.interrupted:
        raise InvalidHistory("pytest was interrupted despite a normal exit code.")
    return code


def record(target: Path, options: list[str]) -> int:
    match = FILENAME.fullmatch(target.name)
    if not match:
        raise InvalidHistory("Use a report name such as 1.xml or 2-linux.xml.")
    slot = int(match[1]), match[2] or "default"
    root = target.parent
    root.mkdir(parents=True, exist_ok=True)
    _stamp(root.lstat(), directory=True)
    previous = _listing(root)
    if slot in previous or os.path.lexists(target):
        raise InvalidHistory("This run and lane already exist. Choose a new run number.")
    if any(number > slot[0] for number, _ in previous):
        # An old pass must never look like proof for a failure we are about to record.
        raise InvalidHistory("Run number goes backwards. Use the next run number.")
    if len(previous) >= MAX_FILES:
        raise InvalidHistory("History has reached the report limit.")

    # Count testcase elements, including duplicates, using the same rules as check.
    remaining = MAX_CASES
    budget = MAX_TOTAL
    for path, stamp in previous.values():
        data = _read(path, stamp)
        _, count = parse(data, remaining)
        remaining -= count
        budget -= len(data)
    if not remaining or not budget:
        raise InvalidHistory("History has reached the case or byte limit.")

    # A partial report is never visible as XML, even if the runner is interrupted.
    handle, name = tempfile.mkstemp(dir=root, prefix=".stillred-", suffix=".part")
    os.close(handle)
    pending = Path(name)
    try:
        code = _run_pytest(options, pending)
        info = pending.lstat()
        if info.st_size > min(MAX_FILE, budget):
            raise InvalidHistory("Report exceeds the history byte limit.")
        cases, _ = parse(_read(pending, _stamp(info)), remaining)
        if any(case.has_failure for case in cases.values()) != (code == 1):
            raise InvalidHistory("pytest exit code disagrees with the XML failure evidence.")
        if _listing(root) != previous:
            raise InvalidHistory("History changed while pytest ran.")
        # Link only a finished report. Unlike replace(), this refuses a concurrent writer.
        os.link(pending, target)
    finally:
        pending.unlink(missing_ok=True)
    print(f"Recorded {target.name} (pytest exit {code}).")
    return code


def main() -> int:
    cli = argparse.ArgumentParser(
        description=__doc__,
        usage="%(prog)s REPORT.xml [-- PYTEST_ARGS ...]",
        epilog="Run in a trusted pytest project. Use one writer and a hard-link capable disk.",
    )
    cli.add_argument("report", type=Path)
    args = sys.argv[1:]
    split = args.index("--") if "--" in args else len(args)
    target = cli.parse_args(args[:split]).report
    options = args[split + 1 :]
    if any(arg == "--" or arg.startswith(("--junitxml", "--junit-xml", "@")) for arg in options):
        cli.error("Pass selection options directly. The helper supplies --junitxml.")
    try:
        # Match python -m pytest. Otherwise a sibling example such as checkout.py
        # could shadow the project's own module on PYTHONPATH.
        if (
            not sys.flags.safe_path
            and Path(sys.path[0]).resolve() == Path(__file__).resolve().parent
        ):
            sys.path[0] = os.getcwd()
        return record(target, options)
    except ModuleNotFoundError as exc:
        if exc.name != "pytest":
            raise
        print("Cannot record without pytest. Install it in the project first.", file=sys.stderr)
        return 2
    except InvalidHistory as exc:
        # A rejected path can contain control characters or CI service commands.
        print(f"Cannot record: {exc}", file=sys.stderr)
        return 2
    except OSError:
        print("Cannot record: check directories, permissions and hard links.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
