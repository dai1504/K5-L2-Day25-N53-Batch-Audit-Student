"""Regressions for the Git staging, roster and sparse QC workflow."""

import contextlib
import csv
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from labkit import __main__ as check
from labkit.qc_contract import FIELDS, LOTS, population


class FinalSubmissionTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.git("init", "-q")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def test_original_starter_diagram_is_allowed_but_other_images_are_blocked(self):
        diagram = Path("docs/assets/vf_axes_kitti.jpg")
        target = self.root / diagram
        target.parent.mkdir(parents=True)
        target.write_bytes((check.ROOT / diagram).read_bytes())
        other = target.with_name("camera.jpg")
        other.write_bytes(b"fixture camera image")
        self.git("add", "-f", ".")
        with patch.object(check, "ROOT", self.root):
            self.assertEqual(list(check.tracked_leaks()), ["docs/assets/camera.jpg"])

            target.write_bytes(other.read_bytes())
            self.git("add", "-f", diagram.as_posix())
            self.assertEqual(set(check.tracked_leaks()), {"docs/assets/camera.jpg", diagram.as_posix()})

    def test_staged_content_checked_before_milestone(self):
        ket = self.root / "ket-qua"
        ket.mkdir()
        revision = ket / "verdict_revised.json"
        revision.write_text("old", encoding="utf-8")
        self.git("add", "ket-qua")
        revision.write_text("corrected", encoding="utf-8")
        with patch.object(check, "ROOT", self.root):
            problems = check.check_submission(ket, "submit", self.root/"data")
        self.assertTrue(any("stage" in item and "verdict_revised.json" in item for item in problems))

    def test_lock_allows_unstaged_report_draft_but_submit_checks_it(self):
        ket = self.root / "ket-qua"
        ket.mkdir()
        (ket / "diagnosis.json").write_text("{}", encoding="utf-8")
        self.git("add", "ket-qua")
        report = self.root / "report" / "team" / "101_An.md"
        report.parent.mkdir(parents=True)
        report.write_text("draft before defence", encoding="utf-8")
        with patch.object(check, "ROOT", self.root):
            self.assertIn("ket-qua/diagnosis.json", check.check_staged_files(ket, "lock"))
            with self.assertRaisesRegex(ValueError, "report/team/101_An.md"):
                check.check_staged_files(ket, "submit")

    def test_roster_requires_each_report(self):
        (self.root / "TEAM.md").write_text(
            "## Thành viên\n\n| MSSV | Họ và tên | Mã vai | Phần việc |\n"
            "| --- | --- | --- | --- |\n| 101 | An | P1 | QC |\n| 102 | Binh | P2 | T4 |\n", encoding="utf-8")
        (self.root / "report/team").mkdir(parents=True)
        (self.root / "report/team/101_An.md").write_text("report", encoding="utf-8")
        from labkit.git_gate import check_member_reports
        with self.assertRaisesRegex(ValueError, "102"):
            check_member_reports(self.root, {"report/team/101_An.md"})

    def test_alphanumeric_student_ids_match_roster_and_reports(self):
        from labkit.git_gate import FINAL_ADDITIONS, check_member_reports, team_members

        (self.root / "TEAM.md").write_text(
            "## Thành viên\n\n| MSSV | Họ và tên | Mã vai | Phần việc |\n"
            "| --- | --- | --- | --- |\n"
            "| 2A202603202 | Nguyễn Thanh Thản | P1 | Kế hoạch |\n"
            "| 2A202603165 | Phan Thanh Hào | P2 | Script |\n", encoding="utf-8")
        reports = {"report/team/2A202603202_NguyenThanhThan.md",
                   "report/team/2A202603165_PhanThanhHao.md"}
        for name in reports:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("Báo cáo cá nhân", encoding="utf-8")
            self.assertIsNotNone(FINAL_ADDITIONS.fullmatch(name))
        self.assertEqual(team_members(self.root), {"2A202603202", "2A202603165"})
        check_member_reports(self.root, reports)

    def test_all_available_boxes_can_lock_a_sparse_lot_on_hold(self):
        ket, data = self.root / "ket-qua", self.root / "data"
        ket.mkdir()
        files = {}
        for lot in LOTS:
            path = data / lot / "prelabel.json"
            path.parent.mkdir(parents=True)
            boxes = [{"x": 10, "y": 0, "label": "Car"}] * (7 if lot == "lo1" else 12)
            path.write_text(json.dumps({"frames":{"s01f00":boxes}}), encoding="utf-8")
            files[lot] = path
        lots = {lot: {"verdict":"Release"} for lot in LOTS}
        lots["lo1"] = {"verdict":"Hold", "qc_shortfall":"Còn đúng bảy box đủ điều kiện."}
        pool = population(files)
        rows = [key for key in pool if key[0] == "lo1"]
        for lot in LOTS[1:]:
            rows.extend([key for key in pool if key[0] == lot][:10 if lot in ("lo2", "lo3") else 11])
        with (ket / "qc.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(FIELDS)
            writer.writerows([(*row, "P1", "OK", "", "") for row in rows])
        (ket / "decision.md").write_text('Seed: random.seed("N01")', encoding="utf-8")
        messages = []
        out = io.StringIO()
        with contextlib.redirect_stderr(out), patch.object(check, "ROOT", Path(check.__file__).resolve().parents[1]):
            check.check_qc(ket, data, {"group":"N01","lots":lots}, messages)
        self.assertEqual(messages, [])
        self.assertIn("lo1", out.getvalue())


    def test_missing_root_cause_warns_without_blocking_diagnosis(self):
        ket = self.root / "ket-qua"
        ket.mkdir()
        lots = {lot: {"type": "L-NONE", "flag": False, "verdict": "Release", "final_file": ""}
                for lot in LOTS}
        lots["lo1"]["verdict"] = "Hold"
        lots["lo2"].update(verdict="Rework", root_cause="không rõ")
        (ket / "diagnosis.json").write_text(json.dumps({"group": "N03", "lots": lots}), encoding="utf-8")
        messages, warnings = [], io.StringIO()
        with contextlib.redirect_stderr(warnings):
            check.check_diagnosis(ket, messages)
        self.assertEqual(messages, [])
        self.assertIn("lo1", warnings.getvalue())
        self.assertIn("lo2", warnings.getvalue())
        self.assertIn("Ở lock-d25, đây chỉ là cảnh báo.", warnings.getvalue())
        self.assertIn("Coach tính điểm theo phán quyết cuối tại submit-d25.", warnings.getvalue())
        self.assertNotIn("nhận nửa điểm", warnings.getvalue())

    def test_revision_missing_root_cause_does_not_inherit_previous_one(self):
        from labkit.qc_contract import read_revision

        path = self.root / "verdict_revised.json"
        path.write_text(json.dumps({"group": "N03", "lots": {
            "lo1": {"verdict": "Rework", "evidence": "3/8 box có cùng lỗi E3"}
        }}), encoding="utf-8")
        revised = read_revision(path, "N03", {"lo1": {"verdict": "Hold", "root_cause": "model"}})
        self.assertEqual(revised["lo1"]["verdict"], "Rework")
        self.assertIsNone(revised["lo1"]["root_cause"])
