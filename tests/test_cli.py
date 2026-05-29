from __future__ import annotations

import unittest

from auto_tools.cli import main


class CliTests(unittest.TestCase):
    def test_help_exits_successfully(self) -> None:
        with self.assertRaises(SystemExit) as context:
            main(["--help"])

        self.assertEqual(context.exception.code, 0)

    def test_missing_file_returns_error(self) -> None:
        code = main(["ocr", "missing.jpg"])

        self.assertEqual(code, 1)

    def test_version_exits_successfully(self) -> None:
        with self.assertRaises(SystemExit) as context:
            main(["--version"])

        self.assertEqual(context.exception.code, 0)
