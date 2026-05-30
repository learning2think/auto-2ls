from __future__ import annotations

import os
import tempfile
import time
import unittest
from argparse import Namespace
from pathlib import Path

from auto_tools.commands import rules
from auto_tools.config import AutoToolsConfig, AutomationGroup, AutomationRule


def make_config(group: AutomationGroup) -> AutoToolsConfig:
    return AutoToolsConfig(automation={group.name: group})


class RulesTests(unittest.TestCase):
    def test_rules_run_dry_run_does_not_move_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "downloads"
            target = root / "pictures"
            source.mkdir()
            file_path = source / "photo.jpg"
            file_path.write_text("image", encoding="utf-8")
            group = AutomationGroup(
                name="downloads",
                source=source,
                rules=[AutomationRule(name="Images", action="move", target=target, extensions=[".jpg"])],
            )

            code = rules.rules_run(Namespace(group="downloads", dry_run=True, limit=None, config=make_config(group)))

            self.assertEqual(code, 0)
            self.assertTrue(file_path.exists())
            self.assertFalse((target / "photo.jpg").exists())

    def test_rules_run_moves_matching_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "downloads"
            target = root / "pictures"
            source.mkdir()
            file_path = source / "photo.jpg"
            file_path.write_text("image", encoding="utf-8")
            group = AutomationGroup(
                name="downloads",
                source=source,
                rules=[AutomationRule(name="Images", action="move", target=target, extensions=[".jpg"])],
            )

            code = rules.rules_run(Namespace(group="downloads", dry_run=False, limit=None, config=make_config(group)))

            self.assertEqual(code, 0)
            self.assertFalse(file_path.exists())
            self.assertTrue((target / "photo.jpg").exists())

    def test_first_matching_rule_wins(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "downloads"
            first = root / "first"
            second = root / "second"
            source.mkdir()
            (source / "photo.jpg").write_text("image", encoding="utf-8")
            group = AutomationGroup(
                name="downloads",
                source=source,
                rules=[
                    AutomationRule(name="First", action="move", target=first, extensions=[".jpg"]),
                    AutomationRule(name="Second", action="move", target=second, extensions=[".jpg"]),
                ],
            )

            code = rules.rules_run(Namespace(group="downloads", dry_run=False, limit=None, config=make_config(group)))

            self.assertEqual(code, 0)
            self.assertTrue((first / "photo.jpg").exists())
            self.assertFalse((second / "photo.jpg").exists())

    def test_name_conflict_uses_unique_target(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "downloads"
            target = root / "pictures"
            source.mkdir()
            target.mkdir()
            (source / "photo.jpg").write_text("new", encoding="utf-8")
            (target / "photo.jpg").write_text("old", encoding="utf-8")
            group = AutomationGroup(
                name="downloads",
                source=source,
                rules=[AutomationRule(name="Images", action="move", target=target, extensions=[".jpg"])],
            )

            code = rules.rules_run(Namespace(group="downloads", dry_run=False, limit=None, config=make_config(group)))

            self.assertEqual(code, 0)
            self.assertTrue((target / "photo.jpg").exists())
            self.assertTrue((target / "photo_2.jpg").exists())

    def test_older_than_days_filters_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "downloads"
            target = root / "archive"
            source.mkdir()
            old_file = source / "old.zip"
            new_file = source / "new.zip"
            old_file.write_text("old", encoding="utf-8")
            new_file.write_text("new", encoding="utf-8")
            old_time = time.time() - 10 * 24 * 60 * 60
            os.utime(old_file, (old_time, old_time))
            group = AutomationGroup(
                name="downloads",
                source=source,
                rules=[
                    AutomationRule(
                        name="Old archives",
                        action="move",
                        target=target,
                        extensions=[".zip"],
                        older_than_days=7,
                    )
                ],
            )

            code = rules.rules_run(Namespace(group="downloads", dry_run=False, limit=None, config=make_config(group)))

            self.assertEqual(code, 0)
            self.assertTrue((target / "old.zip").exists())
            self.assertTrue(new_file.exists())
