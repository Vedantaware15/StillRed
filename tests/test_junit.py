import unittest

from stillred.history import InvalidHistory, Result
from stillred.junit import parse

START = b'<testcase classname="shop" name="test_checkout">'
END = b"</testcase>"
PASS = START + END


def suite(*cases, attrs=b""):
    return b"<testsuite " + attrs + b">" + b"".join(cases) + b"</testsuite>"


def result(*marks):
    cases, count = parse(suite(*(START + mark + END for mark in marks)))
    assert count == len(marks)
    return cases["shop", "test_checkout"]


class ParserTests(unittest.TestCase):
    def test_outcomes(self):
        self.assertEqual(result(b""), Result("passed", False))
        self.assertEqual(result(b"<skipped/>"), Result("skipped", False))
        for mark in (b"failure", b"error"):
            self.assertEqual(result(b"<" + mark + b"/>"), Result("failed", True))

    def test_duplicate_and_retry(self):
        for mixed in [
            (b"", b"<failure/>"),
            (b"<failure/>", b""),
            (b"<error/>", b"<skipped/>", b""),
            (b"<skipped/><failure/>",),
            (b"<flakyFailure><stackTrace>text</stackTrace></flakyFailure>",),
            (b"<rerunError/>",),
        ]:
            self.assertEqual(result(*mixed), Result("ambiguous", True))
        self.assertEqual(result(b"", b""), Result("ambiguous", False))

    def test_declared_pass_with_retry_evidence_is_ambiguous(self):
        for marker in (b"flakyFailure", b"flakyError", b"rerunFailure", b"rerunError"):
            opening = START[:-1] + b' status="passed">'
            cases, _ = parse(suite(opening + b"<" + marker + b"/>" + END))
            self.assertEqual(cases["shop", "test_checkout"], Result("ambiguous", True))

    def test_counts_are_per_testcase_even_with_repeated_markers(self):
        for tag, key in [
            (b"skipped", b"skipped"),
            (b"failure", b"failures"),
            (b"error", b"errors"),
        ]:
            marker = b"<" + tag + b"/>"
            mixed = START + marker * 2 + END
            report = suite(mixed, b'<testcase classname="shop" name="other"/>')
            with self.assertRaises(InvalidHistory, msg=tag):
                parse(b"<testsuites " + key + b'="2">' + report + b"</testsuites>")
            cases, _ = parse(b"<testsuites " + key + b'="1">' + report + b"</testsuites>")
            self.assertEqual(
                cases["shop", "test_checkout"], Result("ambiguous", tag != b"skipped"), tag
            )
            self.assertEqual(cases["shop", "other"], Result("passed", False), tag)

    def test_conflicting_categories_cannot_balance_a_suite_count(self):
        conflict = START + b"<failure/><skipped/>" + END
        with self.assertRaises(InvalidHistory):
            parse(suite(conflict, PASS, attrs=b'tests="2" failures="1" skipped="1"'))

    def test_counts_and_scoped_properties(self):
        xml = (
            b'<testsuites tests="2" failures="1">'
            + suite(
                b'<properties><property name="token" value="private"/></properties>',
                START + b'<failure message="private">private</failure>' + END,
                b"<system-out>private</system-out>",
                attrs=b'tests="1" failures="1"',
            )
            + suite(suite(b'<testcase classname="x" name="abc"/>'))
            + b"</testsuites>"
        )
        cases, count = parse(xml)
        self.assertEqual(count, 2)
        self.assertNotIn("private", str(cases))

    def test_entity_in_label(self):
        cases, _ = parse(suite(b'<testcase classname="x" name="a&amp;b"/>'))
        self.assertIn(("x", "a&b"), cases)

    def test_positive_result_must_agree_with_standard_markers(self):
        for attr in (b'status="passed"', b'result="success"'):
            test = START.replace(b"<testcase ", b"<testcase " + attr + b" ")
            for tag in (b"<skipped/>", b"<error/>", b"<failure/>"):
                with self.assertRaises(InvalidHistory):
                    parse(suite(test + tag + END))
            cases, _ = parse(suite(test + END))
            self.assertEqual(cases["shop", "test_checkout"], Result("passed", False))
        neutral = START.replace(b"<testcase ", b'<testcase status="run" result="completed" ')
        cases, _ = parse(suite(neutral + b"<skipped/>" + END))
        self.assertEqual(cases["shop", "test_checkout"], Result("skipped", False))

    def test_declared_encoding(self):
        for encoding in (b"UTF-8", b"utf-8", b"US-ASCII"):
            prologue = b'<?xml version="1.0" encoding="' + encoding + b'"?>'
            parsed, _ = parse(prologue + suite(PASS))
            self.assertEqual(parsed["shop", "test_checkout"], Result("passed", False))

    def test_reject_unsupported_reports(self):
        for xml in (
            b"",
            b"<xml/>",
            suite(),
            PASS,
            b"<testsuites>" + PASS + b"</testsuites>",
            suite(b"<testcase name='a'/>"),
            suite(b"<testcase classname='A' name=' '/>"),
            suite(b"<testcase classname='A' name='&#10;'/>"),
            suite(b'<testcase classname="A" name="' + b"x" * 513 + b'"/>'),
            suite(PASS, attrs=b'failures="1"'),
            suite(PASS, attrs=b'tests="1" skip="1"'),
            suite(PASS, attrs=b'result="Failed" failed="1"'),
            suite(PASS, attrs=b'flaky="1"'),
            b'<testsuites status="skipped">' + suite(PASS) + b"</testsuites>",
            suite(PASS, attrs=b'tests="-1"'),
            suite(PASS, attrs=b'tests="2"'),
            suite(PASS, attrs=b'disabled="1"'),
            suite(PASS, attrs=b'xmlns="urn:unexpected"'),
            suite(START + b'<system-out xmlns:x="urn:ci" x:status="failed"/>' + END),
            suite(START + b'<system-out xml:lang="en"/>' + END),
            suite(PASS, attrs=b'xmlns:x="urn:unused"'),
            suite(PASS.replace(b"<testcase", b'<testcase status="notrun"')),
            suite(PASS.replace(b"<testcase", b'<testcase result="failed"')),
            suite(PASS.replace(b"<testcase", b'<testcase skipped="true"')),
            suite(START + b"<ignored/>" + END),
            suite(START + b"failed" + END),
            suite(b"<system-out>" + PASS + b"</system-out>"),
            suite(b"<error/>", PASS),
            b"<testsuite>" * 26 + PASS + b"</testsuite>" * 26,
            b'<!DOCTYPE testsuite [<!ENTITY x "hidden">]>' + suite(PASS),
            b'<!DOCTYPE testsuite SYSTEM "invalid">' + suite(PASS),
            b'<?xml version="1.0" encoding="bogus"?>' + suite(PASS),
            b'<?xml version="1.1"?>' + suite(PASS),
            b'<?xml version="1.0" encoding="us-ascii"?>'
            + suite(PASS.replace(b"shop", b"\xc3\xa9")),
        ):
            with self.assertRaises(InvalidHistory, msg=xml[:80]):
                parse(xml)

    def test_case_budget(self):
        with self.assertRaises(InvalidHistory):
            parse(suite(PASS, PASS), remaining=1)
