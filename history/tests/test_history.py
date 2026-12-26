"""Check the resolver against a backwards-looking oracle over short histories."""

import itertools
import unittest

from stillred.history import InvalidHistory, Report, Result, resolve

F = Result("failed", True)
P = Result("passed", False)
S = Result("skipped", False)
A = Result("ambiguous", True)
D = Result("ambiguous", False)
KEY = "package.shop", "test_pay"


def report(run, outcome, lane="linux", key=KEY):
    cases = {key: outcome} if outcome else {("other", "test"): P}
    return Report(run, lane, f"{run}-{lane}.xml", cases)


class HistoryTests(unittest.TestCase):
    def test_short_sequences(self):
        # Scan from the end for a decisive event, independent of the forward reducer.
        for events in itertools.product([F, P, S, A, D, None], repeat=5):
            results = resolve(report(i, event) for i, event in enumerate(events))
            failures = [i for i, item in enumerate(events) if item in (F, A)]
            passes = [i for i, item in enumerate(events) if item == P]
            open_now = bool(failures and failures[-1] > max(passes, default=-1))
            self.assertEqual(bool(results.unresolved), open_now, events)
            self.assertEqual(bool(results.verified), bool(failures and not open_now), events)
            if failures:
                row = (results.unresolved or results.verified)[0]
                self.assertEqual(row["last_failure"], f"{failures[-1]}-linux.xml", events)
                before = max((p for p in passes if p < failures[-1]), default=-1)
                first = min(f for f in failures if f > before)
                self.assertEqual(row["first_failure"], f"{first}-linux.xml", events)
                if not open_now:
                    proof = min(p for p in passes if p > failures[-1])
                    self.assertEqual(row["verified_by"], f"{proof}-linux.xml", events)

    def test_each_dimension_matters(self):
        for other, reason in [
            (report(2, P, "windows"), "lane_missing"),
            (report(2, P, key=("package.Shop", KEY[1])), "absent"),
            (report(2, P, key=(KEY[0], "test_Pay")), "absent"),
            (report(2, S), "skipped"),
            (report(2, A), "ambiguous"),
            (report(2, D), "ambiguous"),
            (report(2, F), "failed"),
        ]:
            result = resolve([report(1, F), other])
            self.assertEqual(result.unresolved[0]["state"], reason)

    def test_matrix_counts_and_order(self):
        result = resolve([report(1, F, "mac"), report(1, F), report(9, P, "mac")])
        self.assertEqual((result.runs, result.reports, result.latest), (2, 3, 9))
        self.assertEqual(result.verified[0]["lane"], "mac")
        self.assertEqual(result.unresolved[0]["state"], "lane_missing")
        self.assertEqual(result.document()["head"], {"mac": "9-mac.xml"})

    def test_invalid_sequence(self):
        for rows in ([], [report(2, F), report(1, P)], [report(1, F), report(1, P)]):
            with self.assertRaises(InvalidHistory):
                resolve(rows)
