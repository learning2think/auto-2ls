from __future__ import annotations

from datetime import datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from auto_tools.config import get_config
from auto_tools.console import success, summary


def backup(args) -> int:
    source = args.source.expanduser().resolve()
    destination_arg = args.destination or get_config(args).backup_dir
    if destination_arg is None:
        raise ValueError("backup destination is required unless paths.backup_dir is set in config")
    destination = destination_arg.expanduser().resolve()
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

    success("Backup archive created.")
    summary((("Source", source), ("Archive", archive), ("Packed files", count)))
    return 0
