from __future__ import annotations

import contextlib
import io
import unittest

from auto_tools.cli import main


class CliTests(unittest.TestCase):
    def test_help_exits_successfully(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as context:
            main(["--help"])

        self.assertEqual(context.exception.code, 0)
        self.assertIn("Common workflows:", output.getvalue())
        self.assertIn("auto-tools <command> --help", output.getvalue())

    def test_missing_file_returns_error(self) -> None:
        code = main(["ocr", "missing.jpg"])

        self.assertEqual(code, 1)

    def test_version_exits_successfully(self) -> None:
        with self.assertRaises(SystemExit) as context:
            main(["--version"])

        self.assertEqual(context.exception.code, 0)

    def test_command_help_has_examples(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as context:
            main(["old-files", "--help"])

        self.assertEqual(context.exception.code, 0)
        self.assertIn("Examples:", output.getvalue())
        self.assertIn("--dry-run", output.getvalue())

    def test_config_commands_are_in_help(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output), self.assertRaises(SystemExit):
            main(["--help"])

        self.assertIn("doctor", output.getvalue())
        self.assertIn("config-show", output.getvalue())
        self.assertIn("rules-init", output.getvalue())
        self.assertIn("rules-list", output.getvalue())
        self.assertIn("rules-run", output.getvalue())

    def test_rules_run_missing_group_returns_error(self) -> None:
        code = main(["rules-run", "missing", "--dry-run"])

        self.assertEqual(code, 1)
