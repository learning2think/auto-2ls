from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from auto_tools.config import ENV_CONFIG, load_config, parse_config, write_default_config


class ConfigTests(unittest.TestCase):
    def tearDown(self) -> None:
        os.environ.pop(ENV_CONFIG, None)

    def test_loads_config_from_env_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "custom.toml"
            config_path.write_text(
                """
[paths]
notes_dir = "my-notes"
backup_dir = "backups"

[ocr]
lang = "eng"

[output]
color = "never"

[replace_text]
extensions = [".txt"]

[profiles]
downloads = "~/Downloads"
""",
                encoding="utf-8",
            )
            os.environ[ENV_CONFIG] = str(config_path)

            config = load_config()

            self.assertEqual(config.path, config_path)
            self.assertEqual(config.notes_dir, (config_path.parent / "my-notes").resolve())
            self.assertEqual(config.backup_dir, (config_path.parent / "backups").resolve())
            self.assertEqual(config.ocr_lang, "eng")
            self.assertEqual(config.color, "never")
            self.assertEqual(config.replace_extensions, [".txt"])
            self.assertIn("downloads", config.profiles)

    def test_write_default_config_refuses_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "auto-tools.toml"
            write_default_config(config_path)

            with self.assertRaises(FileExistsError):
                write_default_config(config_path)

    def test_parses_automation_group(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "auto-tools.toml"
            config_path.write_text(
                """
[automation.downloads]
source = "downloads"
recursive = true

[[automation.downloads.rules]]
name = "Images"
extensions = ["jpg", ".png"]
name_contains = "photo"
older_than_days = 3
target = "pictures"
action = "move"
""",
                encoding="utf-8",
            )

            config = parse_config(config_path)
            group = config.automation["downloads"]
            rule = group.rules[0]

            self.assertEqual(group.source, (config_path.parent / "downloads").resolve())
            self.assertTrue(group.recursive)
            self.assertEqual(rule.extensions, [".jpg", ".png"])
            self.assertEqual(rule.name_contains, "photo")
            self.assertEqual(rule.older_than_days, 3)
            self.assertEqual(rule.target, (config_path.parent / "pictures").resolve())

    def test_rejects_unknown_automation_action(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "auto-tools.toml"
            config_path.write_text(
                """
[automation.downloads]
source = "downloads"

[[automation.downloads.rules]]
name = "Bad"
target = "trash"
action = "delete"
""",
                encoding="utf-8",
            )

            with self.assertRaises(ValueError):
                parse_config(config_path)
