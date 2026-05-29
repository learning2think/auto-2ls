from __future__ import annotations

import hashlib
from collections import defaultdict
from pathlib import Path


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
        print("No duplicates found.")
        return 0

    deleted = 0
    for paths in duplicate_sets:
        keep, *copies = sorted(paths)
        print(f"\nKeep: {keep}")
        for copy in copies:
            print(f"Duplicate: {copy}")
            if args.delete:
                copy.unlink()
                deleted += 1

    if args.delete:
        print(f"\nDeleted {deleted} duplicate file(s).")
    else:
        print("\nRun with --delete to remove duplicate copies.")
    return 0

