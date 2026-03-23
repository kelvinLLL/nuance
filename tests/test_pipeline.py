from __future__ import annotations

import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from pipelines.engine import run_pipeline


FIXTURES_DIR = Path(__file__).parent / "fixtures"


class PipelineTest(unittest.TestCase):
    def test_pipeline_generates_docusaurus_outputs_from_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            workspace = Path(temp_dir)
            overview = run_pipeline(
                workspace=workspace,
                snapshot_date=date(2026, 3, 23),
                fixtures_path=FIXTURES_DIR / "sample-observations.json",
            )

            programming_rising = overview["domains"]["programming"]["proven_rising"]
            self.assertGreaterEqual(len(programming_rising), 1)
            self.assertEqual(programming_rising[0]["title"], "Docusaurus")

            item_doc = workspace / "generated" / "docs" / "items" / "docusaurus.md"
            self.assertTrue(item_doc.exists())
            self.assertIn("Docusaurus", item_doc.read_text(encoding="utf-8"))

            overview_json = workspace / "generated" / "api" / "overview" / "latest.json"
            payload = json.loads(overview_json.read_text(encoding="utf-8"))
            self.assertEqual(payload["snapshot_date"], "2026-03-23")
            self.assertIn("New & Fancy", (workspace / "generated" / "docs" / "methodology.mdx").read_text(encoding="utf-8"))

    def test_generated_item_frontmatter_quotes_special_titles(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            workspace = Path(temp_dir)
            run_pipeline(
                workspace=workspace,
                snapshot_date=date(2026, 3, 23),
                fixtures_path=FIXTURES_DIR / "special-title-observations.json",
            )

            item_doc = workspace / "generated" / "docs" / "items" / "albert-einstein-s-brain-what-have-scientists-discovered.md"
            contents = item_doc.read_text(encoding="utf-8")
            self.assertIn('title: "Albert Einstein’s brain: What have scientists discovered?"', contents)
            self.assertIn("A psychology-flavored article with punctuation that breaks unquoted YAML front matter.", contents)
            self.assertNotIn("<p>", contents)

    def test_incremental_refresh_preserves_first_seen_and_adds_history(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            workspace = Path(temp_dir)
            run_pipeline(
                workspace=workspace,
                snapshot_date=date(2026, 3, 22),
                fixtures_path=FIXTURES_DIR / "incremental-day1.json",
            )
            run_pipeline(
                workspace=workspace,
                snapshot_date=date(2026, 3, 23),
                fixtures_path=FIXTURES_DIR / "incremental-day2.json",
            )

            state_path = workspace / "data" / "state" / "entities.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            entity = next(iter(state.values()))
            self.assertEqual(entity["first_seen_on"], "2026-03-22")
            self.assertEqual(entity["last_seen_on"], "2026-03-23")
            self.assertEqual(set(entity["daily_mentions"].keys()), {"2026-03-22", "2026-03-23"})


if __name__ == "__main__":
    unittest.main()
