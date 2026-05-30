from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

from auto_tools.config import get_config
from auto_tools.console import empty, section, success, summary, table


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


@dataclass(frozen=True)
class RecentFile:
    path: Path
    size: int
    modified: float


def _ensure_folder(path: Path) -> Path:
    folder = path.expanduser().resolve()
    if not folder.exists():
        raise FileNotFoundError(f"{folder} does not exist")
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a folder")
    return folder


def _format_size(size: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{size} B"


def _normalize_extensions(raw_extensions: list[str] | None) -> set[str] | None:
    if not raw_extensions:
        return None
    extensions = set()
    for extension in raw_extensions:
        extension = extension.lower()
        extensions.add(extension if extension.startswith(".") else f".{extension}")
    return extensions


def _iter_files(folder: Path, recursive: bool) -> Iterable[Path]:
    iterator = folder.rglob("*") if recursive else folder.iterdir()
    return (path for path in iterator if path.is_file())


def _read_text(path: Path) -> str:
    for encoding in ("utf-8", "utf-8-sig", "cp1251"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("text", b"", 0, 1, f"Cannot decode {path}")


def hash_file(args) -> int:
    algorithm = args.algorithm.lower()
    rows = []
    for raw_path in args.files:
        path = raw_path.expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(f"{path} does not exist")

        digest = hashlib.new(algorithm)
        with path.open("rb") as handle:
            while chunk := handle.read(1024 * 1024):
                digest.update(chunk)
        rows.append((algorithm, digest.hexdigest(), path))

    section("File hashes")
    table(("Algorithm", "Hash", "File"), rows)
    summary((("Files", len(rows)),))
    return 0


def recent_files(args) -> int:
    folder = _ensure_folder(args.folder)
    if args.days < 0:
        raise ValueError("--days must be zero or greater")

    cutoff = time.time() - (args.days * 24 * 60 * 60)
    extensions = _normalize_extensions(args.extensions)
    matches: list[RecentFile] = []
    for path in _iter_files(folder, args.recursive):
        if extensions and path.suffix.lower() not in extensions:
            continue
        stat = path.stat()
        if stat.st_mtime >= cutoff:
            matches.append(RecentFile(path=path, size=stat.st_size, modified=stat.st_mtime))

    matches = sorted(matches, key=lambda item: item.modified, reverse=True)[: max(1, args.top)]
    if not matches:
        empty("No recent files found.")
        return 0

    section("Recent files")
    table(
        ("Modified", "Size", "Path"),
        (
            (datetime.fromtimestamp(item.modified).strftime("%Y-%m-%d %H:%M"), _format_size(item.size), item.path)
            for item in matches
        ),
    )
    summary((("Folder", folder), ("Shown", len(matches)), ("Days", args.days)))
    return 0


def replace_text(args) -> int:
    folder = _ensure_folder(args.folder)
    extensions = _normalize_extensions(args.extensions) or _normalize_extensions(get_config(args).replace_extensions) or TEXT_EXTENSIONS
    if args.find == "":
        raise ValueError("find text cannot be empty")

    rows = []
    changed_files = 0
    total_matches = 0
    for path in sorted(_iter_files(folder, args.recursive)):
        if path.suffix.lower() not in extensions:
            continue
        try:
            original = _read_text(path)
        except UnicodeDecodeError:
            continue
        matches = original.count(args.find)
        if matches == 0:
            continue
        rows.append((path, matches))
        changed_files += 1
        total_matches += matches
        if not args.dry_run:
            path.write_text(original.replace(args.find, args.replace), encoding="utf-8")

    if rows:
        section("Text replacements" if not args.dry_run else "Text replacement plan")
        table(("File", "Matches"), rows)
    else:
        empty("No matching text found.")

    summary(
        (
            ("Mode", "dry run" if args.dry_run else "apply"),
            ("Files", changed_files),
            ("Matches", total_matches),
        )
    )
    return 0


def json_format(args) -> int:
    source = args.file.expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"{source} does not exist")
    requested_outputs = int(bool(args.output)) + int(bool(args.in_place)) + int(bool(args.check))
    if requested_outputs > 1:
        raise ValueError("Use only one of --output, --in-place, or --check")

    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}") from exc

    formatted = json.dumps(data, indent=args.indent, ensure_ascii=False, sort_keys=args.sort_keys) + "\n"

    if args.check:
        current = source.read_text(encoding="utf-8")
        if current == formatted:
            success("JSON is already formatted.")
            summary((("File", source),))
            return 0
        section("JSON formatting check")
        table(("File", "Status"), ((source, "needs formatting"),))
        summary((("Status", "failed"),))
        return 1

    if args.in_place:
        source.write_text(formatted, encoding="utf-8")
        success("JSON formatted in place.")
        summary((("File", source), ("Indent", args.indent)))
        return 0

    if args.output:
        output = args.output.expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(formatted, encoding="utf-8")
        success("JSON formatted.")
        summary((("Input", source), ("Output", output), ("Indent", args.indent)))
        return 0

    print(formatted, end="")
    return 0
