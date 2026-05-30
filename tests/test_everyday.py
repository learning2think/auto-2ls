from __future__ import annotations

import contextlib
import io
import os
import tempfile
import time
import unittest
from argparse import Namespace
from pathlib import Path

from auto_tools.commands import everyday


class EverydayTests(unittest.TestCase):
    def test_hash_file_outputs_sha256(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "a.txt"
            source.write_text("hello", encoding="utf-8")
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                code = everyday.hash_file(Namespace(files=[source], algorithm="sha256"))

            self.assertEqual(code, 0)
            self.assertIn("2cf24dba5fb0a30e", output.getvalue())

    def test_recent_files_lists_new_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            recent = root / "recent.txt"
            recent.write_text("new", encoding="utf-8")
            old = root / "old.txt"
            old.write_text("old", encoding="utf-8")
            old_time = time.time() - 10 * 24 * 60 * 60
            os.utime(old, (old_time, old_time))
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                code = everyday.recent_files(
                    Namespace(folder=root, days=1, top=20, recursive=False, extensions=None)
                )

            self.assertEqual(code, 0)
            self.assertIn("recent.txt", output.getvalue())
            self.assertNotIn("old.txt", output.getvalue())

    def test_replace_text_dry_run_keeps_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "a.txt"
            source.write_text("hello world", encoding="utf-8")

            code = everyday.replace_text(
                Namespace(
                    folder=root,
                    find="world",
                    replace="there",
                    recursive=False,
                    extensions=None,
                    dry_run=True,
                )
            )

            self.assertEqual(code, 0)
            self.assertEqual(source.read_text(encoding="utf-8"), "hello world")

    def test_replace_text_applies_change(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "a.txt"
            source.write_text("hello world", encoding="utf-8")

            code = everyday.replace_text(
                Namespace(
                    folder=root,
                    find="world",
                    replace="there",
                    recursive=False,
                    extensions=[".txt"],
                    dry_run=False,
                )
            )

            self.assertEqual(code, 0)
            self.assertEqual(source.read_text(encoding="utf-8"), "hello there")

    def test_json_format_writes_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "input.json"
            output = root / "pretty.json"
            source.write_text('{"b":1,"a":2}', encoding="utf-8")

            code = everyday.json_format(
                Namespace(file=source, output=output, in_place=False, check=False, indent=2, sort_keys=True)
            )

            self.assertEqual(code, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), '{\n  "a": 2,\n  "b": 1\n}\n')

    def test_json_format_check_detects_unformatted_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "input.json"
            source.write_text('{"a":1}', encoding="utf-8")

            code = everyday.json_format(
                Namespace(file=source, output=None, in_place=False, check=True, indent=2, sort_keys=False)
            )

            self.assertEqual(code, 1)
