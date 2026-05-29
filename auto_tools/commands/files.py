from __future__ import annotations

import shutil
from pathlib import Path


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

    moved = 0
    for source in files:
        if source.parent.name in CATEGORIES or source.parent.name == "other":
            continue
        target_dir = folder / _category_for(source)
        target = _unique_path(target_dir / source.name)
        print(f"{source} -> {target}")
        if not args.dry_run:
            target_dir.mkdir(exist_ok=True)
            shutil.move(str(source), str(target))
        moved += 1

    print(f"{'Would move' if args.dry_run else 'Moved'} {moved} file(s).")
    return 0


def rename_files(args) -> int:
    folder = _ensure_folder(args.folder)
    files = sorted(path for path in folder.iterdir() if path.is_file())
    if not files:
        print("No files found.")
        return 0

    width = max(3, len(str(args.start + len(files) - 1)))
    planned: list[tuple[Path, Path]] = []
    for index, source in enumerate(files, start=args.start):
        target = _unique_path(folder / f"{args.prefix}_{index:0{width}d}{source.suffix.lower()}")
        planned.append((source, target))

    for source, target in planned:
        print(f"{source.name} -> {target.name}")

    if args.dry_run:
        print(f"Would rename {len(planned)} file(s).")
        return 0

    temp_pairs = []
    for source, target in planned:
        temp = _unique_path(folder / f".renaming_{source.name}")
        source.rename(temp)
        temp_pairs.append((temp, target))
    for temp, target in temp_pairs:
        temp.rename(target)

    print(f"Renamed {len(planned)} file(s).")
    return 0


def clean_empty_folders(args) -> int:
    folder = _ensure_folder(args.folder)
    folders = sorted((path for path in folder.rglob("*") if path.is_dir()), key=lambda item: len(item.parts), reverse=True)
    removed = 0

    for path in folders:
        if any(path.iterdir()):
            continue
        print(f"empty: {path}")
        if not args.dry_run:
            path.rmdir()
        removed += 1

    print(f"{'Would remove' if args.dry_run else 'Removed'} {removed} empty folder(s).")
    return 0

