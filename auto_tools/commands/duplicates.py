from __future__ import annotations

import hashlib
from collections import defaultdict
from pathlib import Path

from auto_tools.console import empty, section, summary, table


def _hash_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(args) -> int:
    folder = args.folder.expanduser().resolve()
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a folder")

    iterator = folder.rglob("*") if args.recursive else folder.iterdir()
    size_groups: dict[int, list[Path]] = defaultdict(list)
    for path in iterator:
        if path.is_file():
            size_groups[path.stat().st_size].append(path)

    hash_groups: dict[str, list[Path]] = defaultdict(list)
    for same_size in size_groups.values():
        if len(same_size) < 2:
            continue
        for path in same_size:
            hash_groups[_hash_file(path)].append(path)

    duplicate_sets = [paths for paths in hash_groups.values() if len(paths) > 1]
    if not duplicate_sets:
        empty("No duplicates found.")
        return 0

    deleted = 0
    rows = []
    for paths in duplicate_sets:
        keep, *copies = sorted(paths)
        for copy in copies:
            rows.append((keep, copy))
            if args.delete:
                copy.unlink()
                deleted += 1

    section("Duplicate files" if not args.delete else "Deleted duplicate files")
    table(("Keep", "Duplicate"), rows)
    if args.delete:
        summary((("Mode", "delete"), ("Deleted", deleted), ("Duplicate sets", len(duplicate_sets))))
    else:
        summary((("Mode", "report"), ("Duplicate copies", len(rows)), ("Next step", "rerun with --delete to remove copies")))
    return 0
