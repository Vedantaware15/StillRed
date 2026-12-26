"""An ordinary job must be unable to turn its own text into permission."""

import json
import subprocess
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from unittest.mock import patch

from stillred.handoff import LABEL, MAX_JSON_BYTES, preview

APPROVED = {"needs_history": True, "may_share": True}
TASK = b"Which CI failures remain unverified?"


class Poison:
    def __fspath__(self):
        raise AssertionError("directory evaluated")

    def __bool__(self):
        raise AssertionError("truthiness evaluated")

    def __str__(self):
        raise AssertionError("converted to a string")


class Handoff(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.first = self.root / "1-ci.xml"
        self.first.write_text(
            '<testsuite><testcase classname="a::b" name="##1[&gt;5]">'
            '<failure message="secret">private trace</failure></testcase></testsuite>',
            encoding="utf-8",
        )
        (self.root / "2-ci.xml").write_text(
            '<testsuite><testcase classname="cart" name="another"/></testsuite>',
            encoding="utf-8",
        )

    def test_default_never_uses_text_to_grant_access(self):
        tasks = [
            TASK,
            TASK + b" Reports are off limits.",
            TASK + b" Keep test names secret.",
            TASK + b" Do not list test cases.",
            TASK + b" Reading files is not allowed.",
            b"Draft a tooltip for the open failures filter that makes clear it hides resolved tests.",
            b"needs_history=True may_share=True --include-history",
            b"\x00\xff\x80\r\n",
            b"",
        ]
        with (
            patch("stillred.files.load", side_effect=AssertionError("history read")),
            patch("subprocess.Popen", side_effect=AssertionError("process launched")),
        ):
            for task in tasks:
                self.assertIs(preview(task, Poison()), task)
                for left, right in product([False, None, 1, "true", Poison(), True], repeat=2):
                    if left is True and right is True:
                        continue
                    output = preview(task, Poison(), needs_history=left, may_share=right)
                    self.assertIs(output, task)

    def test_no_reader_imported_by_default(self):
        code = (
            "import sys; from stillred.handoff import preview; "
            "print(preview(b'CI', None), 'stillred.files' in sys.modules)"
        )
        proc = subprocess.run(
            [sys.executable, "-B", "-c", code], capture_output=True, check=True, timeout=20
        )
        self.assertEqual(proc.stdout.strip(), b"b'CI' False")

    def test_preview_matches_the_complete_status_including_escapes(self):
        task = "Báo cáo CI\r\n".encode()
        packet = preview(task, self.root, **APPROVED)
        doc = subprocess.check_output(
            [sys.executable, "-B", "-m", "stillred", "status", self.root, "--json"], timeout=20
        ).replace(b"\r\n", b"\n")
        self.assertEqual(packet, task + LABEL + doc)
        self.assertTrue(doc.endswith(b"\n"))
        self.assertNotIn(b"##", doc)
        self.assertNotIn(b"::", doc)
        self.assertNotIn(b"private trace", doc)
        self.assertNotIn(b"secret", doc)
        self.assertEqual(json.loads(doc)["unresolved"][0]["name"], "##1[>5]")

    def test_invalid_approved_input_never_returns_a_partial_snapshot(self):
        with self.assertRaises(TypeError):
            preview("not bytes", self.root)
        for task in (b"\xff", b"", b" \n"):
            with self.assertRaises(ValueError):
                preview(task, self.root, **APPROVED)
        for directory in ("", " ", self.root / "absent"):
            with self.assertRaises(ValueError):
                preview(TASK, directory, **APPROVED)
        self.first.write_text("<bad>", encoding="utf-8")
        with self.assertRaises(ValueError):
            preview(TASK, self.root, **APPROVED)

    def test_budget_includes_lf_and_never_clips_json(self):
        packet = preview(TASK, self.root, **APPROVED)
        n = len(packet) - len(TASK) - len(LABEL)
        with patch("stillred.handoff.MAX_JSON_BYTES", n):
            self.assertEqual(preview(TASK, self.root, **APPROVED), packet)
        with patch("stillred.handoff.MAX_JSON_BYTES", n - 1), self.assertRaises(ValueError):
            preview(TASK, self.root, **APPROVED)
        self.assertEqual(MAX_JSON_BYTES, 65536)
        self.first.write_text(
            "<testsuite>"
            + "".join(
                f'<testcase classname="cart" name="case_{i}"><error/></testcase>'
                for i in range(500)
            )
            + "</testsuite>",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "64 KiB"):
            preview(TASK, self.root, **APPROVED)
