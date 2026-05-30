from __future__ import annotations

import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

from auto_tools.commands import manifest


class ManifestTests(unittest.TestCase):
    def test_create_and_check_manifest_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            folder = root / "data"
            folder.mkdir()
            (folder / "a.txt").write_text("alpha", encoding="utf-8")
            output = root / "manifest.json"

            create_code = manifest.create_manifest(
                Namespace(folder=folder, output=output, no_recursive=False)
            )
            check_code = manifest.check_manifest(Namespace(manifest=output, folder=folder))

            self.assertEqual(create_code, 0)
            self.assertEqual(check_code, 0)

    def test_check_manifest_detects_changed_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            folder = root / "data"
            folder.mkdir()
            file_path = folder / "a.txt"
            file_path.write_text("alpha", encoding="utf-8")
            output = root / "manifest.json"
            manifest.create_manifest(Namespace(folder=folder, output=output, no_recursive=False))

            file_path.write_text("beta", encoding="utf-8")
            code = manifest.check_manifest(Namespace(manifest=output, folder=folder))

            self.assertEqual(code, 1)

    def test_folder_diff_detects_differences(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            left = root / "left"
            right = root / "right"
            left.mkdir()
            right.mkdir()
            (left / "same.txt").write_text("same", encoding="utf-8")
            (right / "same.txt").write_text("same", encoding="utf-8")
            (left / "changed.txt").write_text("left", encoding="utf-8")
            (right / "changed.txt").write_text("right", encoding="utf-8")
            (left / "left-only.txt").write_text("left", encoding="utf-8")

            code = manifest.folder_diff(Namespace(left=left, right=right, no_recursive=False))

            self.assertEqual(code, 1)

    def test_folder_diff_matches_identical_folders(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            left = root / "left"
            right = root / "right"
            left.mkdir()
            right.mkdir()
            (left / "same.txt").write_text("same", encoding="utf-8")
            (right / "same.txt").write_text("same", encoding="utf-8")

            code = manifest.folder_diff(Namespace(left=left, right=right, no_recursive=False))

            self.assertEqual(code, 0)
