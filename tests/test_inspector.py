from __future__ import annotations

import os
import tempfile
import time
import unittest
from argparse import Namespace
from pathlib import Path

from auto_tools.commands import inspector


class InspectorTests(unittest.TestCase):
    def test_folder_report_writes_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "a.txt").write_text("hello", encoding="utf-8")
            output = root / "report.md"

            code = inspector.folder_report(Namespace(folder=root, top=5, output=output))

            report = output.read_text(encoding="utf-8")
            self.assertEqual(code, 0)
            self.assertIn("# Folder report:", report)
            self.assertIn("a.txt", report)
            self.assertIn(".txt", report)

    def test_old_files_dry_run_keeps_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            old_file = root / "old.log"
            old_file.write_text("old", encoding="utf-8")
            old_time = time.time() - 10 * 24 * 60 * 60
            os.utime(old_file, (old_time, old_time))

            code = inspector.old_files(
                Namespace(
                    folder=root,
                    days=5,
                    recursive=False,
                    extensions=[".log"],
                    move_to=None,
                    delete=True,
                    dry_run=True,
                )
            )

            self.assertEqual(code, 0)
            self.assertTrue(old_file.exists())

    def test_old_files_moves_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            target = root / "archive"
            old_file = root / "old.zip"
            old_file.write_text("old", encoding="utf-8")
            old_time = time.time() - 10 * 24 * 60 * 60
            os.utime(old_file, (old_time, old_time))

            code = inspector.old_files(
                Namespace(
                    folder=root,
                    days=5,
                    recursive=False,
                    extensions=["zip"],
                    move_to=target,
                    delete=False,
                    dry_run=False,
                )
            )

            self.assertEqual(code, 0)
            self.assertFalse(old_file.exists())
            self.assertTrue((target / "old.zip").exists())

    def test_old_files_rejects_delete_and_move_together(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)

            with self.assertRaises(ValueError):
                inspector.old_files(
                    Namespace(
                        folder=root,
                        days=5,
                        recursive=False,
                        extensions=None,
                        move_to=root / "archive",
                        delete=True,
                        dry_run=True,
                    )
                )
