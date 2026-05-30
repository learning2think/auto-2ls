from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from auto_tools.console import bullet_list, success, summary


MANIFEST_VERSION = 1


def _ensure_folder(path: Path) -> Path:
    folder = path.expanduser().resolve()
    if not folder.exists():
        raise FileNotFoundError(f"{folder} does not exist")
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a folder")
    return folder


def _hash_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def _iter_files(folder: Path, recursive: bool) -> list[Path]:
    iterator = folder.rglob("*") if recursive else folder.iterdir()
    return sorted(path for path in iterator if path.is_file())


def _file_entry(folder: Path, path: Path) -> dict[str, Any]:
    stat = path.stat()
    return {
        "path": path.relative_to(folder).as_posix(),
        "size": stat.st_size,
        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
        "sha256": _hash_file(path),
    }


def _build_manifest(folder: Path, recursive: bool) -> dict[str, Any]:
    files = [_file_entry(folder, path) for path in _iter_files(folder, recursive)]
    return {
        "version": MANIFEST_VERSION,
        "created": datetime.now().isoformat(timespec="seconds"),
        "root": str(folder),
        "recursive": recursive,
        "files": files,
    }


def _load_manifest(path: Path) -> dict[str, Any]:
    manifest_path = path.expanduser().resolve()
    if not manifest_path.is_file():
        raise FileNotFoundError(f"{manifest_path} does not exist")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if data.get("version") != MANIFEST_VERSION:
        raise ValueError(f"Unsupported manifest version: {data.get('version')}")
    if not isinstance(data.get("files"), list):
        raise ValueError("Manifest does not contain a files list")
    return data


def _entries_by_path(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    entries: dict[str, dict[str, Any]] = {}
    for entry in data["files"]:
        relative_path = entry.get("path")
        if not isinstance(relative_path, str):
            raise ValueError("Manifest contains a file entry without path")
        entries[relative_path] = entry
    return entries


def create_manifest(args) -> int:
    folder = _ensure_folder(args.folder)
    recursive = not args.no_recursive
    data = _build_manifest(folder, recursive)

    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    success("Manifest written.")
    summary((("Folder", folder), ("Manifest", output), ("Files", len(data["files"]))))
    return 0


def check_manifest(args) -> int:
    data = _load_manifest(args.manifest)
    folder = _ensure_folder(args.folder if args.folder else Path(data["root"]))
    expected = _entries_by_path(data)
    current = _entries_by_path(_build_manifest(folder, bool(data.get("recursive", True))))

    missing = sorted(set(expected) - set(current))
    added = sorted(set(current) - set(expected))
    changed = sorted(
        path
        for path in set(expected) & set(current)
        if expected[path].get("sha256") != current[path].get("sha256")
        or expected[path].get("size") != current[path].get("size")
    )

    _print_diff("Missing", missing)
    _print_diff("Added", added)
    _print_diff("Changed", changed)

    if missing or added or changed:
        summary((("Status", "failed"), ("Missing", len(missing)), ("Added", len(added)), ("Changed", len(changed))))
        return 1

    success("Manifest check passed.")
    summary((("Files", len(expected)),))
    return 0


def _print_diff(title: str, paths: list[str]) -> None:
    bullet_list(title, paths)


def folder_diff(args) -> int:
    left = _ensure_folder(args.left)
    right = _ensure_folder(args.right)
    recursive = not args.no_recursive

    left_entries = _entries_by_path(_build_manifest(left, recursive))
    right_entries = _entries_by_path(_build_manifest(right, recursive))

    only_left = sorted(set(left_entries) - set(right_entries))
    only_right = sorted(set(right_entries) - set(left_entries))
    changed = sorted(
        path
        for path in set(left_entries) & set(right_entries)
        if left_entries[path].get("sha256") != right_entries[path].get("sha256")
        or left_entries[path].get("size") != right_entries[path].get("size")
    )

    _print_diff("Only in left", only_left)
    _print_diff("Only in right", only_right)
    _print_diff("Different content", changed)

    if only_left or only_right or changed:
        summary(
            (
                ("Status", "different"),
                ("Only in left", len(only_left)),
                ("Only in right", len(only_right)),
                ("Changed", len(changed)),
            )
        )
        return 1

    success("Folders match.")
    summary((("Files", len(left_entries)),))
    return 0
