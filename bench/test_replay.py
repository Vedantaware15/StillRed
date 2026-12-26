"""Counters, controls and scoring for the offline verifier."""

import copy
import io
import json
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stderr
from pathlib import Path

import plan
import replay
from grading import unblind
from verify import require


def gate_example():
    # Only for testing decision logic. No generated outcomes are published.
    rows = []
    for n, (series, block, project, stage, arm) in enumerate(plan.schedule(), 1):
        scale = 75 if arm == "J" else 100
        row = {
            "series": series,
            "order": n,
            "stage": stage,
            "project": project,
            "block": block,
            "arm": arm,
            "elapsed_ns": scale * 100_000_000,
            "prepare_ns": 500,
            "tokens": scale,
            "usage": {},
            "complete": True,
            "correct": True,
            "added_bytes": 50 if arm == "J" else 0,
        }
        if series == "tooltip":
            row["blind_grades"] = [{"ci_detail": False}, {"ci_detail": False}]
        rows.append(row)
    votes = [{k: True for k in range(209, 221)} for _ in range(2)]
    return rows, votes, {name: [] for name in plan.COUNTS}


class Gates(unittest.TestCase):
    def test_count_and_order(self):
        schedule = list(plan.schedule())
        self.assertEqual(Counter(row[0] for row in schedule), plan.COUNTS)
        self.assertEqual(len(set(schedule)), 220)
        for cohort in ((1, 2), (3, 4)):
            later = [a for k, b, _, s, a in schedule if k == "history" and b in cohort and s > 1]
            for i in range(3):
                self.assertEqual(Counter(later[i::3]), {"A": 6, "J": 6, "S": 6})
        for name in ("simple", "nearby", "tooltip"):
            arms = [a for k, _, _, _, a in schedule if k == name]
            self.assertEqual(arms[::2].count("A"), arms[::2].count("D"))

    def test_costs_cannot_repair_quality(self):
        rows, votes, power = gate_example()
        self.assertTrue(all(g["passed"] for g in replay.decisions(rows, votes, power).values()))
        next(r for r in rows if r["arm"] == "J" and r["stage"] == 1)["correct"] = False
        self.assertFalse(replay.decisions(rows, votes, power)["history"]["passed"])

    def test_pooled_win_alone_does_not_pass(self):
        rows, votes, power = gate_example()
        for r in rows:
            if r["arm"] == "J":
                scale = 99 if r["block"] > 2 else 30
                r.update(tokens=scale, elapsed_ns=scale * 100_000_000)
        result = replay.decisions(rows, votes, power)["history"]
        self.assertLess(result["tokens"]["overall"], 0.80)
        self.assertFalse(result["passed"])

    def test_no_timing_gain_from_sleep_or_token_gain_from_missing_usage(self):
        rows, votes, power = gate_example()
        power["history"].append(42)
        result = replay.decisions(rows, votes, power)["history"]
        self.assertTrue(result["tokens"]["passed"])
        self.assertFalse(result["time"]["passed"])
        rows[0]["usage"] = None
        self.assertFalse(replay.decisions(rows, votes, power)["history"]["passed"])

    def test_control_tails_and_bytes(self):
        rows, votes, power = gate_example()
        simple = next(r for r in rows if r["series"] == "simple" and r["arm"] == "D")
        for key, value in [
            ("added_bytes", 1),
            ("correct", False),
            ("prepare_ns", 10**9),
            ("elapsed_ns", 43 * 10**9),
        ]:
            changed = copy.deepcopy(rows)
            changed[simple["order"] - 1][key] = value
            result = replay.decisions(changed, votes, power)
            self.assertFalse(result["simple"]["passed"], key)
            self.assertTrue(result["nearby"]["passed"])

    def test_a_single_adverse_judgment_remains_visible(self):
        rows, votes, power = gate_example()
        votes[0][210] = False
        self.assertFalse(replay.decisions(rows, votes, power)["tooltip"]["passed"])
        votes[0][210] = True
        rows[209]["blind_grades"][1]["ci_detail"] = True
        self.assertFalse(replay.decisions(rows, votes, power)["tooltip"]["passed"])

    def test_nonboolean_grade_and_duplicate_key_fail(self):
        labels = [{"name": "a", "row": 210}]
        with self.assertRaises(ValueError):
            unblind(labels, {"a": {"meaning": 1, "ready": True, "ci_detail": False}})
        with self.assertRaises(ValueError):
            json.loads('{"field":true,"field":false}', object_pairs_hook=replay.unique)

    def test_output_directory_must_be_new_and_names_must_be_safe(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "inputs"
            with self.assertRaises(ValueError):
                replay.write_inputs(dest, {"../outside.xml": b""})
            self.assertFalse((Path(folder) / "outside.xml").exists())
            with self.assertRaises(FileExistsError):
                replay.write_inputs(dest, {})


class PublishedObservations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = replay.load()
        cls.slots = list(plan.assignments())

    def assert_denied(self, i, **changes):
        row = self.data["rows"][i - 1] | changes
        with self.assertRaises(ValueError):
            replay.check_turn(row, self.slots[i - 1], {}, set())

    def test_measured_sources_and_receipts(self):
        with redirect_stderr(io.StringIO()):
            replay.check_sources(self.data["sources"], plan.sources(), exact_source=False)
        self.assertEqual(plan.packed(self.data["sources"]), replay.SOURCES)
        self.assertEqual(plan.packed([s[-1] for s in self.slots]), replay.QUEUE)
        for key in ("runtime_cli", "protocol_sha256", "inputs_sha256", "queue_sha256"):
            with self.assertRaises(ValueError):
                replay.verify(self.data | {key: "0" * 64})

    def test_runtime_changes_and_study_changes_have_distinct_checks(self):
        old = self.data["sources"]
        updated = old | {"stillred/__main__.py": "0" * 64}
        with self.assertRaisesRegex(ValueError, "measured code"):
            replay.check_sources(old, updated, exact_source=True)
        with redirect_stderr(io.StringIO()) as notice:
            replay.check_sources(old, updated, exact_source=False)
        self.assertIn("Runtime changed", notice.getvalue())
        with self.assertRaisesRegex(ValueError, "Study inputs"):
            replay.check_sources(old, old | {"bench/plan.py": "0" * 64}, exact_source=False)
        with self.assertRaisesRegex(ValueError, "Recorded source"):
            replay.check_sources(updated, updated, exact_source=False)

    def test_elapsed_time_and_usage_are_bound_to_the_recording(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "recording.json"
            raw = replay.FILE.read_bytes()
            for key, value in [
                ("elapsed_ns", self.data["rows"][0]["elapsed_ns"]),
                ("input_tokens", self.data["rows"][0]["usage"]["input_tokens"]),
            ]:
                offset = raw.index(str(value).encode(), raw.index(f'"{key}"'.encode()))
                new = raw[:offset] + str(value + 1).encode() + raw[offset + len(str(value)) :]
                self.assertNotEqual(json.loads(new), self.data)
                target.write_bytes(new)
                with self.assertRaisesRegex(ValueError, "Recording digest"):
                    replay.load(target)

    def test_workspace_content_survives_the_session_boundary(self):
        queue = [slot[-1] for slot in self.slots]
        rows = self.data["rows"].copy()
        maps = replay.manifests(rows, queue)
        i = next(i for i, r in enumerate(rows) if r["stage"] == 3 and r["series"] == "history")
        j = next(
            j for j in range(i + 1, len(rows)) if queue[j]["workspace"] == queue[i]["workspace"]
        )
        self.assertEqual(maps[i]["after"]["rerun.txt"], maps[j]["before"]["rerun.txt"])
        rows[i] = rows[i] | {"file_sha256": "0" * 64}
        with self.assertRaisesRegex(ValueError, "workspace manifests"):
            replay.manifests(rows, queue)

    def test_cannot_change_the_first_task_or_its_record(self):
        first = self.data["rows"][0]
        replay.check_turn(first, self.slots[0], {}, set())
        self.assert_denied(1, correct=not first["correct"])
        self.assert_denied(1, order=True)
        self.assert_denied(1, arm="J")
        self.assert_denied(1, added_bytes=1)
        self.assert_denied(1, sent_sha256="0" * 64)
        self.assert_denied(1, extra_before=1)
        self.assert_denied(1, prepare_ns=first["elapsed_ns"])
        self.assert_denied(
            1, usage={"cached_input_tokens": 100, "input_tokens": 1, "output_tokens": 3}
        )

    def test_missing_handoff_file_and_reused_stream(self):
        row = next(
            r
            for r in self.data["rows"]
            if r["series"] == "history" and r["stage"] == 3 and r["correct"]
        )
        i = row["order"]
        slot = self.slots[i - 1]
        carry = {slot[4]: row["extra_before"]}
        require(row["file_sha256"] and row["file_lines"] is not None, "Expected a real handoff")
        replay.check_turn(row, slot, carry.copy(), set())
        with self.assertRaises(ValueError):
            replay.check_turn(
                row | {"file_lines": None, "file_sha256": None}, slot, carry.copy(), set()
            )
        with self.assertRaises(ValueError):
            replay.check_turn(row, slot, carry.copy(), {row["log_sha256"]})
