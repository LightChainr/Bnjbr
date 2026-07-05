from __future__ import annotations

import csv
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List, Optional, Tuple


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "bnjbr_score.py"
EXAMPLES = ROOT / "examples"


def load_csv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: List[Dict[str, str]]) -> None:
    if not rows:
        raise ValueError("rows must be non-empty")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


class BnjbrScoreTests(unittest.TestCase):
    maxDiff = None

    def run_score(
        self,
        config: Path,
        comparators: Path,
        scores: Path,
        deid_report: Optional[Path],
        expect_success: bool = True,
    ) -> Tuple[subprocess.CompletedProcess, Path]:
        out_dir = Path(tempfile.mkdtemp(prefix="bnjbr_test_out_"))
        cmd = [
            "python3",
            str(SCRIPT),
            "--config",
            str(config),
            "--comparators",
            str(comparators),
            "--scores",
            str(scores),
            "--out",
            str(out_dir),
        ]
        if deid_report is not None:
            cmd.extend(["--deid-report", str(deid_report)])
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if expect_success and proc.returncode != 0:
            self.fail(proc.stderr or proc.stdout)
        if not expect_success and proc.returncode == 0:
            self.fail("expected failure but command succeeded")
        return proc, out_dir

    def test_example_run_is_exploratory_when_full_text_pool_is_below_threshold(self) -> None:
        proc, out_dir = self.run_score(
            EXAMPLES / "example_config.json",
            EXAMPLES / "example_comparator_pool.csv",
            EXAMPLES / "example_score_sheet.csv",
            EXAMPLES / "example_deid_attack_report.json",
        )
        self.assertEqual(proc.returncode, 0)
        metrics = json.loads((out_dir / "bnjbr_metrics.json").read_text(encoding="utf-8"))
        report = (out_dir / "bnjbr_report.md").read_text(encoding="utf-8")
        self.assertFalse(metrics["formal_evaluation"])
        self.assertEqual(metrics["full_text_scored_comparator_count"], 4)
        self.assertIn("full_text comparators entered scoring", metrics["quality_gate_warning"])
        self.assertIn("Exploratory mode; formal ranking withheld.", report)

    def test_gate_blocks_when_no_deid_report_is_provided(self) -> None:
        proc, _ = self.run_score(
            EXAMPLES / "example_config.json",
            EXAMPLES / "example_comparator_pool.csv",
            EXAMPLES / "example_score_sheet.csv",
            None,
            expect_success=False,
        )
        self.assertIn("No de-identification attack report was provided", proc.stderr)

    def test_formal_evaluation_passes_when_full_text_count_reaches_minimum(self) -> None:
        comparator_rows = load_csv(EXAMPLES / "example_comparator_pool.csv")
        for row in comparator_rows:
            if row["paper_id"] in {"P004", "P007"}:
                row["evidence_level"] = "full_text"
        with tempfile.TemporaryDirectory(prefix="bnjbr_case_") as tmp:
            tmpdir = Path(tmp)
            comparators = tmpdir / "comparators.csv"
            write_csv(comparators, comparator_rows)
            _, out_dir = self.run_score(
                EXAMPLES / "example_config.json",
                comparators,
                EXAMPLES / "example_score_sheet.csv",
                EXAMPLES / "example_deid_attack_report.json",
            )
            metrics = json.loads((out_dir / "bnjbr_metrics.json").read_text(encoding="utf-8"))
        self.assertTrue(metrics["formal_evaluation"])
        self.assertEqual(metrics["full_text_scored_comparator_count"], 6)

    def test_run_becomes_exploratory_when_scored_comparators_drop_below_minimum(self) -> None:
        comparator_rows = [row for row in load_csv(EXAMPLES / "example_comparator_pool.csv") if row["paper_id"] != "P007"]
        score_rows = [row for row in load_csv(EXAMPLES / "example_score_sheet.csv") if row["paper_id"] != "P007"]
        with tempfile.TemporaryDirectory(prefix="bnjbr_case_") as tmp:
            tmpdir = Path(tmp)
            comparators = tmpdir / "comparators.csv"
            scores = tmpdir / "scores.csv"
            write_csv(comparators, comparator_rows)
            write_csv(scores, score_rows)
            _, out_dir = self.run_score(
                EXAMPLES / "example_config.json",
                comparators,
                scores,
                EXAMPLES / "example_deid_attack_report.json",
            )
            metrics = json.loads((out_dir / "bnjbr_metrics.json").read_text(encoding="utf-8"))
        self.assertFalse(metrics["formal_evaluation"])
        self.assertEqual(metrics["valid_comparator_count"], 5)
        self.assertIn("formal ranking requires at least 6", metrics["quality_gate_warning"])

    def test_low_agreement_downgrades_formal_evaluation(self) -> None:
        comparator_rows = load_csv(EXAMPLES / "example_comparator_pool.csv")
        for row in comparator_rows:
            if row["paper_id"] in {"P004", "P007"}:
                row["evidence_level"] = "full_text"
        score_rows = load_csv(EXAMPLES / "example_score_sheet.csv")
        paper_order = sorted({row["paper_id"] for row in score_rows})
        reverse_index = {paper_id: idx for idx, paper_id in enumerate(reversed(paper_order), start=1)}
        for row in score_rows:
            if row["agent_id"] == "R2":
                row["rank"] = str(reverse_index[row["paper_id"]])
                row["score"] = f"{max(0.0, 10.0 - float(reverse_index[row['paper_id']])):.1f}"
        with tempfile.TemporaryDirectory(prefix="bnjbr_case_") as tmp:
            tmpdir = Path(tmp)
            comparators = tmpdir / "comparators.csv"
            scores = tmpdir / "scores.csv"
            write_csv(comparators, comparator_rows)
            write_csv(scores, score_rows)
            _, out_dir = self.run_score(
                EXAMPLES / "example_config.json",
                comparators,
                scores,
                EXAMPLES / "example_deid_attack_report.json",
            )
            metrics = json.loads((out_dir / "bnjbr_metrics.json").read_text(encoding="utf-8"))
        self.assertFalse(metrics["formal_evaluation"])
        self.assertLess(metrics["overall_agent_agreement"], 0.5)
        self.assertIn("Overall agent agreement", metrics["quality_gate_warning"])

    def test_output_schema_contains_expected_public_fields(self) -> None:
        comparator_rows = load_csv(EXAMPLES / "example_comparator_pool.csv")
        for row in comparator_rows:
            if row["paper_id"] in {"P004", "P007"}:
                row["evidence_level"] = "full_text"
        with tempfile.TemporaryDirectory(prefix="bnjbr_case_") as tmp:
            tmpdir = Path(tmp)
            comparators = tmpdir / "comparators.csv"
            write_csv(comparators, comparator_rows)
            _, out_dir = self.run_score(
                EXAMPLES / "example_config.json",
                comparators,
                EXAMPLES / "example_score_sheet.csv",
                EXAMPLES / "example_deid_attack_report.json",
            )
            metrics = json.loads((out_dir / "bnjbr_metrics.json").read_text(encoding="utf-8"))
        for field in [
            "report_schema_version",
            "target_scientific_percentile",
            "target_journal_fit_percentile",
            "target_scientific_position_label",
            "target_journal_fit_position_label",
            "comparator_pool_composition",
            "sensitivity_analyses",
            "recommendation",
        ]:
            self.assertIn(field, metrics)


if __name__ == "__main__":
    unittest.main()
