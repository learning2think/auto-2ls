from __future__ import annotations

import shutil
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from auto_tools.console import empty, section, success, summary, table


@dataclass(frozen=True)
class FileInfo:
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


def _scan_files(folder: Path) -> list[FileInfo]:
    files: list[FileInfo] = []
    for path in folder.rglob("*"):
        if not path.is_file():
            continue
        try:
            stat = path.stat()
        except OSError:
            continue
        files.append(FileInfo(path=path, size=stat.st_size, modified=stat.st_mtime))
    return files


def _render_report(folder: Path, files: list[FileInfo], top: int) -> str:
    total_size = sum(item.size for item in files)
    extensions: Counter[str] = Counter()
    extension_sizes: defaultdict[str, int] = defaultdict(int)
    folder_sizes: defaultdict[Path, int] = defaultdict(int)

    for item in files:
        extension = item.path.suffix.lower() or "[no extension]"
        extensions[extension] += 1
        extension_sizes[extension] += item.size
        try:
            first_part = item.path.relative_to(folder).parts[0]
        except ValueError:
            first_part = item.path.name
        folder_sizes[folder / first_part] += item.size

    lines = [
        f"# Folder report: {folder}",
        "",
        f"- Generated: {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"- Files: {len(files)}",
        f"- Total size: {_format_size(total_size)}",
        "",
        "## Largest files",
        "",
    ]

    largest_files = sorted(files, key=lambda item: item.size, reverse=True)[:top]
    if largest_files:
        for item in largest_files:
            modified = datetime.fromtimestamp(item.modified).strftime("%Y-%m-%d %H:%M")
            lines.append(f"- {_format_size(item.size)} | {modified} | {item.path}")
    else:
        lines.append("- No files found.")

    lines.extend(["", "## Largest top-level folders/files", ""])
    for path, size in sorted(folder_sizes.items(), key=lambda pair: pair[1], reverse=True)[:top]:
        lines.append(f"- {_format_size(size)} | {path}")

    lines.extend(["", "## Extensions", ""])
    for extension, count in extensions.most_common(top):
        lines.append(f"- {extension}: {count} file(s), {_format_size(extension_sizes[extension])}")

    return "\n".join(lines) + "\n"


def folder_report(args) -> int:
    folder = _ensure_folder(args.folder)
    top = max(1, args.top)
    files = _scan_files(folder)
    report = _render_report(folder, files, top)

    if args.output:
        output = args.output.expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report, encoding="utf-8")
        success("Folder report written.")
        summary((("Folder", folder), ("Output", output), ("Files", len(files))))
    else:
        print(report, end="")
    return 0


def _normalize_extensions(raw_extensions: list[str] | None) -> set[str] | None:
    if not raw_extensions:
        return None
    extensions = set()
    for extension in raw_extensions:
        extension = extension.lower()
        extensions.add(extension if extension.startswith(".") else f".{extension}")
    return extensions


def _unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    counter = 2
    while True:
        candidate = path.with_name(f"{path.stem}_{counter}{path.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def old_files(args) -> int:
    folder = _ensure_folder(args.folder)
    if args.days < 0:
        raise ValueError("--days must be zero or greater")
    if args.delete and args.move_to:
        raise ValueError("Use either --delete or --move-to, not both")

    cutoff = time.time() - (args.days * 24 * 60 * 60)
    extensions = _normalize_extensions(args.extensions)
    iterator = folder.rglob("*") if args.recursive else folder.iterdir()
    matches: list[FileInfo] = []
    for path in iterator:
        if not path.is_file():
            continue
        if extensions and path.suffix.lower() not in extensions:
            continue
        stat = path.stat()
        if stat.st_mtime <= cutoff:
            matches.append(FileInfo(path=path, size=stat.st_size, modified=stat.st_mtime))

    if not matches:
        empty("No matching old files found.")
        return 0

    action = "Would list"
    if args.delete:
        action = "Would delete" if args.dry_run else "Deleted"
    elif args.move_to:
        action = "Would move" if args.dry_run else "Moved"

    moved_or_deleted = 0
    move_to = args.move_to.expanduser().resolve() if args.move_to else None
    if move_to and not args.dry_run:
        move_to.mkdir(parents=True, exist_ok=True)

    sorted_matches = sorted(matches, key=lambda info: info.modified)
    section("Old files" if not args.delete and not args.move_to else action)
    table(
        ("Size", "Modified", "Path"),
        (
            (_format_size(item.size), datetime.fromtimestamp(item.modified).strftime("%Y-%m-%d %H:%M"), item.path)
            for item in sorted_matches
        ),
    )

    for item in sorted_matches:
        if args.dry_run:
            continue
        if args.delete:
            item.path.unlink()
            moved_or_deleted += 1
        elif move_to:
            target = _unique_path(move_to / item.path.name)
            shutil.move(str(item.path), str(target))
            moved_or_deleted += 1

    total_size = sum(item.size for item in matches)
    if args.delete or args.move_to:
        summary(
            (
                ("Mode", "dry run" if args.dry_run else "apply"),
                ("Action", action.lower()),
                ("Files", len(matches) if args.dry_run else moved_or_deleted),
                ("Total size", _format_size(total_size)),
            )
        )
    else:
        summary((("Files", len(matches)), ("Total size", _format_size(total_size))))
    return 0
