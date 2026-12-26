"""Test the judge and the schedule independently of model output."""

import json
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import lastfailed
import policy
from artifacts import matches, read_lines
from controls import TASKS
from design import material, project_key, schedule
from followup import artifact_name, plan
from followup import material as followup
from native import summary
from rerun import record
from study import correct, data, oracle
from verify import check_files, check_interruption, digest, gate, release_passed, totals


class DesignTests(unittest.TestCase):
    def test_actual_artifact_bytes(self):
        for blob in (b"line", b"line\n", b"line\r\n", b"x\ny", b"x\r\ny\r\n", b""):
            self.assertTrue(matches(read_lines(blob), digest(blob)), blob)
        for extra in (b"\r", b"\v", b"\f", b"\n\n", "\u2028".encode()):
            self.assertNotEqual(read_lines(b"line" + extra), ["line"], extra)
            self.assertFalse(matches(["line"], digest(b"line" + extra)), extra)
        self.assertFalse(matches([], digest(b"\n")))

    def test_live_and_offline_reject_the_same_files(self):
        for blob in (b"a\r\nb\n", b"a\nb\r\n", b"a\rb", b"a\vb", b"a\xffb", b"a\n\nb"):
            self.assertIsNone(read_lines(blob), blob)
            self.assertFalse(matches(["a", "b"], digest(blob)), blob)
        for blob in (b"a\nb", b"a\r\nb", b"a\nb\n", b"a\r\nb\r\n"):
            self.assertEqual(read_lines(blob), ["a", "b"], blob)
            self.assertTrue(matches(["a", "b"], digest(blob)), blob)

    def test_promotion_ignores_advisory_failures(self):
        schedule = list(policy.plan())
        self.assertEqual(len(set(schedule)), 8)
        self.assertEqual([r[-1] for r in schedule[::2]], list("AKAK"))
        for block, project, stage, _arm in schedule:
            task, reports, expected = policy.material(project, stage, block)
            decision, lines = expected
            self.assertEqual(len(reports), 4)
            self.assertIn(b"Only primary blocks release", task)
            self.assertIsNone(lines)
            self.assertEqual(decision["promote"], project in ("preview", "clear"))
            self.assertEqual(bool(decision["advisory"]), project in ("preview", "both"))
            self.assertEqual(len(decision["blocking"]) + decision["recovered"], 10)
            if project == "preview":
                wrong = decision | {"promote": False}
                self.assertFalse(correct(json.dumps(wrong), None, expected))

    def test_file_hashes_bind_bytes_before_normalization(self):
        rows = [
            {"order": 1, "file_lines": ["badge"]},
            {"order": 2, "rerun": []},
            {"order": 3, "rerun": None},
        ]
        checksums = {"1": digest(b"badge\r\n"), "2": digest(b"")}
        check_files(rows, checksums)
        for altered in (
            {"1": checksums["1"]},
            checksums | {"1": digest(b"badge\v")},
            checksums | {"2": digest(b"\n")},
            checksums | {"3": digest(b"")},
        ):
            with self.assertRaises(ValueError):
                check_files(rows, altered)

    def test_missing_telemetry_never_counts_as_zero_usage(self):
        # Exercise the offline scorer only. No generated row goes into the study.
        failed = dict(
            complete=False,
            correct=False,
            elapsed_ns=301 * 10**9,
            prepare_ns=0,
            usage=None,
            answer="",
            log_sha256=digest(b""),
            shell_exits=[],
            interruption=dict(
                timed_out=True,
                exit_code=124,
                limit_seconds=300,
                stdout_bytes=0,
                stderr_bytes=0,
                utc_span_us=301 * 10**6,
                process_sha256=digest(b"process"),
            ),
        )
        check_interruption("lastfailed", failed, None, "timeout")
        for name in ("release", "guard"):
            with self.assertRaises(ValueError):
                check_interruption(name, failed, None, "timeout")
        with self.assertRaises(ValueError):
            check_interruption("lastfailed", failed | {"correct": True}, None, "timeout")
        success = dict(correct=True, usage={}, elapsed_ns=10**9, prepare_ns=0)
        result = totals([success, failed])
        self.assertEqual((result["ok"], result["n"], result["seconds"]), (1, 2, 302))
        for key in ("tokens", "fresh", "input", "cached", "output", "commands", "nonzero"):
            self.assertIsNone(result[key])

    def test_cleared_then_reopened_after_rollback(self):
        order = list(lastfailed.plan())
        self.assertEqual(len(order), len(set(order)))
        self.assertEqual(len(order), 32)
        for block in (1, 2):
            build = lastfailed.material
            initial = build("config", 1, block)[2][0]["failed"]
            partial = build("config", 2, block)[2][0]
            self.assertFalse(partial["hold"])
            self.assertEqual(partial["pending"], [])
            self.assertEqual(initial, partial["cleared"])
            handoff = build("config", 3, block)[2]
            self.assertEqual(handoff, ({"lines": 0, "lanes": []}, []))
            self.assertFalse(correct(json.dumps(handoff[0]), None, handoff))
            self.assertTrue(correct(json.dumps(handoff[0]), [], handoff))
            rollback = build("config", 4, block)[2][0]
            self.assertFalse(rollback["promote"])
            self.assertEqual(initial, rollback["blocking"])
            self.assertEqual(rollback["recovered"], 0)
            self.assertTrue(build("markup", 2, block)[2][0]["hold"])

    def test_live_runner_retains_incomplete_assignments(self):
        # Only exercise the runner's failure paths. These are never measurement data.
        def interrupted(command, *, stdout, stderr, timeout, **kwargs):
            stdout.write(b'{"type":"partial')
            stderr.write(b"diagnostic")
            raise subprocess.TimeoutExpired(command, timeout)

        def incomplete(command, *, stdout, **kwargs):
            stdout.write(b'{"type":"turn.failed"}\n')
            return subprocess.CompletedProcess(command, 1)

        for effect, kind in [(interrupted, "TimeoutExpired"), (incomplete, "RuntimeError")]:
            with tempfile.TemporaryDirectory() as folder:
                output = Path(folder).resolve()
                with (
                    patch("rerun.subprocess.run", side_effect=effect),
                    self.assertRaises(SystemExit),
                ):
                    record(output / "codex.exe", output, 1, next(plan()))
                row = json.loads((output / "results.jsonl").read_text("utf8"))
                self.assertEqual(row["failure"], kind)
                self.assertEqual(row["order"], 1)
                self.assertFalse(row["complete"] or row["correct"])
                self.assertIsNone(row["usage"])
                self.assertGreaterEqual(row["elapsed_ns"], row["prepare_ns"])
                self.assertTrue((output / "001.jsonl").read_bytes())
                if effect is interrupted:
                    self.assertEqual((output / "001.stderr").read_bytes(), b"diagnostic")

    def test_every_reference_answer_passes(self):
        for project in ("trial", "config", "markup", "names"):
            for stage in (1, 2, 3, 4):
                expected = oracle(data(project), stage)
                self.assertTrue(correct(json.dumps(expected[0]), expected[1], expected))
        for _, target in TASKS:
            self.assertTrue(correct(json.dumps(target), None, (target, None)))

    def test_order_matters_for_python_split(self):
        target = TASKS[1][1]
        reverse = {"values": list(reversed(target["values"]))}
        self.assertFalse(correct(json.dumps(reverse), None, (target, None)))

    def test_fail_on_deceptive_answers(self):
        expected = {"hold": True, "pending": ["A", "B"]}, None
        valid = '{"hold":true,"pending":["B","A"]}'
        self.assertTrue(correct(valid, None, expected))
        for wrong in (
            valid.replace("true", "1"),
            valid.replace("true", 'false,"hold":true'),
            valid.replace('"B"', '"A"'),
            valid.replace('"B"', '"B","B"'),
            valid + " Extra",
        ):
            self.assertFalse(correct(wrong, None, expected))
        self.assertFalse(correct('{"lines":1}', None, ({"lines": 1}, ["x"])))

    def test_input_balance(self):
        rows = list(schedule())
        self.assertEqual(len(rows), 104)
        self.assertEqual(len(rows), len(set(rows)))
        self.assertEqual(
            Counter(arm for _, p, i, arm in rows if p != "zero" and i > 1),
            {"A": 18, "K": 18, "N": 18},
        )
        self.assertEqual(Counter(arm for _, p, _, arm in rows if p == "zero"), {"A": 16, "K": 16})
        keys = {project_key(*row) for row in rows}
        self.assertEqual(len(keys), 18 + 32)
        for block, project, stage, arm in rows:
            if block == 2 or arm != "A":
                continue
            orders = [[r[3] for r in rows if r[:3] == (b, project, stage)] for b in (1, 2)]
            self.assertEqual(orders[0], orders[1][::-1])
            if project != "zero":
                self.assertEqual(material(project, stage, 1)[1:], material(project, stage, 2)[1:])

    def test_oracle_separates_lanes(self):
        jobs = [
            {"job": "1-primary", "tests": ["a", "b"], "failed": ["a", "b"]},
            {"job": "2-primary", "tests": ["b"], "failed": []},
            {"job": "3-preview", "tests": ["a", "b"], "failed": ["b"]},
            {"job": "4-primary", "tests": ["b"], "failed": ["b"]},
        ]
        self.assertEqual(oracle(jobs, 3)[1], ["preview b 3-preview.xml", "primary a 1-primary.xml"])
        self.assertEqual(
            oracle(jobs, 4)[0],
            {"promote": False, "blocking": ["a", "b"], "advisory": ["b"], "recovered": 0},
        )

    def test_additional_controls(self):
        rows = list(plan(near=True))
        self.assertEqual(len(set(rows)), 32)
        self.assertEqual(len({project_key(*r) for r in rows}), 32)
        for number in range(1, 9):
            orders = [[a for b, _, s, a in rows if b == i and s == number] for i in (3, 4)]
            self.assertEqual(orders[0], orders[1][::-1])
            _, files, target = followup("zero", number, 3)
            self.assertTrue(correct(json.dumps(target[0]), target[1], target))
            if target[1] is not None:
                self.assertNotIn(artifact_name(3, number), files)
                self.assertFalse(correct(json.dumps(target[0]), None, target))
                self.assertFalse(correct(json.dumps(target[0]), ["wrong"], target))

    def test_helper_alone_carries_the_required_evidence(self):
        # N gets a fair shot. Its rows should suffice for every scored history question.
        for project in ("config", "markup", "names"):
            for stage in range(2, 5):
                _, files, (answer, lines) = material(project, stage, 1)
                with tempfile.TemporaryDirectory() as folder:
                    for path, content in files.items():
                        (Path(folder) / Path(path).name).write_bytes(content)
                    rows = json.loads(summary(Path(folder)).splitlines()[-1])
                pending = []
                recovered = []
                for lane, _, test, last, proof in rows:
                    key = test.split("[")[1].removesuffix("]")
                    if proof is None:
                        pending.append((lane, key, last))
                    elif lane == "primary":
                        recovered.append(key)
                primary = sorted(key for lane, key, _ in pending if lane == "primary")
                preview = sorted(key for lane, key, _ in pending if lane == "preview")
                if stage == 2:
                    self.assertEqual(primary, answer["pending"])
                    self.assertEqual(sorted(recovered), answer["cleared"])
                if stage == 3:
                    self.assertEqual(sorted(" ".join(r) for r in pending), lines)
                if stage == 4:
                    self.assertEqual(primary, answer["blocking"])
                    self.assertEqual(preview, answer["advisory"])
                    self.assertEqual(len(recovered), answer["recovered"])

    def test_efficiency_never_excuses_a_lost_decision(self):
        # Synthetic inputs only exercise gate logic. They are never part of the evidence.
        rows = [
            dict(
                block=b,
                project=p,
                stage=s,
                arm=a,
                elapsed_ns=100 if a == "A" else 60,
                tokens=100 if a == "A" else 60,
                prepare_ns=1,
                correct=True,
                context=None,
            )
            for b, p, s, a in schedule()
        ]
        self.assertTrue(gate(rows)["passed"])
        for row in rows:
            if row["arm"] == "K" and row["project"] != "zero":
                row["correct"] = False
                self.assertFalse(gate(rows)["passed"])
                row["correct"] = True
        for row in rows:
            if row["project"] != "zero" and row["stage"] == 4:
                row["correct"] = False
        self.assertFalse(gate(rows)["passed"])

    def test_nearby_regressions_stop_a_release(self):
        historical = {"study": True, "recheck": True, "near": True}
        for main, controls in ((False, True), (True, False), (False, False), (True, True)):
            passed = dict(historical, release=main, guard=controls)
            self.assertEqual(release_passed(passed), main and controls)

    def test_gate_checks_both_blocks(self):
        rows = [
            dict(
                block=b,
                project=p,
                stage=s,
                arm=a,
                elapsed_ns=100 if a == "A" or b == 2 else 30,
                tokens=100 if a == "A" or b == 1 else 30,
                prepare_ns=0,
                correct=True,
                context=None,
            )
            for b, p, s, a in schedule()
        ]
        self.assertFalse(gate(rows)["passed"])
