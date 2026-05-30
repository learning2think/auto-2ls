from __future__ import annotations

import argparse
import compileall
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from auto_tools import __version__


def _run(command: list[str]) -> int:
    print(f"> {' '.join(command)}")
    completed = subprocess.run(command, cwd=ROOT)
    return completed.returncode


def check(_: argparse.Namespace) -> int:
    with tempfile.TemporaryDirectory(prefix="daily-auto-tools-pycache-") as cache:
        os.environ["PYTHONPYCACHEPREFIX"] = cache
        ok = compileall.compile_dir(ROOT / "auto_tools", quiet=1)
    if not ok:
        return 1

    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        return 1

    return smoke(argparse.Namespace())


def test(_: argparse.Namespace) -> int:
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


def smoke(_: argparse.Namespace) -> int:
    commands = [
        [sys.executable, "-B", "-m", "auto_tools", "--help"],
        [sys.executable, "-B", "-m", "auto_tools", "doctor"],
        [sys.executable, "-B", "-m", "auto_tools", "config-init", "--dry-run"],
        [sys.executable, "-B", "-m", "auto_tools", "config-show"],
        [sys.executable, "-B", "-m", "auto_tools", "rules-init", "--dry-run"],
        [sys.executable, "-B", "-m", "auto_tools", "rules-list"],
    ]
    for command in commands:
        code = _run(command)
        if code != 0:
            return code
    return 0


def version(_: argparse.Namespace) -> int:
    print(__version__)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Developer helper commands.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser("check", help="Run compile, tests, and CLI smoke check.")
    check_parser.set_defaults(func=check)

    test_parser = subparsers.add_parser("test", help="Run unit tests.")
    test_parser.set_defaults(func=test)

    smoke_parser = subparsers.add_parser("smoke", help="Run CLI smoke checks.")
    smoke_parser.set_defaults(func=smoke)

    version_parser = subparsers.add_parser("version", help="Print project version.")
    version_parser.set_defaults(func=version)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args) or 0)


if __name__ == "__main__":
    raise SystemExit(main())
