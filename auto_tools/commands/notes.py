from __future__ import annotations

from datetime import datetime


def add_note(args) -> int:
    folder = args.folder.expanduser().resolve()
    folder.mkdir(parents=True, exist_ok=True)

    now = datetime.now()
    note_path = folder / f"{now:%Y-%m-%d}.md"
    line = f"- {now:%H:%M} {' '.join(args.text)}\n"
    with note_path.open("a", encoding="utf-8") as handle:
        handle.write(line)

    print(f"Added note to {note_path}")
    return 0

