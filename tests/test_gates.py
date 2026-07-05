from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "bnjbr_score.py"
EXAMPLES = ROOT / "examples"


class ValidationErrorTests(unittest.TestCase):
    def test_missing_dimension_rows_raise_clear_error(self) -> None:
        score_rows = (EXAMPLES / "example_score_sheet.csv").read_text(encoding="utf-8").splitlines()
        trimmed = [line for line in score_rows if ",validation_depth," not in line]
        with tempfile.TemporaryDirectory(prefix="bnjbr_case_") as tmp:
            tmpdir = Path(tmp)
            bad_scores = tmpdir / "bad_scores.csv"
            bad_scores.write_text("\n".join(trimmed) + "\n", encoding="utf-8")
            out_dir = tmpdir / "out"
            proc = subprocess.run(
                [
                    "python3",
                    str(SCRIPT),
                    "--config",
                    str(EXAMPLES / "example_config.json"),
                    "--comparators",
                    str(EXAMPLES / "example_comparator_pool.csv"),
                    "--scores",
                    str(bad_scores),
                    "--deid-report",
                    str(EXAMPLES / "example_deid_attack_report.json"),
                    "--out",
                    str(out_dir),
                ],
                capture_output=True,
                text=True,
            )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("missing required dimensions", proc.stderr)

    def test_metrics_fixture_marks_example_as_exploratory(self) -> None:
        payload = json.loads((EXAMPLES / "expected_bnjbr_metrics.json").read_text(encoding="utf-8"))
        self.assertFalse(payload["formal_evaluation"])


if __name__ == "__main__":
    unittest.main()
