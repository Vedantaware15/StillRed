"""Read one flat, explicit directory. Reject links, partial inputs and unstable snapshots."""

import os
import re
import stat
from collections.abc import Iterator
from pathlib import Path

from .history import History, InvalidHistory, Report, resolve
from .junit import MAX_CASES, parse

MAX_FILES = 512
MAX_FILE = 16 * 1024 * 1024
MAX_TOTAL = 96 * 1024 * 1024
FILENAME = re.compile(r"([0-9]{1,15})(?:-([a-z0-9][a-z0-9._-]{0,47}))?\.xml")
Stamp = tuple[int, int, int, int, int]


def _stamp(info: os.stat_result, *, directory: bool = False) -> Stamp:
    link = getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if link or not kind(info.st_mode) or (not directory and info.st_nlink != 1):
        raise InvalidHistory("Use a real directory with regular, unlinked XML files.")
    # Windows path and handle APIs can return different meanings for ctime.
    change = getattr(info, "st_birthtime_ns", 0) if os.name == "nt" else info.st_ctime_ns
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, change


def _listing(root: Path) -> dict[tuple[int, str], tuple[Path, Stamp]]:
    found: dict[tuple[int, str], tuple[Path, Stamp]] = {}
    total = 0
    with os.scandir(root) as entries:
        for entry in entries:
            if not entry.name.lower().endswith(".xml"):
                if entry.is_dir(follow_symlinks=False) or entry.is_symlink():
                    raise InvalidHistory("Use a flat report directory without links or subfolders.")
                continue
            match = FILENAME.fullmatch(entry.name)
            if not match:
                raise InvalidHistory("Name reports 1.xml, 2.xml or 1-linux.xml, 2-linux.xml.")
            key = int(match[1]), match[2] or "default"
            if key in found:
                raise InvalidHistory("Duplicate run and lane. Check leading zeros and default.")
            path = root / entry.name
            info = path.lstat()
            stamp = _stamp(info)
            total += info.st_size
            if len(found) >= MAX_FILES or total > MAX_TOTAL or info.st_size > MAX_FILE:
                raise InvalidHistory("History exceeds the report count or byte limit.")
            found[key] = path, stamp
    return found


def _read(path: Path, stamp: Stamp) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as handle:
        if _stamp(os.fstat(handle.fileno())) != stamp:
            raise InvalidHistory("Report changed before reading. Try again.")
        data = handle.read(stamp[2] + 1)
        if len(data) != stamp[2] or _stamp(os.fstat(handle.fileno())) != stamp:
            raise InvalidHistory("Report changed during reading. Try again.")
    return data


def _reports(root: Path) -> Iterator[Report]:
    root_stamp = _stamp(root.lstat(), directory=True)
    listing = _listing(root)
    remaining = MAX_CASES
    for run, lane in sorted(listing):
        path, stamp = listing[run, lane]
        try:
            cases, count = parse(_read(path, stamp), remaining)
        except InvalidHistory as exc:
            raise InvalidHistory(f"{path.name}: {exc}") from None
        remaining -= count
        yield Report(run, lane, path.name, cases)
    if _stamp(root.lstat(), directory=True) != root_stamp or _listing(root) != listing:
        raise InvalidHistory("Report directory changed. Try again after writes finish.")


def load(root: Path) -> History:
    try:
        return resolve(_reports(root))
    except OSError:
        raise InvalidHistory("Cannot read history. Check the directory and permissions.") from None
