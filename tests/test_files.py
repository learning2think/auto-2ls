from __future__ import annotations

import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

from auto_tools.commands import files


class FileCommandTests(unittest.TestCase):
    def test_sort_files_dry_run_does_not_move_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "photo.jpg"
            source.write_text("fake image", encoding="utf-8")

            code = files.sort_files(Namespace(folder=root, dry_run=True, recursive=False))

            self.assertEqual(code, 0)
            self.assertTrue(source.exists())
            self.assertFalse((root / "images").exists())

    def test_clean_empty_folders_removes_nested_folder(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            empty = root / "a" / "b"
            empty.mkdir(parents=True)

            code = files.clean_empty_folders(Namespace(folder=root, dry_run=False))

            self.assertEqual(code, 0)
            self.assertFalse(empty.exists())
            self.assertFalse((root / "a").exists())
