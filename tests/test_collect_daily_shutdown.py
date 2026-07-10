from __future__ import annotations

import os
import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import collect_daily_shutdown as shutdown  # noqa: E402


class DailyShutdownDraftTests(unittest.TestCase):
    def test_collect_modified_markdown_files_for_target_date(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            included = root / "today.md"
            excluded = root / "older.md"
            included.write_text("today", encoding="utf-8")
            excluded.write_text("older", encoding="utf-8")
            target = date(2026, 7, 10)
            timestamp = datetime(2026, 7, 10, 12, 0).timestamp()
            older_timestamp = datetime(2026, 7, 9, 12, 0).timestamp()
            os.utime(included, (timestamp, timestamp))
            os.utime(excluded, (older_timestamp, older_timestamp))

            files = shutdown.collect_modified_files([root], target, {".md"}, 2)

            self.assertEqual([item.path for item in files], [included])

    def test_render_markdown_contains_evidence_and_review_sections(self) -> None:
        target = date(2026, 7, 10)
        note_root = Path("/vault")
        document = shutdown.render_markdown(
            target,
            [
                shutdown.RepoActivity(
                    Path("/code/demo"), "main", ("abc123 feat: add draft",), (" M README.md",)
                )
            ],
            [shutdown.ModifiedFile(note_root / "papers" / "sample.md", note_root)],
            [shutdown.ModifiedFile(Path("/code/demo/logs/run.log"), Path("/code/demo"))],
            20,
        )

        self.assertIn('title: "Daily Shutdown Draft - 2026-07-10"', document)
        self.assertIn("[[papers/sample]]", document)
        self.assertIn("`logs/run.log`", document)
        self.assertIn("## Tomorrow's Minimum Actions", document)

    def test_default_output_uses_daily_shutdown_folder(self) -> None:
        output = shutdown.default_output(Path("/vault"), date(2026, 7, 10))
        self.assertEqual(
            output,
            Path("/vault/ai知识库/每日收尾/2026-07-10-Daily-Shutdown-Draft.md"),
        )

    def test_existing_output_requires_force(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "draft.md"
            output.write_text("existing", encoding="utf-8")
            with self.assertRaises(SystemExit):
                shutdown.main(
                    [
                        "--date",
                        "2026-07-10",
                        "--project-root",
                        temp_dir,
                        "--notes-root",
                        temp_dir,
                        "--output",
                        str(output),
                    ]
                )


if __name__ == "__main__":
    unittest.main()
