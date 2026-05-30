from __future__ import annotations

from pathlib import Path

from auto_tools.console import empty, section, summary, table


TEXT_EXTENSIONS = {
    ".bat",
    ".css",
    ".html",
    ".ini",
    ".js",
    ".json",
    ".md",
    ".ps1",
    ".py",
    ".toml",
    ".ts",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}


def collect_todos(args) -> int:
    folder = args.folder.expanduser().resolve()
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a folder")

    iterator = folder.rglob("*") if args.recursive else folder.iterdir()
    rows = []
    for path in iterator:
        if not path.is_file() or path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(lines, start=1):
            upper_line = line.upper()
            if "TODO" in upper_line or "FIXME" in upper_line:
                rows.append((path, number, line.strip()))

    if rows:
        section("TODO/FIXME results")
        table(("File", "Line", "Text"), rows)
    else:
        empty("No TODO/FIXME lines found.")
    summary((("Matches", len(rows)),))
    return 0
