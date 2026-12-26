import errno
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from stillred.files import load
from stillred.history import InvalidHistory


def case(name="test_cart", mark="", classname="tests.sales"):
    return f'<testcase classname="{classname}" name="{name}">{mark}</testcase>'


def report(*tests):
    return "<testsuites><testsuite>" + "".join(tests) + "</testsuite></testsuites>"


FAIL = report(case(mark='<failure message="sentinel">sensitive trace</failure>'))
OTHER = report(case("test_other"))
ASK = b"Which test failures are still open in CI?"


def run(*args, task=None):
    return subprocess.run(
        [sys.executable, "-B", "-m", "stillred", *args], input=task, capture_output=True, timeout=12
    )


class WithReports(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.write("2.xml", FAIL)
        self.write("10.xml", OTHER)

    def write(self, filename, data):
        path = self.root / filename
        path.write_text(data, encoding="utf-8")
        return path


class FileTests(WithReports):
    def test_run_count_uses_the_number_of_runs(self):
        self.assertIn(b"Run 10  |  2 runs  |", run("status", self.root).stdout)
        (self.root / "10.xml").unlink()
        self.assertIn(b"Run 2  |  1 run  |", run("status", self.root).stdout)

    def test_numeric_order(self):
        result = load(self.root)
        self.assertEqual(result.latest, 10)
        self.assertEqual(result.unresolved[0]["state"], "absent")

    def test_older_report_with_modified_timestamp(self):
        os.utime(self.root / "2.xml", (1_700_000_000, 1_700_000_000))
        self.assertEqual(load(self.root).unresolved[0]["last_failure"], "2.xml")

    def test_matrix_files(self):
        self.write("10-mac.xml", report(case()))
        self.assertEqual(load(self.root).unresolved[0]["lane"], "default")
        self.write("11.xml", report(case()))
        self.assertEqual(load(self.root).verified[0]["verified_by"], "11.xml")

    def test_accidental_duplicates(self):
        for alias in ["02.xml", "2-default.xml", "10-default.xml"]:
            path = self.write(alias, OTHER)
            with self.assertRaises(InvalidHistory):
                load(self.root)
            path.unlink()

    def test_bad_names_and_subdirectories(self):
        for name in ["report.xml", "1-.xml", "2-lane.XML", "234-Linux.xml"]:
            path = self.write(name, FAIL)
            with self.assertRaises(InvalidHistory):
                load(self.root)
            path.unlink()
        (self.root / "nested").mkdir()
        with self.assertRaises(InvalidHistory):
            load(self.root)

    def test_no_reports_or_missing_folder(self):
        for path in (self.root / "empty", self.root / "missing"):
            if path.name == "empty":
                path.mkdir()
            with self.assertRaises(InvalidHistory):
                load(path)

    def test_no_hardlinks(self):
        try:
            os.link(self.root / "2.xml", self.root / "3.xml")
        except OSError as exc:
            if exc.errno not in (errno.EPERM, errno.EACCES, errno.ENOSYS, errno.ENOTSUP):
                raise
            if os.environ.get("GITHUB_ACTIONS") == "true":
                raise
            self.skipTest("This temporary directory does not permit hard links")
        with self.assertRaises(InvalidHistory):
            load(self.root)

    def test_limits(self):
        for key in ["MAX_FILE", "MAX_TOTAL", "MAX_FILES", "MAX_CASES"]:
            with patch("stillred.files." + key, 1), self.assertRaises(InvalidHistory):
                load(self.root)

    def test_concurrent_change(self):
        from stillred import files

        original = files._read

        def change(path, stamp):
            data = original(path, stamp)
            self.write("20.xml", report(case()))
            return data

        with patch("stillred.files._read", change), self.assertRaises(InvalidHistory):
            load(self.root)


class CliTests(WithReports):
    def test_help_explains_scope_and_exit_codes(self):
        for command, hints in (
            ([], ["per change"]),
            (["check"], ["0 for no unverified", "1 for unverified", "2 for invalid input"]),
            (["mcp"], ['pip install ".[mcp]"', "Restart"]),
        ):
            proc = run(*command, "--help")
            self.assertEqual(proc.returncode, 0, command)
            output = " ".join(proc.stdout.decode().split())
            for hint in hints:
                self.assertIn(hint, output)

    def test_missing_environment_value_never_selects_cwd(self):
        for command in ("status", "check", "mcp"):
            result = run(command, "", task=ASK)
            self.assertEqual(result.returncode, 2, command)
            self.assertFalse(result.stdout, command)
            self.assertIn(b"Empty report directory", result.stderr, command)

    def test_explicit_paths_reach_the_loader(self):
        from stillred.__main__ import main

        for command in ("status", "check", "mcp"):
            for args in (["."], ["--", "--help"]):
                with (
                    patch("stillred.files.load", side_effect=InvalidHistory("stop")) as read,
                    patch("sys.stdout"),
                    patch("sys.stderr"),
                ):
                    self.assertEqual(main([command, *args]), 2)
                    read.assert_called_once_with(Path(args[-1]))

    def test_demo(self):
        demo = run("demo")
        self.assertEqual(demo.returncode, 0)
        self.assertIn(b"1 unverified", demo.stdout)
        self.assertIn(b"passed in 3-linux.xml", demo.stdout)

    def test_check(self):
        status = run("status", self.root, "--json")
        self.assertEqual(status.returncode, 0, status.stderr)
        self.assertEqual(json.loads(status.stdout), load(self.root).document())
        self.assertNotIn(b"sensitive trace", status.stdout)
        self.assertNotIn(b"sentinel", status.stdout)
        self.assertNotIn(str(self.root).encode(), status.stdout)
        self.assertEqual(run("check", self.root).returncode, 1)
        self.write("12.xml", report(case()))
        self.assertEqual(run("check", self.root, "--all").returncode, 0)

    def test_markdown_checklist_and_exit_codes(self):
        pending = run("check", self.root, "--markdown")
        self.assertEqual(pending.returncode, 1)
        self.assertEqual(pending.stdout, run("status", self.root, "--markdown").stdout)
        self.assertIn(
            b'- [ ] `default` `"tests.sales" / "test_cart"` failed in `2.xml`', pending.stdout
        )
        self.assertIn(b"not in the latest report (`10.xml`)", pending.stdout)
        self.assertNotIn(b"sensitive trace", pending.stdout)
        self.write("12.xml", report(case()))
        done = run("check", self.root, "--markdown")
        self.assertEqual(done.returncode, 0)
        self.assertIn(b"0 unverified | 1 later passed", done.stdout)
        self.assertNotIn(b"- [ ]", done.stdout)
        for flag in ("--all", "--json"):
            invalid = run("check", self.root, "--markdown", flag)
            self.assertEqual((invalid.returncode, invalid.stdout), (2, b""))
        self.write("13.xml", "<test")
        invalid = run("check", self.root, "--markdown")
        self.assertEqual((invalid.returncode, invalid.stdout), (2, b""))

    def test_markdown_protects_literal_lane_names_in_report_references(self):
        self.write("1-a.__one__.xml", FAIL)
        self.write("10-a.__one__.xml", OTHER)
        output = run("status", self.root, "--markdown").stdout
        self.assertIn(b"`a.__one__`", output)
        self.assertIn(b"failed in `1-a.__one__.xml`", output)
        self.assertIn(b"(`10-a.__one__.xml`)", output)

    def test_markdown_limits_and_code_spans(self):
        injected = '``` &lt;tag&gt; ::notice:: ## [x](hidden) "@team"'
        self.write(
            "2.xml",
            report(
                *(case(f"test_{i}", "<error/>") for i in range(21)),
                case(injected.replace('"', "&quot;"), "<failure/>", "A`B"),
            ),
        )
        proc = run("check", self.root, "--markdown")
        self.assertEqual(proc.returncode, 1)
        lines = [line for line in proc.stdout.splitlines() if line.startswith(b"- [ ]")]
        self.assertEqual(len(lines), 20)
        self.assertTrue(all(line.count(b"`") == 8 for line in lines))
        self.assertIn(b"22 unverified", proc.stdout)
        self.assertIn(b"2 more unverified", proc.stdout)
        self.assertNotIn(b"::notice::", proc.stdout)
        self.assertNotIn(b"##", proc.stdout)
        self.assertIn(rb"A\u0060B", proc.stdout)

    def test_false_ascii_declaration_cannot_verify_a_failure(self):
        name = "test_caf\u00e9"
        self.write("2.xml", report(case(name, "<failure/>")))
        for declaration in ('<?xml version="1.0" encoding="US-ASCII"?>', '<?xml version="junk"?>'):
            self.write("10.xml", declaration + report(case(name)))
            result = run("check", self.root)
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertFalse(result.stdout)
            self.assertIn(b"10.xml", result.stderr)
        self.write("10.xml", report(case(name)))
        self.assertEqual(run("check", self.root).returncode, 0)

    def test_command_delimiters_in_identifiers(self):
        name = "##example[label]::notice::"
        classname = r"alpha##tag::\u0023"
        self.write("2.xml", report(case(name, "<failure/>", classname)))
        for options in ([], ["--all"], ["--json"]):
            result = run("check", self.root, *options)
            self.assertEqual(result.returncode, 1)
            self.assertNotIn(b"##", result.stdout)
            self.assertNotIn(b"::notice", result.stdout)
            self.assertFalse(result.stderr)
            if options == ["--json"]:
                finding = json.loads(result.stdout)["unresolved"][0]
                self.assertEqual((finding["classname"], finding["name"]), (classname, name))

    def test_skip_markers_cannot_cover_a_pass_for_a_different_case(self):
        # Two skip markers on the same test cannot explain a suite with two skips.
        self.write(
            "10.xml",
            '<testsuite tests="2" skipped="2" failures="0" errors="0">'
            + case("test_other", "<skipped/><skipped/>")
            + case()
            + "</testsuite>",
        )
        result = run("check", self.root, "--json")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"10.xml", result.stderr)

    def test_no_partial_results(self):
        self.write("11.xml", "not XML")
        result = run("check", self.root, "--json")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)
        self.assertIn(b"11.xml", result.stderr)
        self.assertNotIn(str(self.root).encode(), result.stderr)

    def test_removed_filter_cannot_read_or_forward_an_inline_question(self):
        proc = run("brief", self.root, task=ASK)
        self.assertEqual((proc.returncode, proc.stdout), (2, b""))
        self.assertNotIn(b"brief", run("--help").stdout)

    def test_no_guess_about_cause_of_ambiguous_case(self):
        self.write("10.xml", report(case(mark="<failure/><error/>")))
        for opts in ([], ["--markdown"]):
            proc = run("check", self.root, *opts)
            self.assertEqual(proc.returncode, 1)
            self.assertIn(b"ambiguous result", proc.stdout)
            self.assertNotIn(b"duplicate or retried result", proc.stdout)
        data = run("check", self.root, "--json")
        self.assertEqual(json.loads(data.stdout)["unresolved"][0]["state"], "ambiguous")
