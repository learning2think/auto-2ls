from __future__ import annotations

import locale
import os
import shutil
import sys

from auto_tools.config import config_as_rows, default_config_path, get_config, write_default_config
from auto_tools.console import section, success, summary, table, warning


def doctor(args) -> int:
    checks = [
        ("Python", sys.version.split()[0], "ok"),
        ("Executable", sys.executable, "ok"),
        ("Encoding", sys.stdout.encoding or "unknown", "ok" if sys.stdout.encoding else "warn"),
        ("Preferred encoding", locale.getpreferredencoding(False), "ok"),
        ("PATH", "set" if bool(os.environ.get("PATH")) else "missing", "ok" if os.environ.get("PATH") else "warn"),
    ]
    for command in ("git", "gh", "tesseract"):
        path = shutil.which(command)
        checks.append((command, path or "not found", "ok" if path else "warn"))

    config = get_config(args)
    for group in config.automation.values():
        checks.append(
            (
                f"automation.{group.name}.source",
                group.source,
                "ok" if group.source.is_dir() else "warn",
            )
        )

    section("Environment checks")
    table(("Check", "Value", "Status"), checks)
    warnings = sum(1 for _, _, status in checks if status != "ok")
    if warnings:
        warning(f"Doctor finished with {warnings} warning(s).")
    else:
        success("Doctor passed.")
    summary((("Warnings", warnings),))
    return 0


def config_show(args) -> int:
    config = get_config(args)
    section("Configuration")
    table(("Key", "Value"), config_as_rows(config))
    return 0


def config_path(args) -> int:
    config = get_config(args)
    section("Configuration paths")
    table(
        ("Kind", "Path"),
        (
            ("active", config.path or "not found"),
            ("default", default_config_path()),
        ),
    )
    return 0


def config_init(args) -> int:
    target = (args.output or default_config_path()).expanduser().resolve()
    if args.dry_run:
        section("Config init plan")
        table(("File", "Action"), ((target, "would write default config"),))
        summary((("Mode", "dry run"),))
        return 0

    write_default_config(target, overwrite=args.force)
    success("Configuration file created.")
    summary((("File", target),))
    return 0
