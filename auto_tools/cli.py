from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .commands import backups, documents, duplicates, files, notes, ocr, text, timer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="auto-tools",
        description="Everyday automation tools for long, boring tasks.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    sort_parser = subparsers.add_parser("sort-files", help="Sort files into folders by type.")
    sort_parser.add_argument("folder", type=Path, help="Folder to organize.")
    sort_parser.add_argument("--dry-run", action="store_true", help="Preview moves without changing files.")
    sort_parser.add_argument("--recursive", action="store_true", help="Also sort files in nested folders.")
    sort_parser.set_defaults(func=files.sort_files)

    rename_parser = subparsers.add_parser("rename", help="Batch rename files with a clean pattern.")
    rename_parser.add_argument("folder", type=Path, help="Folder containing files to rename.")
    rename_parser.add_argument("--prefix", default="file", help="New filename prefix.")
    rename_parser.add_argument("--start", type=int, default=1, help="Starting number.")
    rename_parser.add_argument("--dry-run", action="store_true", help="Preview changes without renaming.")
    rename_parser.set_defaults(func=files.rename_files)

    empty_parser = subparsers.add_parser("clean-empty", help="Delete empty folders.")
    empty_parser.add_argument("folder", type=Path, help="Folder to clean.")
    empty_parser.add_argument("--dry-run", action="store_true", help="Preview deletions without changing files.")
    empty_parser.set_defaults(func=files.clean_empty_folders)

    dup_parser = subparsers.add_parser("find-dupes", help="Find duplicate files by content hash.")
    dup_parser.add_argument("folder", type=Path, help="Folder to scan.")
    dup_parser.add_argument("--recursive", action="store_true", help="Scan nested folders.")
    dup_parser.add_argument("--delete", action="store_true", help="Delete duplicate copies, keeping the first file.")
    dup_parser.set_defaults(func=duplicates.find_duplicates)

    backup_parser = subparsers.add_parser("backup", help="Create a timestamped zip backup.")
    backup_parser.add_argument("source", type=Path, help="File or folder to back up.")
    backup_parser.add_argument("destination", type=Path, help="Folder where backup zip will be written.")
    backup_parser.set_defaults(func=backups.backup)

    note_parser = subparsers.add_parser("note", help="Append a timestamped note to a daily log.")
    note_parser.add_argument("text", nargs="+", help="Note text.")
    note_parser.add_argument("--folder", type=Path, default=Path("notes"), help="Where daily logs are stored.")
    note_parser.set_defaults(func=notes.add_note)

    timer_parser = subparsers.add_parser("timer", help="Run a simple focus timer.")
    timer_parser.add_argument("minutes", type=float, help="Timer length in minutes.")
    timer_parser.add_argument("--message", default="Timer finished.", help="Message printed when finished.")
    timer_parser.set_defaults(func=timer.run_timer)

    todo_parser = subparsers.add_parser("todo", help="Collect TODO lines from text/code files.")
    todo_parser.add_argument("folder", type=Path, help="Folder to scan.")
    todo_parser.add_argument("--recursive", action="store_true", help="Scan nested folders.")
    todo_parser.set_defaults(func=text.collect_todos)

    docx_text_parser = subparsers.add_parser("docx-text", help="Extract plain text from a DOCX file.")
    docx_text_parser.add_argument("file", type=Path, help="DOCX file to read.")
    docx_text_parser.add_argument("--output", type=Path, help="Optional TXT file to write.")
    docx_text_parser.set_defaults(func=documents.extract_docx_text)

    docx_search_parser = subparsers.add_parser("docx-search", help="Search text inside DOCX files.")
    docx_search_parser.add_argument("folder", type=Path, help="Folder with DOCX files.")
    docx_search_parser.add_argument("query", help="Text to search for.")
    docx_search_parser.add_argument("--recursive", action="store_true", help="Scan nested folders.")
    docx_search_parser.set_defaults(func=documents.search_docx)

    docx_collect_parser = subparsers.add_parser("docx-collect", help="Collect DOCX/TXT files into one TXT file.")
    docx_collect_parser.add_argument("output", type=Path, help="Combined TXT file to write.")
    docx_collect_parser.add_argument("inputs", type=Path, nargs="+", help="DOCX/TXT files or folders.")
    docx_collect_parser.add_argument("--recursive", action="store_true", help="Read files from nested folders.")
    docx_collect_parser.set_defaults(func=documents.collect_documents)

    ocr_parser = subparsers.add_parser("ocr", help="Convert a photo or scanned image to text with Tesseract OCR.")
    ocr_parser.add_argument("image", type=Path, help="Image file to recognize.")
    ocr_parser.add_argument("--output", type=Path, help="Optional TXT file to write.")
    ocr_parser.add_argument("--lang", default="rus+eng", help="OCR language, for example rus, eng, or rus+eng.")
    ocr_parser.add_argument("--psm", default="6", help="Tesseract page segmentation mode.")
    ocr_parser.add_argument("--tesseract", type=Path, help="Path to tesseract.exe if it is not in PATH.")
    ocr_parser.set_defaults(func=ocr.image_to_text)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args) or 0)
    except KeyboardInterrupt:
        print("\nCancelled.")
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
