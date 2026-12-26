"""Independent expectations for the prewritten script arm. No model required."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from strong import prepare, summary


class ScriptTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def report(self, slot, *rows):
        root = ET.Element("testsuites")
        suite = ET.SubElement(root, "testsuite")
        for name, markers, *classes in rows:
            case = ET.SubElement(suite, "testcase", classname=next(iter(classes), "C"), name=name)
            for marker in markers.split():
                ET.SubElement(case, marker).text = "private log content"
        ET.ElementTree(root).write(self.root / f"{slot}.xml", encoding="utf-8")

    def snapshot(self):
        block = summary(self.root)
        self.assertNotIn("private log content", block)
        return json.loads(next(line for line in block.splitlines() if line.startswith("{")))

    def test_first_proof_is_stable_until_a_new_failure(self):
        self.report(1, ("x", "failure"))
        self.report(2, ("x", "system-out"))
        self.report(3, ("x", ""))
        self.report(4, ("x", "skipped"))
        self.assertEqual(
            self.snapshot()["findings"], [["default", "C", "x", "1.xml", "verified", "2.xml"]]
        )
        self.report(10, ("x", "error"))
        self.assertEqual(
            self.snapshot()["findings"], [["default", "C", "x", "10.xml", "failed", None]]
        )

    def test_lane_class_and_name_are_all_required(self):
        self.report("1-a", ("x", "failure"), ("y", "failure"), ("z", "error"))
        self.report("1-b", ("x", "failure"))
        self.report("2-a", ("x", ""), ("y", "", "Other"), ("z", "skipped"))
        self.report("2-c", ("x", ""))
        doc = self.snapshot()
        self.assertEqual(doc["latest_run"], 2)
        self.assertEqual(
            doc["findings"],
            [
                ["a", "C", "y", "1-a.xml", "absent", None],
                ["a", "C", "z", "1-a.xml", "skipped", None],
                ["b", "C", "x", "1-b.xml", "lane_missing", None],
                ["a", "C", "x", "1-a.xml", "verified", "2-a.xml"],
            ],
        )

    def test_ambiguous_observations_preserve_failure_evidence(self):
        self.report(1, ("x", "failure"))
        self.report(
            2,
            ("x", ""),
            ("x", ""),
            ("y", ""),
            ("y", "error"),
            ("z", "flakyError"),
            ("q", "skipped skipped"),
            ("r", "failure failure"),
        )
        doc = self.snapshot()
        self.assertEqual(doc["reports"], [["1.xml", 1, 1, 0], ["2.xml", 5, 3, 5]])
        self.assertEqual(
            doc["findings"],
            [
                ["default", "C", "r", "2.xml", "ambiguous", None],
                ["default", "C", "x", "1.xml", "ambiguous", None],
                ["default", "C", "y", "2.xml", "ambiguous", None],
                ["default", "C", "z", "2.xml", "ambiguous", None],
            ],
        )

    def test_no_partial_table(self):
        original = b"Task\r\n"
        self.report("1-a", ("x", ""))
        self.report("1-b", ("y", "failure"))
        self.assertEqual(prepare(original, self.root), (original, "no_add"))
        self.report("1-b", ("y", ""))
        self.report("2-b", ("y", ""))
        self.assertEqual(summary(self.root), "")
        self.report("1-b", ("two words", "error"))
        self.assertEqual(summary(self.root), "")
        self.report("1-b", *((f"x{i}", "error") for i in range(33)))
        self.assertEqual(summary(self.root), "")
        self.report("1-b", *(("x" * 170 + str(i), "failure") for i in range(32)))
        self.assertEqual(summary(self.root), "")

    def test_cli_preserves_stdin_and_escapes_angle_brackets(self):
        name = "test_version[>=3.11]"
        self.report(2, (name, "failure"))
        self.report(10, (name, ""))
        task = b"Which earlier failures cleared?\r\n"
        result = subprocess.run(
            [sys.executable, "-IB", Path(__file__).with_name("strong.py"), self.root],
            input=task,
            capture_output=True,
            check=True,
            timeout=15,
        )
        self.assertEqual(result.stderr.strip(), b"added")
        self.assertEqual(result.stdout, task + summary(self.root).encode("ascii"))
        self.assertIn(rb"[\u003e=3.11]", result.stdout)
        self.assertEqual(
            self.snapshot()["findings"], [["default", "C", name, "2.xml", "verified", "10.xml"]]
        )

    def test_invalid_input(self):
        self.assertEqual(prepare(b"\xff", self.root), (b"\xff", "no_add"))
        self.report(1, ("x", "failure"))
        self.report("01-default", ("y", ""))
        with self.assertRaises(ValueError):
            summary(self.root)
