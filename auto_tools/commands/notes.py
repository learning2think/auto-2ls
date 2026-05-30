from __future__ import annotations

from datetime import datetime

from auto_tools.config import get_config
from auto_tools.console import success, summary


def add_note(args) -> int:
    folder = (args.folder or get_config(args).notes_dir).expanduser().resolve()
    folder.mkdir(parents=True, exist_ok=True)

    now = datetime.now()
    note_path = folder / f"{now:%Y-%m-%d}.md"
    line = f"- {now:%H:%M} {' '.join(args.text)}\n"
    with note_path.open("a", encoding="utf-8") as handle:
        handle.write(line)

    success("Note added.")
    summary((("File", note_path), ("Time", f"{now:%H:%M}")))
    return 0
