from __future__ import annotations

from datetime import datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def backup(args) -> int:
    source = args.source.expanduser().resolve()
    destination = args.destination.expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(f"{source} does not exist")

    destination.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive = destination / f"{source.stem}_{timestamp}.zip"

    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as zip_file:
        if source.is_file():
            zip_file.write(source, arcname=source.name)
            count = 1
        else:
            files = [path for path in source.rglob("*") if path.is_file()]
            for path in files:
                zip_file.write(path, arcname=path.relative_to(source.parent))
            count = len(files)

    print(f"Created {archive}")
    print(f"Packed {count} file(s).")
    return 0

