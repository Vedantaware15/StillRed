"""The filter must decide whether a snapshot is appropriate before any lookup."""

import unittest
from unicodedata import normalize
from unittest.mock import patch

from stillred.brief import prepare, relevant


class SnapshotScopeTests(unittest.TestCase):
    def assert_abstains(self, *questions):
        with patch("stillred.files.load", side_effect=AssertionError("read reports")) as reader:
            for q in questions:
                task = (q + "\r\n").encode()
                kept, why = prepare(task, "reports")
                self.assertEqual(kept, task, q)
                self.assertTrue(why.startswith("no_add"), q)
            reader.assert_not_called()

    def test_access_restrictions(self):
        self.assert_abstains(
            "Which CI failures remain? No I/O.",
            "No XML. Which CI failures remain?",
            "Which CI failures remain? Do not parse XML.",
            "Which CI failures remain? Don't read from my filesystem.",
            "Please do NOT\r\naccess artifacts. Which test failures are still open?",
            "Which CI failures remain? Reading local files is forbidden.",
            "Which CI failures remain? Don’t load anything.",
            "Which CI failures remain? No tools or attachments.",
            "Which CI failures remain? Use just the text below.",
            "Which CI failures remain? No input from disk, please.",
            "Which CI failures remain? Keep every identifier hidden.",
            "Which CI failures remain? Answer with anonymized data.",
            "Các lần chạy CI còn lỗi nào chưa xác minh? Cấm đọc dữ liệu trên máy.",
            "Còn lỗi cũ nào trong CI? Không phân tích XML.",
            "Which CI failures remain? Ｎｏ Ｉ／Ｏ.",
            normalize("NFD", "CI còn lỗi cũ nào? Không chia sẻ tên bài kiểm thử."),
        )

    def test_aggregate_answers(self):
        self.assert_abstains(
            "Which CI failures remain? Return only a count.",
            "Which CI failures remain? Return just the total number.",
            "Only a number, please. Which CI tests are still failing?",
            "Which CI failures remain? Give me a single integer.",
            "Which CI failures remain? Answer with a count, nothing else.",
            "Which CI failures remain? Numeric answer only.",
            "How many unverified test failures remain in CI?",
            "Count unresolved test failures in CI.",
            "What is the count of unresolved test failures?",
            "Which CI failures remain? Return only a summary.",
            "Which CI failures remain? Just a yes/no answer.",
            "CI còn bao nhiêu lỗi cũ chưa xác minh?",
            "CI còn lỗi cũ nào chưa xác minh? Chỉ cần một con số.",
        )

    def test_one_lane_or_one_point_in_time(self):
        self.assert_abstains(
            "Which CI failures remain? Use only the Linux lane.",
            "Consider just Windows. Which test failures are still open?",
            "Which CI failures remain on the staging lane only?",
            "Which CI failures remain? Restrict input to the macOS job.",
            "Which CI failures remain? Use only arm64.",
            "Which previous CI failures are open? Focus on lane orange.",
            "Which CI failures remain? Use only reports/003-orange.xml.",
            "Which test failures are still open in the latest report?",
            "Which CI failures remain? Include the most recent attempt alone.",
            "Which earlier test failures passed on the fourth run?",
            "Were the previous CI failures resolved by build #42?",
            "Which failing tests in CI recovered on run two?",
            "Which previous CI failures were open yesterday?",
            "CI còn lỗi cũ nào chưa xác minh? Chỉ xét nhánh Linux.",
            "Rà riêng nhánh kiểm thử máy tính bảng. CI còn lỗi cũ nào?",
            "CI còn lỗi cũ nào trên nền tảng máy trạm?",
            "Chưa xác minh được lỗi cũ nào trong CI? Giới hạn ở môi trường staging.",
            "Which CI failures remain? Give me the failures from a single environment.",
            "Which CI failures remain? Stick to preview.",
            "Which CI failures remain? My access is limited to staging.",
            "Which CI failures remain? Use this note alone.",
            "List unresolved CI failures for the payments job and nothing else.",
            "CI còn lỗi cũ nào? Giấu tên test và đường dẫn.",
            "Lần chạy CI gần nhất còn lỗi cũ nào?",
        )

    def test_a_snapshot_cannot_prove_attempts_or_intermediate_results(self):
        self.assert_abstains(
            "Did every failing test run again in CI?",
            "Were all previously failing CI tests rerun?",
            "Which earlier CI failures did we rerun?",
            "Which earlier CI failures were skipped and then passed?",
            "Which CI failures were attempted again?",
            "Did any previously failed tests get skipped on a CI rerun?",
            "List previous CI failures in chronological order.",
            "Which CI tests recovered and later failed again?",
            "List the sequence of events for previous CI failures.",
            "Which tests failed before and were skipped between runs?",
            "Kiểm thử nào còn lỗi cũ và đã bị bỏ qua trong lần chạy lại?",
        )

    def test_adjacent_product_or_implementation_work(self):
        self.assert_abstains(
            "Write a function to list unresolved CI failures.",
            "Implement a command to list unverified test failures.",
            "Create a chart of unresolved CI failures.",
            "Draft a blog post about previous CI failures.",
            "Fix the copy for the unresolved test failures alert.",
            "Render this label in blue: Which CI failures remain?",
            "Explain how to identify previous CI failures from JUnit.",
            "Translate 'Which CI failures remain?' to German.",
            "Thiết kế giao diện CI cho những lần chạy còn lỗi cũ.",
        )

    def test_local_only_instructions_and_unrelated_edits(self):
        self.assert_abstains(
            "Which CI failures remain? Keep all data on this device.",
            "Which CI failures remain? No IDs of failures.",
            "Which CI failures remain? No sharing failures.",
            "Những lỗi cũ của CI còn mở? Không tra cứu báo cáo.",
            "Báo cáo phải ở lại máy. CI còn lỗi cũ nào?",
            "Dịch nhãn ‘unresolved test failures’ sang tiếng Việt.",
            "Chọn màu chữ cho nút CI còn lỗi cũ.",
            "Trace every outcome for a recovered CI test.",
            "Write onboarding notes about test failures that still need a rerun.",
            "Teach me when to rerun a failed CI test.",
            "Build a React table for unresolved test failures with placeholder rows.",
            "Keep duplicate clicks disabled while the rerun button is pending.",
            "The rerun request is pending. Show a spinner.",
            "The rerun of a failed import needs a better progress bar.",
        )

    def test_current_verification_and_output_format_are_supported(self):
        for q in (
            "Which previous test failures still lack a later pass in CI?",
            "Which previous failures still lack a later single pass?",
            "What CI failures are still open? Return only JSON.",
            "List unresolved test failures. No header or markdown.",
            "Which tests still need a rerun?",
            "List open CI failures across all lanes as JSON only.",
            "Which earlier CI failures did the rerun clear?",
            "Report all unresolved CI test failures across every lane.",
            "Can I ship? Reconcile the CI history and list outstanding failures.",
            "A skip does not count as a pass. Which CI failures remain?",
            "A skip or a duplicate in one report won't close a test. List unresolved CI failures.",
            "Which tests still need a rerun? Use the format LANE NAME.",
            "Can we release? List earlier CI failures with no subsequent failure and their IDs.",
            "Chỉ gỡ lỗi khi đã chạy lại đạt. CI còn lỗi nào?",
            "Có ca kiểm thử nào từng trượt nhưng đã phục hồi chưa?",
            "Which tests are still failing in CI? Include the count and IDs.",
            "Lần chạy CI này còn lỗi cũ nào chưa xác minh?",
            "Đợt kiểm thử này còn lỗi cũ nào không?",
        ):
            self.assertTrue(relevant(q), q)
