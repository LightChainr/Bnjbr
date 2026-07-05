from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SchemaSurfaceTests(unittest.TestCase):
    def test_private_selection_notes_schema_matches_expected_columns(self) -> None:
        path = ROOT / "templates" / "private_selection_notes.csv"
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader)
        self.assertEqual(
            header,
            [
                "paper_id",
                "journal_name",
                "journal_if",
                "journal_scope_summary",
                "inclusion_rationale",
                "first_pass_subjective_assessment",
                "evidence_level",
                "source_url",
                "cluster_tags",
            ],
        )

    def test_deid_template_is_machine_readable_json(self) -> None:
        path = ROOT / "templates" / "deid_attack_report_template.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        self.assertIn("re_identification_risk", payload)
        self.assertIn("gate_decision", payload)
        self.assertIsInstance(payload["potential_identifying_clues"], list)

    def test_example_metrics_fixture_is_valid_json(self) -> None:
        path = ROOT / "examples" / "expected_bnjbr_metrics.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        self.assertIn("target_paper_id", payload)


if __name__ == "__main__":
    unittest.main()
