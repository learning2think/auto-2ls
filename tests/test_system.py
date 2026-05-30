from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

from auto_tools.commands import backups, notes, system
from auto_tools.config import AutoToolsConfig


class SystemCommandTests(unittest.TestCase):
    def test_doctor_returns_success_code(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = system.doctor(Namespace())

        self.assertEqual(code, 0)
        self.assertIn("Environment checks", output.getvalue())

    def test_config_init_dry_run_does_not_write_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "auto-tools.toml"
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                code = system.config_init(Namespace(output=target, force=False, dry_run=True))

            self.assertEqual(code, 0)
            self.assertFalse(target.exists())
            self.assertIn("dry run", output.getvalue())

    def test_note_uses_config_default_folder(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            notes_dir = Path(temp_dir) / "configured-notes"
            config = AutoToolsConfig(notes_dir=notes_dir)

            code = notes.add_note(Namespace(text=["hello"], folder=None, config=config))

            self.assertEqual(code, 0)
            self.assertTrue(any(notes_dir.glob("*.md")))

    def test_note_cli_arg_overrides_config_folder(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            configured = Path(temp_dir) / "configured"
            explicit = Path(temp_dir) / "explicit"
            config = AutoToolsConfig(notes_dir=configured)

            code = notes.add_note(Namespace(text=["hello"], folder=explicit, config=config))

            self.assertEqual(code, 0)
            self.assertFalse(configured.exists())
            self.assertTrue(any(explicit.glob("*.md")))

    def test_backup_uses_config_default_destination(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.txt"
            destination = root / "backups"
            source.write_text("data", encoding="utf-8")
            config = AutoToolsConfig(backup_dir=destination)

            code = backups.backup(Namespace(source=source, destination=None, config=config))

            self.assertEqual(code, 0)
            self.assertTrue(any(destination.glob("*.zip")))
