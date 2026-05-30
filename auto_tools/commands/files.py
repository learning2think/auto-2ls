from __future__ import annotations

import shutil
from pathlib import Path

from auto_tools.console import empty, section, summary, table


CATEGORIES = {
    "images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".heic"},
    "documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".md"},
    "spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "presentations": {".ppt", ".pptx", ".odp"},
    "archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "audio": {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg"},
    "video": {".mp4", ".mov", ".avi", ".mkv", ".webm"},
    "code": {".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".yaml", ".yml", ".ps1"},
}


def _ensure_folder(path: Path) -> Path:
    path = path.expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"{path} does not exist")
    if not path.is_dir():
        raise NotADirectoryError(f"{path} is not a folder")
    return path


def _category_for(path: Path) -> str:
    suffix = path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if suffix in extensions:
            return category
    return "other"


def _unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    counter = 2
    while True:
        candidate = path.with_name(f"{stem}_{counter}{suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def sort_files(args) -> int:
    folder = _ensure_folder(args.folder)
    iterator = folder.rglob("*") if args.recursive else folder.iterdir()
    files = [path for path in iterator if path.is_file()]

    planned: list[tuple[Path, str, Path]] = []
    for source in files:
        if source.parent.name in CATEGORIES or source.parent.name == "other":
            continue
        target_dir = folder / _category_for(source)
        target = _unique_path(target_dir / source.name)
        planned.append((source, target_dir.name, target))

    if planned:
        section("File sorting plan" if args.dry_run else "File sorting")
        table(("Source", "Category", "Target"), planned)
    else:
        empty("No files to sort.")

    for source, _, target in planned:
        if not args.dry_run:
            target_dir = target.parent
            target_dir.mkdir(exist_ok=True)
            shutil.move(str(source), str(target))

    summary((("Mode", "dry run" if args.dry_run else "apply"), ("Files", len(planned))))
    return 0


def rename_files(args) -> int:
    folder = _ensure_folder(args.folder)
    files = sorted(path for path in folder.iterdir() if path.is_file())
    if not files:
        empty("No files found.")
        return 0

    width = max(3, len(str(args.start + len(files) - 1)))
    planned: list[tuple[Path, Path]] = []
    for index, source in enumerate(files, start=args.start):
        target = _unique_path(folder / f"{args.prefix}_{index:0{width}d}{source.suffix.lower()}")
        planned.append((source, target))

    section("Rename plan" if args.dry_run else "Renaming files")
    table(("Current name", "New name"), ((source.name, target.name) for source, target in planned))

    if args.dry_run:
        summary((("Mode", "dry run"), ("Files", len(planned))))
        return 0

    temp_pairs = []
    for source, target in planned:
        temp = _unique_path(folder / f".renaming_{source.name}")
        source.rename(temp)
        temp_pairs.append((temp, target))
    for temp, target in temp_pairs:
        temp.rename(target)

    summary((("Mode", "apply"), ("Renamed", len(planned))))
    return 0


def clean_empty_folders(args) -> int:
    folder = _ensure_folder(args.folder)
    folders = sorted((path for path in folder.rglob("*") if path.is_dir()), key=lambda item: len(item.parts), reverse=True)

    removed_paths: list[Path] = []
    removed = 0
    for path in folders:
        if any(path.iterdir()):
            continue
        removed_paths.append(path)
        if not args.dry_run:
            path.rmdir()
        removed += 1

    if removed_paths:
        section("Empty folders" if args.dry_run else "Removing empty folders")
        table(("Folder",), ((path,) for path in removed_paths))
    else:
        empty("No empty folders found.")

    summary((("Mode", "dry run" if args.dry_run else "apply"), ("Folders", removed)))
    return 0
