from __future__ import annotations

import contextlib
import io
import unittest

from auto_tools import console


class ConsoleTests(unittest.TestCase):
    def tearDown(self) -> None:
        console.configure_color("auto")

    def test_color_always_adds_ansi_codes(self) -> None:
        output = io.StringIO()
        console.configure_color("always")

        with contextlib.redirect_stdout(output):
            console.success("Done")

        self.assertIn("\033[32m", output.getvalue())

    def test_color_never_omits_ansi_codes(self) -> None:
        output = io.StringIO()
        console.configure_color("never")

        with contextlib.redirect_stdout(output):
            console.success("Done")

        self.assertNotIn("\033[32m", output.getvalue())
        self.assertIn("[OK] Done", output.getvalue())
