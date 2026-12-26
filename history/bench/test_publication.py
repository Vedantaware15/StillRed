"""Check decisions, evidence and the independent efficiency thresholds."""

import json
import unittest
from collections import Counter

import snapshot
import twins
from check_tooltip import (
    PASS_ORDER,
    check_result,
    clean,
    medians,
    movements,
    passthrough_gate,
    stimulus,
)
from metrics import generalization, paired_seconds
from publication import SECTIONS, plan, score
from verify import ROOT, check_repeat_inputs, check_repeat_plan, digest, efficiency


def artificial_costs():
    """Small integer inputs to test the gate arithmetic only."""
    return [
        {
            "project": project,
            "block": block,
            "stage": stage,
            "arm": arm,
            "correct": True,
            "elapsed_ns": 80 if arm == "K" else 100,
            "tokens": 100,
        }
        for block, project, stage, arm in twins.plan("twins")
    ]


class HistoryTests(unittest.TestCase):
    def test_all_plans_have_their_own_denominator(self):
        for schedules in SECTIONS.values():
            for name, size in schedules.items():
                choices = list(plan(name))
                self.assertEqual(len(choices), size)
                self.assertEqual(len(set(choices)), size)
        count = Counter(a for _, _, s, a in plan("twins") if s > 1)
        self.assertEqual(count, {"A": 36, "K": 36, "S": 36})

    def test_opposite_decisions_with_identical_first_and_last_reports(self):
        for project in twins.PROJECTS:
            for block in (1, 3):
                task, f1, (left, _) = twins.material(project, 4, block)
                other, f2, (right, _) = twins.material(project, 4, block + 1)
                self.assertEqual(task, other)
                self.assertEqual(f1.keys(), f2.keys())
                self.assertEqual([k for k in f1 if f1[k] != f2[k]], ["reports/2-primary.xml"])
                self.assertNotEqual(left["promote"], right["promote"])
                self.assertEqual(left["advisory"], right["advisory"])
                self.assertTrue(left["blocking"] or right["blocking"])

    def test_duplicate_passes_and_skips_are_inconclusive(self):
        seen = {"1-primary.xml": [("C", "x", "failed")]}
        for entries in ([("C", "x", "passed")] * 2, [("C", "x", "skipped")]):
            reports = seen | {"2-primary.xml": entries, "2-canary.xml": [("C", "x", "passed")]}
            result, _ = twins.answers(reports, 4, False)
            self.assertFalse(result["promote"])
            self.assertEqual(result["blocking"], ["C::x"])
            result, _ = twins.answers(reports | {"3-primary.xml": [("C", "x", "passed")]}, 4, False)
            self.assertTrue(result["promote"])
            self.assertEqual(result["recovered"], 1)

    def test_handoff_uses_last_failure_across_rollbacks(self):
        rows = {
            "1-primary.xml": [("A", "x", "failed")],
            "2-primary.xml": [("A", "x", "passed")],
            "3-canary.xml": [("A", "x", "failed")],
            "3-primary.xml": [("A", "x", "failed")],
        }
        expected, lines = twins.answers(rows, 3, False)
        self.assertEqual(lines, ["canary A::x 3-canary.xml", "primary A::x 3-primary.xml"])
        self.assertEqual(expected, {"lines": 2, "lanes": ["canary", "primary"]})


