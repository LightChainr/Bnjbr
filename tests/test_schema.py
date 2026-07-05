from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SchemaSurfaceTests(unittest.TestCase):
    def test_admin_comparator_pool_schema_matches_expected_columns(self) -> None:
        path = ROOT / "templates" / "admin_comparator_pool.csv"
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader)
        self.assertEqual(
            header,
            [
                "paper_id",
                "is_target",
                "year",
                "year_delta",
                "journal_relation",
                "topic_weight",
                "type_weight",
                "inclusion_tier",
                "evidence_level",
                "source_url",
                "cluster_tags",
                "similarity_to_target",
                "high_similarity_flag",
                "similarity_basis",
                "notes",
            ],
        )

    def test_reviewer_packet_index_schema_matches_expected_columns(self) -> None:
        path = ROOT / "templates" / "reviewer_packet_index.csv"
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader)
        self.assertEqual(
            header,
            [
                "paper_id",
                "year_or_bucket",
                "article_type",
                "evidence_level",
                "dossier_path",
                "topic_cluster",
                "method_cluster",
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
        self.assertIn("journal_profile_fit_scores", payload)


if __name__ == "__main__":
    unittest.main()
