"""Check actual UTF-8 files against the recorded row order and the process-time digest."""

from hashlib import sha256


def read_lines(blob):
    """Use the offline byte rule during live scoring. None means an invalid file."""
    if not blob:
        return []
    try:
        text = blob.decode("utf-8")
    except UnicodeDecodeError:
        return None
    # splitlines() would silently consume a vertical tab or a Unicode separator.
    lines = text.replace("\r\n", "\n").removesuffix("\n").split("\n")
    return lines if matches(lines, sha256(blob).hexdigest()) else None


def matches(lines, digest):
    """Only a standard newline between rows and an optional final newline are allowed."""
    if not lines:
        return lines == [] and digest == sha256(b"").hexdigest()
    if any(line.splitlines() != [line] for line in lines):
        return False
    for sep in ("\n", "\r\n"):
        body = sep.join(lines)
        if any(sha256(blob.encode()).hexdigest() == digest for blob in (body, body + sep)):
            return True
    return False
