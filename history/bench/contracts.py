"""Generate a pytest workload from public conformance data. Only imported at capture time."""

import json
import re
from pathlib import Path
from zipfile import ZipFile


def markdown(path: Path, trial: bool):
    examples = json.loads(path.read_text("utf8"))
    if trial:
        import mistune

        render = mistune.create_markdown(escape=False)
    else:
        from markdown_it import MarkdownIt

        render = MarkdownIt("commonmark").render
    for item in examples:
        if trial and item["section"] not in (
            "Links",
            "Images",
            "Link reference definitions",
            "Autolinks",
        ):
            continue
        yield f"M{item['example']:04}", lambda x=item: render(x["markdown"]) == x["html"]


def toml(path: Path):
    import tomli

    def accepts(data):
        try:
            tomli.loads(data.decode("utf8"))
        except (UnicodeError, ValueError):
            return False
        return True

    prefix = "toml-test-2.2.0/tests/"
    with ZipFile(path) as archive:
        files = archive.read(prefix + "files-toml-1.1.0").decode("utf8").splitlines()
        for number, name in enumerate(files, 1):
            if name.endswith(".toml"):
                data = archive.read(prefix + name)
                expected = name.startswith("valid/")
                yield f"T{number:04}", lambda d=data, e=expected: accepts(d) == e


def _unescape(text):
    if text == '""':
        return ""
    return re.sub(
        r"\\u([a-fA-F0-9]{4})|\\x\{([a-fA-F0-9]+)\}",
        lambda match: chr(int(match[1] or match[2], 16)),
        text,
    )


def names(path: Path):
    import idna

    def check(source, ascii_name, error):
        try:
            actual = idna.encode(source, uts46=True, std3_rules=True).decode("ascii")
        except (ValueError, UnicodeError):
            return error
        return not error and actual == ascii_name

    for number, line in enumerate(path.read_text("utf8").splitlines(), 1):
        body = line.split("#", 1)[0].strip(" \t")
        if not body or number % 24:
            continue
        s, u, us, a, status, _, _ = [_unescape(x.strip(" \t")) for x in body.split(";")]
        error = (status or us) not in ("", "[]")
        yield f"U{number:04}", lambda s=s, a=a or u or s, e=error: check(s, a, e)


def collect(key, path):
    if key == "config":
        return list(toml(path))
    if key == "names":
        return list(names(path))
    return list(markdown(path, trial=key == "trial"))