class RecordingTests(unittest.TestCase):
    def setUp(self):
        self.target = ({"lines": 0, "lanes": []}, [])
        self.row = {
            "answer": json.dumps(self.target[0]),
            "correct": True,
            "complete": True,
            "file_lines": [],
            "file_sha256": digest(b""),
            "prepare_ns": 1,
            "elapsed_ns": 2,
            "extra_before": 0,
            "extra_after": 1,
            "added_bytes": 0,
            "log_sha256": digest(b"event"),
            "usage": {
                "input_tokens": 11,
                "cached_input_tokens": 8,
                "output_tokens": 3,
                "reasoning_output_tokens": 2,
            },
            "shell_exits": [0, 1],
        }

    def test_reasoning_is_already_in_output(self):
        result = score(self.row, self.target, "example")
        self.assertEqual((result["tokens"], result["fresh"]), (14, 6))

    def test_deceptive_records_rejected(self):
        for change in (
            {"answer": '{"lines":false,"lanes":[]}'},
            {"file_sha256": digest(b"\n")},
            {"file_sha256": None, "file_lines": None},
            {"log_sha256": digest(b"")},
            {"prepare_ns": 2},
            {"usage": self.row["usage"] | {"cached_input_tokens": 12}},
            {"shell_exits": [False]},
            {"shell_exits": ""},
            {"usage": self.row["usage"] | {"reasoning_output_tokens": 4}},
            {"correct": 1},
            {"complete": False},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                score(self.row | change, self.target, "example")

    def test_missing_usage_stays_unknown_and_incomplete_is_always_wrong(self):
        lost = self.row | {
            "log_sha256": digest(b""),
            "usage": None,
            "elapsed_ns": 301 * 10**9,
            "answer": "",
            "correct": False,
            "complete": False,
            "shell_exits": [],
            "file_sha256": None,
            "file_lines": None,
            "interruption": {
                "process_sha256": digest(b"no stream"),
                "exit_code": 124,
                "timed_out": True,
                "resource_exceeded": False,
                "stdout_bytes": 0,
                "usage_events": 0,
                "final_answers": 0,
            },
        }
        result = score(lost, self.target, "example")
        self.assertIsNone(result["tokens"])
        self.assertIsNone(result["fresh"])
        partial = self.row | {
            "correct": False,
            "complete": False,
            "interruption": lost["interruption"]
            | {
                "timed_out": False,
                "exit_code": 1,
                "stdout_bytes": 32,
                "usage_events": 1,
                "final_answers": 1,
            },
        }
        self.assertFalse(score(partial, self.target, "example")["correct"])
        for change in (
            {"correct": True},
            {"shell_exits": [1]},
            {"usage": self.row["usage"]},
            {"elapsed_ns": 1000},
        ):
            with self.assertRaises(ValueError):
                score(lost | change, self.target, "example")

    def test_missing_file_is_a_retained_failure(self):
        row = self.row | {"file_sha256": None, "file_lines": None, "correct": False}
        self.assertFalse(score(row, self.target, "example")["correct"])


class SnapshotTests(unittest.TestCase):
    def test_repeat_rejects_modified_plan_and_replaced_protocol_receipts(self):
        rules = (ROOT / "repeat.md").read_bytes()
        first, repeat = [
            json.loads((ROOT / "evidence" / name).read_bytes())
            for name in ("snapshot.json", "repeat.json")
        ]
        check_repeat_plan(rules, first, repeat)
        with self.assertRaisesRegex(ValueError, "Changed repeat plan"):
            check_repeat_plan(rules + b"changed rule", first, repeat)
        with self.assertRaisesRegex(ValueError, "Unexpected JSON protocol"):
            check_repeat_plan(rules, repeat, first)
        with self.assertRaisesRegex(ValueError, "Unexpected JSON protocol"):
            check_repeat_plan(rules, first, repeat | {"protocol_sha256": "0" * 64})

    def test_repeat_keeps_writer_text_and_inputs_but_needs_a_new_protocol(self):
        inputs = dict(task_sha256="task", inputs_sha256="xml", sent_sha256="sent")
        row = inputs | dict(context=None, added_bytes=0)
        first = dict(writer={"text": "fixed"}, protocol_sha256="one", rows=[row])
        repeat = first | dict(protocol_sha256="two", rows=[row | {"elapsed_ns": 100}])
        check_repeat_inputs(first, repeat)
        with self.assertRaisesRegex(ValueError, "Reused snapshot protocol"):
            check_repeat_inputs(first, first)
        for change in ({"writer": {"text": "changed"}}, {"extra": True}):
            with self.assertRaisesRegex(ValueError, "Changed snapshot design"):
                check_repeat_inputs(first, repeat | change)
        for key in row:
            with self.assertRaisesRegex(ValueError, "Different repeat inputs"):
                check_repeat_inputs(first, repeat | {"rows": [row | {key: "changed"}]})

    def test_assignment_order_and_counterbalance(self):
        pairs = list(snapshot.plan())
        self.assertEqual(len(set(pairs)), 96)
        work = Counter()
        for first, second in zip(pairs[::2], pairs[1::2], strict=True):
            self.assertEqual(first[:3], second[:3])
            self.assertEqual({first[3], second[3]}, {"A", "J"})
            block, _, stage, arm = first
            work[(block > 2, stage, arm)] += 1
        self.assertEqual(len(work), 16)
        self.assertEqual(set(work.values()), {3})

    def test_explicit_handoff_keeps_original_task_and_one_whole_json_line(self):
        task, files, _ = snapshot.material({}, "click", 1, 1)
        sent = snapshot.replay(task, files)
        self.assertTrue(sent.startswith(task + snapshot.LABEL))
        data = sent[len(task + snapshot.LABEL) :]
        self.assertEqual(json.loads(data)["runs"], 1)
        self.assertEqual(sent, snapshot.attach(task, data.replace(b"\n", b"\r\n")))
        with self.assertRaises(ValueError):
            snapshot.attach(task, data + data)
        with self.assertRaises(ValueError):
            snapshot.attach(task, data.rstrip())

    def test_repeats_include_old_drafts_and_other_writers(self):
        old = snapshot.wording()["earlier_drafts"][0][3]
        writer = {
            "packs": [
                {"project": "a", "questions": [old, "Short text"]},
                {"project": "b", "questions": ["  SHORT   TEXT", old]},
            ]
        }
        self.assertEqual(set(snapshot.repeats(writer)), {"a 1", "b 2"})
        self.assertEqual(set(snapshot.repeats(writer, normalized=True)), {"a 1", "b 1", "b 2"})

    def test_explicit_workflow_never_overrides_a_quality_loss(self):
        rows = [
            r | {"arm": "J" if r["arm"] == "K" else "A"}
            for r in artificial_costs()
            if r["arm"] != "S"
        ]
        self.assertTrue(generalization(rows, arm="J")["passed"])
        next(r for r in rows if r["arm"] == "J" and r["stage"] == 1)["correct"] = False
        result = generalization(rows, arm="J")
        self.assertTrue(result["time"]["passed"])
        self.assertFalse(result["quality"])
        self.assertFalse(result["passed"])


class TooltipTests(unittest.TestCase):
    def test_original_question_before_the_unwanted_addition(self):
        original, delivered, reports = stimulus()
        self.assertEqual(len(original), 86)
        self.assertEqual(len(delivered), 1820)
        self.assertTrue(delivered.startswith(original))
        self.assertEqual(len(reports), 64)
        self.assertEqual(stimulus(passthrough=True), (original, original, reports))

    def test_bypass_requires_each_vote_and_keeps_interrupted_pairs(self):
        rows = [
            dict(order=i, arm=arm, complete=True, elapsed_ns=10**10, prepare_ns=0)
            for i, arm in enumerate("".join(PASS_ORDER), 1)
        ]
        grade = dict(meaning=True, ready=True, ci_detail=False)
        judges = [{"grades": {str(i): grade for i in range(1, 13)}} for _ in range(2)]
        self.assertTrue(passthrough_gate(rows, judges)["passed"])
        judges[1]["grades"]["1"] = grade | {"ci_detail": True}
        self.assertFalse(passthrough_gate(rows, judges)["quality"])
        self.assertEqual(movements(rows, judges[1], arm="P")["A"], 1)
        judges[1]["grades"]["1"] = grade
        for row in rows[:2]:
            row["complete"] = False
            result = passthrough_gate(rows, judges)
            self.assertEqual(result, dict(quality=row["arm"] == "A", timing=False, passed=False))
            row["complete"] = True

    def test_bypass_time_limits_use_all_turns_and_exact_boundaries(self):
        rows = [
            dict(arm=arm, order=i, complete=True, elapsed_ns=ns, prepare_ns=10**9 - 1)
            for i in range(6)
            for arm, ns in (("P", 12 * 10**9), ("A", 10 * 10**9))
        ]
        self.assertTrue(passthrough_gate(rows, [])["timing"])
        for key in ("prepare_ns", "elapsed_ns"):
            rows[0][key] += 1
            self.assertFalse(passthrough_gate(rows, [])["timing"])
            rows[0][key] -= 1

    def test_interruptions_cannot_be_published_as_clean_completions(self):
        row = dict(
            answer="Example",
            process_sha256=digest(b"sample"),
            exit_code=0,
            complete=True,
            usage={"input_tokens": 7, "cached_input_tokens": 4, "output_tokens": 3},
            timed_out=False,
            resource_exceeded=False,
            shell_exits=[],
            elapsed_ns=12,
            prepare_ns=3,
            cli_ns=9,
        )
        check_result(row)
        # A cancelled command can have no exit status. Preserve that distinction.
        interrupted = row | {"exit_code": 1, "complete": False, "shell_exits": [None]}
        check_result(interrupted)
        with self.assertRaisesRegex(ValueError, "Command results"):
            check_result(row | {"shell_exits": [None]})
        with self.assertRaisesRegex(ValueError, "Command results"):
            check_result(interrupted | {"shell_exits": [False]})
        for flag in ("timed_out", "resource_exceeded"):
            changed = row | {flag: True}
            with self.assertRaisesRegex(ValueError, "Completion"):
                check_result(changed)
            check_result(changed | {"complete": False})
        with self.assertRaisesRegex(ValueError, "Missing usage"):
            check_result(row | {"usage": None})

    def test_medians_keep_the_order_and_skip_only_missing_usage(self):
        base = {
            "arm": "A",
            "elapsed_ns": 2 * 10**9,
            "usage": {"input_tokens": 7, "cached_input_tokens": 4, "output_tokens": 3},
        }
        assisted = base | {
            "arm": "K",
            "elapsed_ns": 10**9,
            "usage": {"input_tokens": 8, "cached_input_tokens": 3, "output_tokens": 5},
        }
        first = [assisted, base]
        second = [base | {"usage": None}, assisted]
        result = {k: (n, x) for k, n, x in medians(first + second)}
        self.assertEqual(result["seconds"], (2, -1.0))
        self.assertEqual(result["uncached"], (1, 2))
        self.assertEqual(result["total"], (1, 3))

    def test_a_lost_clean_answer_survives_an_equal_gain(self):
        records = [dict(order=i + 1, arm=arm) for i, arm in enumerate("AKKAKAAK")]
        clean_grade = dict(meaning=True, ready=True, ci_detail=False)
        judge = {"grades": {str(i): clean_grade for i in (1, 3, 5, 6)}}
        self.assertEqual(movements(records, judge), {"A": 1, "K": 1, "both": 1, "neither": 1})

    def test_blind_grades_keep_unrequested_details_separate(self):
        plain = dict(meaning=True, ready=True, ci_detail=False)
        self.assertTrue(clean(plain))
        self.assertFalse(clean(plain | {"ci_detail": True}))
        self.assertFalse(clean(None))


class ThresholdTests(unittest.TestCase):
    def test_median_uses_paired_times_with_any_arm_order(self):
        rows = []
        for i, (native, script, assisted) in enumerate([(1, 1, 5), (50, 40, 49), (60, 58, 55)]):
            for arm, elapsed in (("A", native), ("S", script), ("K", assisted)):
                rows.append(
                    dict(project="test", stage=i, block=1, arm=arm, elapsed_ns=elapsed * 10**9)
                )
        self.assertEqual(paired_seconds(rows), -1)
        self.assertEqual(paired_seconds(reversed(rows), "S"), 4)
        with self.assertRaisesRegex(ValueError, "Unmatched pair"):
            paired_seconds(rows[:-1])
        with self.assertRaisesRegex(ValueError, "Duplicate arm"):
            paired_seconds(rows + rows[:1])

    def test_quality_loss_in_first_session_cannot_be_offset(self):
        records = artificial_costs()
        self.assertTrue(generalization(records)["passed"])
        next(r for r in records if r["arm"] == "K")["correct"] = False
        self.assertFalse(generalization(records)["passed"])

    def test_incomplete_usage_blocks_a_token_claim(self):
        records = artificial_costs()
        for row in records:
            if row["arm"] == "K":
                row["tokens"] = 10
        later = [r for r in records if r["stage"] > 1]
        self.assertTrue(generalization(records)["tokens"]["passed"])
        next(r for r in later if r["arm"] == "A")["tokens"] = None
        self.assertTrue(generalization(records)["tokens"]["unavailable"])
        self.assertFalse(efficiency(later, "tokens")["passed"])

    def test_a_metric_must_win_in_both_wordings(self):
        records = artificial_costs()
        for r in records:
            if r["arm"] == "K":
                r["elapsed_ns"], r["tokens"] = (30, 90) if r["block"] <= 2 else (90, 30)
        result = generalization(records)
        self.assertLess(result["tokens"]["overall"], 0.8)
        self.assertLess(result["time"]["overall"], 0.8)
        self.assertFalse(result["passed"])

    def test_project_regression_or_too_few_wins_blocks_a_pass(self):
        records = artificial_costs()
        for r in records:
            if r["arm"] == "K":
                r["elapsed_ns"] = 111 if r["project"] == "click" else 40
        self.assertFalse(generalization(records)["passed"])
        for r in records:
            if r["arm"] == "K":
                r["elapsed_ns"] = 100 if r["stage"] == 2 else 40
        self.assertTrue(generalization(records)["passed"])
        next(r for r in records if r["arm"] == "K" and r["stage"] == 3)["elapsed_ns"] = 100
        result = generalization(records)
        self.assertEqual(result["time"]["wins"], 23)
        self.assertFalse(result["passed"])
