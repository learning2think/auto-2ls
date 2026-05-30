from __future__ import annotations

import os
import sys
from typing import Iterable, Sequence


_COLOR_MODE = "auto"
_COLORS = {
    "green": "\033[32m",
    "yellow": "\033[33m",
    "red": "\033[31m",
    "cyan": "\033[36m",
    "dim": "\033[2m",
    "reset": "\033[0m",
}


def configure_color(mode: str) -> None:
    global _COLOR_MODE
    if mode not in {"auto", "always", "never"}:
        raise ValueError("color mode must be auto, always, or never")
    _COLOR_MODE = mode


def _use_color(stream) -> bool:
    if _COLOR_MODE == "always":
        return True
    if _COLOR_MODE == "never" or "NO_COLOR" in os.environ:
        return False
    return bool(getattr(stream, "isatty", lambda: False)())


def _paint(text: str, color: str, stream=sys.stdout) -> str:
    if not _use_color(stream):
        return text
    return f"{_COLORS[color]}{text}{_COLORS['reset']}"


def section(title: str) -> None:
    print(_paint(title, "cyan"))
    print(_paint("-" * len(title), "dim"))


def info(message: str) -> None:
    print(f"{_paint('[INFO]', 'cyan')} {message}")


def success(message: str) -> None:
    print(f"{_paint('[OK]', 'green')} {message}")


def warning(message: str) -> None:
    print(f"{_paint('[WARN]', 'yellow')} {message}")


def error(message: str) -> None:
    print(f"{_paint('[ERROR]', 'red', sys.stderr)} {message}", file=sys.stderr)


def empty(message: str) -> None:
    print(f"{_paint('[EMPTY]', 'dim')} {message}")


def summary(items: Sequence[tuple[str, object]]) -> None:
    print()
    section("Summary")
    for key, value in items:
        print(f"{key}: {value}")


def table(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> None:
    rendered_rows = [[str(cell) for cell in row] for row in rows]
    rendered_headers = [str(header) for header in headers]
    widths = [
        max(len(rendered_headers[index]), *(len(row[index]) for row in rendered_rows))
        if rendered_rows
        else len(rendered_headers[index])
        for index in range(len(rendered_headers))
    ]

    header_line = " | ".join(header.ljust(widths[index]) for index, header in enumerate(rendered_headers))
    separator = "-+-".join("-" * width for width in widths)
    print(header_line)
    print(_paint(separator, "dim"))
    for row in rendered_rows:
        print(" | ".join(cell.ljust(widths[index]) for index, cell in enumerate(row)))


def bullet_list(title: str, items: Sequence[object]) -> None:
    if not items:
        return
    print()
    section(title)
    for item in items:
        print(f"- {item}")
