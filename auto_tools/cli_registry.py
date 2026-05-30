from __future__ import annotations

import argparse
import textwrap
from pathlib import Path

from . import __version__
from .commands import backups, documents, duplicates, everyday, files, inspector, manifest, notes, ocr, rules, system, text, timer


class HelpFormatter(argparse.ArgumentDefaultsHelpFormatter, argparse.RawDescriptionHelpFormatter):
    pass


def _text(value: str) -> str:
    return textwrap.dedent(value).strip()


MAIN_DESCRIPTION = _text(
    """
    Daily Auto Tools is a small toolbox for boring everyday automation:
    files, backups, DOCX text, OCR, cleanup, manifests, config, and folder checks.
    """
)


MAIN_EPILOG = _text(
    """
    Common workflows:
      Check the environment:
        auto-tools doctor
        auto-tools config-show

      Clean Downloads safely:
        auto-tools sort-files "C:\\Users\\acer\\Downloads" --dry-run
        auto-tools old-files "C:\\Users\\acer\\Downloads" --days 30 --recursive --dry-run

      Work with documents:
        auto-tools docx-text "C:\\Docs\\contract.docx" --output "C:\\Docs\\contract.txt"
        auto-tools ocr "C:\\Scans\\page.jpg" --output "C:\\Scans\\page.txt"

      Check backups:
        auto-tools backup "C:\\Work\\project" "D:\\Backups"
        auto-tools manifest-create "C:\\Work\\project" "D:\\Backups\\project.json"
        auto-tools manifest-check "D:\\Backups\\project.json" --folder "C:\\Work\\project"

    Output:
      Status labels are colored automatically in interactive terminals.
      Use --no-color or set NO_COLOR=1 to disable colors.
      Use --color always when you explicitly want ANSI colors.

    More help:
      auto-tools <command> --help
    """
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="auto-tools",
        description=MAIN_DESCRIPTION,
        epilog=MAIN_EPILOG,
        formatter_class=HelpFormatter,
    )
    parser.add_argument(
        "--color",
        choices=("auto", "always", "never"),
        default=argparse.SUPPRESS,
        help="Control ANSI colors in command output.",
    )
    parser.add_argument(
        "--no-color",
        action="store_const",
        const="never",
        default=argparse.SUPPRESS,
        dest="color",
        help="Disable ANSI colors.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True, metavar="command")
    register_commands(subparsers)
    return parser


def register_commands(subparsers: argparse._SubParsersAction) -> None:
    register_system_commands(subparsers)
    register_rules_commands(subparsers)
    register_file_commands(subparsers)
    register_document_commands(subparsers)
    register_maintenance_commands(subparsers)
    register_everyday_commands(subparsers)


def register_system_commands(subparsers: argparse._SubParsersAction) -> None:
    doctor_parser = subparsers.add_parser(
        "doctor",
        help="Check local environment and optional tools.",
        description="Check Python, PATH, terminal encoding, Git, GitHub CLI, and Tesseract availability.",
        epilog="Example:\n  auto-tools doctor",
        formatter_class=HelpFormatter,
    )
    doctor_parser.set_defaults(func=system.doctor)

    config_show_parser = subparsers.add_parser(
        "config-show",
        help="Show resolved configuration.",
        description="Print the active config path, defaults, and configured profiles.",
        epilog="Example:\n  auto-tools config-show",
        formatter_class=HelpFormatter,
    )
    config_show_parser.set_defaults(func=system.config_show)

    config_path_parser = subparsers.add_parser(
        "config-path",
        help="Show configuration file locations.",
        description="Show the active config file if found and the default user config path.",
        epilog="Example:\n  auto-tools config-path",
        formatter_class=HelpFormatter,
    )
    config_path_parser.set_defaults(func=system.config_path)

    config_init_parser = subparsers.add_parser(
        "config-init",
        help="Create a default auto-tools.toml config.",
        description="Create a starter config file. Use --dry-run to preview without writing.",
        epilog="Examples:\n  auto-tools config-init --dry-run\n  auto-tools config-init --output .\\auto-tools.toml",
        formatter_class=HelpFormatter,
    )
    config_init_parser.add_argument("--output", type=Path, help="Config path to write.")
    config_init_parser.add_argument("--force", action="store_true", help="Overwrite an existing config file.")
    config_init_parser.add_argument("--dry-run", action="store_true", help="Preview without writing.")
    config_init_parser.set_defaults(func=system.config_init)


def register_rules_commands(subparsers: argparse._SubParsersAction) -> None:
    rules_init_parser = subparsers.add_parser(
        "rules-init",
        help="Create or preview an automation rules example.",
        description="Write an example automation section for auto-tools.toml. Use --dry-run to preview safely.",
        epilog="Examples:\n  auto-tools rules-init --dry-run\n  auto-tools rules-init --output .\\auto-tools.toml",
        formatter_class=HelpFormatter,
    )
    rules_init_parser.add_argument("--output", type=Path, help="Path to write the automation example.")
    rules_init_parser.add_argument("--force", action="store_true", help="Overwrite an existing file.")
    rules_init_parser.add_argument("--dry-run", action="store_true", help="Preview without writing.")
    rules_init_parser.set_defaults(func=rules.rules_init)

    rules_list_parser = subparsers.add_parser(
        "rules-list",
        help="List configured automation rules.",
        description="Show all automation groups or one selected group from the active config.",
        epilog="Examples:\n  auto-tools rules-list\n  auto-tools rules-list downloads",
        formatter_class=HelpFormatter,
    )
    rules_list_parser.add_argument("group", nargs="?", help="Optional automation group name.")
    rules_list_parser.set_defaults(func=rules.rules_list)

    rules_run_parser = subparsers.add_parser(
        "rules-run",
        help="Run automation rules for a folder group.",
        description="Apply configured rules manually. Use --dry-run first to preview moves.",
        epilog='Examples:\n  auto-tools rules-run downloads --dry-run\n  auto-tools rules-run downloads --limit 20',
        formatter_class=HelpFormatter,
    )
    rules_run_parser.add_argument("group", help="Automation group name, for example downloads.")
    rules_run_parser.add_argument("--dry-run", action="store_true", help="Preview moves without changing files.")
    rules_run_parser.add_argument("--limit", type=int, help="Maximum number of matching files to process.")
    rules_run_parser.set_defaults(func=rules.rules_run)


def register_file_commands(subparsers: argparse._SubParsersAction) -> None:
    sort_parser = subparsers.add_parser(
        "sort-files",
        help="Sort files into folders by type.",
        description="Sort files into category folders such as images, documents, archives, video, audio, code, and other.",
        epilog='Examples:\n  auto-tools sort-files "C:\\Users\\acer\\Downloads" --dry-run\n  auto-tools sort-files "C:\\Users\\acer\\Downloads" --recursive',
        formatter_class=HelpFormatter,
    )
    sort_parser.add_argument("folder", type=Path, help="Folder to organize.")
    sort_parser.add_argument("--dry-run", action="store_true", help="Preview moves without changing files.")
    sort_parser.add_argument("--recursive", action="store_true", help="Also sort files in nested folders.")
    sort_parser.set_defaults(func=files.sort_files)

    rename_parser = subparsers.add_parser(
        "rename",
        help="Batch rename files with a clean pattern.",
        description="Rename every file in a folder to a numbered pattern while keeping file extensions.",
        epilog='Examples:\n  auto-tools rename "C:\\Temp\\photos" --prefix vacation --dry-run\n  auto-tools rename "C:\\Temp\\photos" --prefix vacation --start 10',
        formatter_class=HelpFormatter,
    )
    rename_parser.add_argument("folder", type=Path, help="Folder containing files to rename.")
    rename_parser.add_argument("--prefix", default="file", help="New filename prefix.")
    rename_parser.add_argument("--start", type=int, default=1, help="Starting number.")
    rename_parser.add_argument("--dry-run", action="store_true", help="Preview changes without renaming.")
    rename_parser.set_defaults(func=files.rename_files)

    empty_parser = subparsers.add_parser(
        "clean-empty",
        help="Delete empty folders.",
        description="Remove empty folders from deepest to highest level. Use --dry-run to preview first.",
        epilog='Examples:\n  auto-tools clean-empty "C:\\Temp" --dry-run\n  auto-tools clean-empty "C:\\Temp"',
        formatter_class=HelpFormatter,
    )
    empty_parser.add_argument("folder", type=Path, help="Folder to clean.")
    empty_parser.add_argument("--dry-run", action="store_true", help="Preview deletions without changing files.")
    empty_parser.set_defaults(func=files.clean_empty_folders)

    dup_parser = subparsers.add_parser(
        "find-dupes",
        help="Find duplicate files by content hash.",
        description="Find exact duplicate files using file size and SHA-256 hashes. Keeps the first sorted path when deleting.",
        epilog='Examples:\n  auto-tools find-dupes "C:\\Users\\acer\\Downloads" --recursive\n  auto-tools find-dupes "C:\\Users\\acer\\Downloads" --recursive --delete',
        formatter_class=HelpFormatter,
    )
    dup_parser.add_argument("folder", type=Path, help="Folder to scan.")
    dup_parser.add_argument("--recursive", action="store_true", help="Scan nested folders.")
    dup_parser.add_argument("--delete", action="store_true", help="Delete duplicate copies, keeping the first file.")
    dup_parser.set_defaults(func=duplicates.find_duplicates)

    backup_parser = subparsers.add_parser(
        "backup",
        help="Create a timestamped zip backup.",
        description="Create a ZIP archive with a timestamped filename in the destination folder. Destination may come from config.",
        epilog='Examples:\n  auto-tools backup "C:\\Work\\project" "D:\\Backups"\n  auto-tools backup "C:\\Work\\project"',
        formatter_class=HelpFormatter,
    )
    backup_parser.add_argument("source", type=Path, help="File or folder to back up.")
    backup_parser.add_argument("destination", type=Path, nargs="?", help="Folder where backup zip will be written.")
    backup_parser.set_defaults(func=backups.backup)

    old_parser = subparsers.add_parser(
        "old-files",
        help="Find, move, or delete files older than N days.",
        description="Find files older than a chosen number of days. Preview first, then move or delete explicitly.",
        epilog='Examples:\n  auto-tools old-files "C:\\Users\\acer\\Downloads" --days 30 --recursive --dry-run\n  auto-tools old-files "C:\\Temp" --days 14 --extensions .tmp .log --delete --dry-run',
        formatter_class=HelpFormatter,
    )
    old_parser.add_argument("folder", type=Path, help="Folder to scan.")
    old_parser.add_argument("--days", type=int, required=True, help="Minimum age in days.")
    old_parser.add_argument("--recursive", action="store_true", help="Scan nested folders.")
    old_parser.add_argument("--extensions", nargs="+", help="Only include these extensions, for example .zip .tmp.")
    old_parser.add_argument("--move-to", type=Path, help="Move old files to this folder.")
    old_parser.add_argument("--delete", action="store_true", help="Delete matching files.")
    old_parser.add_argument("--dry-run", action="store_true", help="Preview changes without moving or deleting files.")
    old_parser.set_defaults(func=inspector.old_files)


def register_document_commands(subparsers: argparse._SubParsersAction) -> None:
    docx_text_parser = subparsers.add_parser(
        "docx-text",
        help="Extract plain text from a DOCX file.",
        description="Extract plain text from a DOCX file without Microsoft Word or external Python packages.",
        epilog='Examples:\n  auto-tools docx-text "C:\\Docs\\contract.docx"\n  auto-tools docx-text "C:\\Docs\\contract.docx" --output "C:\\Docs\\contract.txt"',
        formatter_class=HelpFormatter,
    )
    docx_text_parser.add_argument("file", type=Path, help="DOCX file to read.")
    docx_text_parser.add_argument("--output", type=Path, help="Optional TXT file to write.")
    docx_text_parser.set_defaults(func=documents.extract_docx_text)

    docx_search_parser = subparsers.add_parser(
        "docx-search",
        help="Search text inside DOCX files.",
        description="Search a phrase inside DOCX files and show file, line number, and matching text.",
        epilog='Example:\n  auto-tools docx-search "C:\\Docs" "invoice" --recursive',
        formatter_class=HelpFormatter,
    )
    docx_search_parser.add_argument("folder", type=Path, help="Folder with DOCX files.")
    docx_search_parser.add_argument("query", help="Text to search for.")
    docx_search_parser.add_argument("--recursive", action="store_true", help="Scan nested folders.")
    docx_search_parser.set_defaults(func=documents.search_docx)

    docx_collect_parser = subparsers.add_parser(
        "docx-collect",
        help="Collect DOCX/TXT files into one TXT file.",
        description="Combine DOCX, TXT, and MD files into one UTF-8 text file with section separators.",
        epilog='Example:\n  auto-tools docx-collect "C:\\Docs\\all.txt" "C:\\Docs" --recursive',
        formatter_class=HelpFormatter,
    )
    docx_collect_parser.add_argument("output", type=Path, help="Combined TXT file to write.")
    docx_collect_parser.add_argument("inputs", type=Path, nargs="+", help="DOCX/TXT files or folders.")
    docx_collect_parser.add_argument("--recursive", action="store_true", help="Read files from nested folders.")
    docx_collect_parser.set_defaults(func=documents.collect_documents)

    ocr_parser = subparsers.add_parser(
        "ocr",
        help="Convert a photo or scanned image to text with Tesseract OCR.",
        description="Recognize text in an image through Tesseract OCR. Install Tesseract separately if needed.",
        epilog='Examples:\n  auto-tools ocr "C:\\Scans\\page.jpg" --output "C:\\Scans\\page.txt"\n  auto-tools ocr "C:\\Scans\\page.jpg" --lang rus+eng --psm 6',
        formatter_class=HelpFormatter,
    )
    ocr_parser.add_argument("image", type=Path, help="Image file to recognize.")
    ocr_parser.add_argument("--output", type=Path, help="Optional TXT file to write.")
    ocr_parser.add_argument("--lang", help="OCR language, for example rus, eng, or rus+eng. Defaults to config.")
    ocr_parser.add_argument("--psm", default="6", help="Tesseract page segmentation mode.")
    ocr_parser.add_argument("--tesseract", type=Path, help="Path to tesseract.exe if it is not in PATH.")
    ocr_parser.set_defaults(func=ocr.image_to_text)


def register_maintenance_commands(subparsers: argparse._SubParsersAction) -> None:
    todo_parser = subparsers.add_parser(
        "todo",
        help="Collect TODO lines from text/code files.",
        description="Scan common text/code files and list TODO/FIXME lines in a readable table.",
        epilog='Example:\n  auto-tools todo "." --recursive',
        formatter_class=HelpFormatter,
    )
    todo_parser.add_argument("folder", type=Path, help="Folder to scan.")
    todo_parser.add_argument("--recursive", action="store_true", help="Scan nested folders.")
    todo_parser.set_defaults(func=text.collect_todos)

    note_parser = subparsers.add_parser(
        "note",
        help="Append a timestamped note to a daily log.",
        description="Append a quick timestamped note to notes/YYYY-MM-DD.md or another configured folder.",
        epilog='Examples:\n  auto-tools note Bought domain, configure DNS tomorrow\n  auto-tools note Call supplier --folder "C:\\Notes"',
        formatter_class=HelpFormatter,
    )
    note_parser.add_argument("text", nargs="+", help="Note text.")
    note_parser.add_argument("--folder", type=Path, help="Where daily logs are stored. Defaults to config.")
    note_parser.set_defaults(func=notes.add_note)

    timer_parser = subparsers.add_parser(
        "timer",
        help="Run a simple focus timer.",
        description="Run a simple countdown timer for focus sessions, breaks, or reminders.",
        epilog='Example:\n  auto-tools timer 25 --message "Take a break"',
        formatter_class=HelpFormatter,
    )
    timer_parser.add_argument("minutes", type=float, help="Timer length in minutes.")
    timer_parser.add_argument("--message", default="Timer finished.", help="Message printed when finished.")
    timer_parser.set_defaults(func=timer.run_timer)

    report_parser = subparsers.add_parser(
        "folder-report",
        help="Show what takes space in a folder.",
        description="Analyze a folder and report total size, largest files, largest top-level folders, and extension stats.",
        epilog='Examples:\n  auto-tools folder-report "C:\\Users\\acer\\Downloads"\n  auto-tools folder-report "C:\\Users\\acer\\Downloads" --top 20 --output "C:\\Temp\\downloads.md"',
        formatter_class=HelpFormatter,
    )
    report_parser.add_argument("folder", type=Path, help="Folder to analyze.")
    report_parser.add_argument("--top", type=int, default=10, help="Number of largest files/folders to show.")
    report_parser.add_argument("--output", type=Path, help="Optional Markdown report file to write.")
    report_parser.set_defaults(func=inspector.folder_report)

    manifest_create_parser = subparsers.add_parser(
        "manifest-create",
        help="Create a JSON manifest with file hashes.",
        description="Create a JSON manifest with relative paths, sizes, modified times, and SHA-256 hashes.",
        epilog='Example:\n  auto-tools manifest-create "C:\\Work\\project" "D:\\Backups\\project-manifest.json"',
        formatter_class=HelpFormatter,
    )
    manifest_create_parser.add_argument("folder", type=Path, help="Folder to scan.")
    manifest_create_parser.add_argument("output", type=Path, help="Manifest JSON file to write.")
    manifest_create_parser.add_argument("--no-recursive", action="store_true", help="Only include files directly in the folder.")
    manifest_create_parser.set_defaults(func=manifest.create_manifest)

    manifest_check_parser = subparsers.add_parser(
        "manifest-check",
        help="Check a folder against a manifest.",
        description="Verify a folder against a previously created manifest and report missing, added, and changed files.",
        epilog='Example:\n  auto-tools manifest-check "D:\\Backups\\project-manifest.json" --folder "C:\\Work\\project"',
        formatter_class=HelpFormatter,
    )
    manifest_check_parser.add_argument("manifest", type=Path, help="Manifest JSON file.")
    manifest_check_parser.add_argument("--folder", type=Path, help="Folder to check. Defaults to the folder stored in manifest.")
    manifest_check_parser.set_defaults(func=manifest.check_manifest)

    folder_diff_parser = subparsers.add_parser(
        "folder-diff",
        help="Compare two folders by relative file paths and content hashes.",
        description="Compare two folders using relative paths and SHA-256 content hashes.",
        epilog='Example:\n  auto-tools folder-diff "C:\\Work\\project" "D:\\Backup\\project"',
        formatter_class=HelpFormatter,
    )
    folder_diff_parser.add_argument("left", type=Path, help="First folder.")
    folder_diff_parser.add_argument("right", type=Path, help="Second folder.")
    folder_diff_parser.add_argument("--no-recursive", action="store_true", help="Only compare files directly in both folders.")
    folder_diff_parser.set_defaults(func=manifest.folder_diff)


def register_everyday_commands(subparsers: argparse._SubParsersAction) -> None:
    hash_parser = subparsers.add_parser(
        "hash-file",
        help="Calculate file hashes.",
        description="Calculate content hashes for one or more files. Useful before uploads, downloads, and backups.",
        epilog='Examples:\n  auto-tools hash-file "C:\\Downloads\\setup.exe"\n  auto-tools hash-file "C:\\Downloads\\a.zip" "C:\\Downloads\\b.zip" --algorithm sha1',
        formatter_class=HelpFormatter,
    )
    hash_parser.add_argument("files", type=Path, nargs="+", help="File(s) to hash.")
    hash_parser.add_argument("--algorithm", choices=("sha256", "sha1", "md5"), default="sha256", help="Hash algorithm to use.")
    hash_parser.set_defaults(func=everyday.hash_file)

    recent_parser = subparsers.add_parser(
        "recent-files",
        help="Show recently modified files.",
        description="List recently modified files with timestamps and sizes. Handy for finding what changed today.",
        epilog='Examples:\n  auto-tools recent-files "C:\\Work" --days 1 --recursive\n  auto-tools recent-files "C:\\Work" --days 7 --extensions .py .md --top 30',
        formatter_class=HelpFormatter,
    )
    recent_parser.add_argument("folder", type=Path, help="Folder to scan.")
    recent_parser.add_argument("--days", type=int, default=7, help="Look back this many days.")
    recent_parser.add_argument("--top", type=int, default=20, help="Maximum number of files to show.")
    recent_parser.add_argument("--recursive", action="store_true", help="Scan nested folders.")
    recent_parser.add_argument("--extensions", nargs="+", help="Only include these extensions, for example .py .md.")
    recent_parser.set_defaults(func=everyday.recent_files)

    replace_parser = subparsers.add_parser(
        "replace-text",
        help="Replace text across many files.",
        description="Find and replace literal text in common text/code files. Use --dry-run before applying changes.",
        epilog='Examples:\n  auto-tools replace-text "C:\\Work\\project" old-name new-name --recursive --dry-run\n  auto-tools replace-text "C:\\Work\\project" old-name new-name --recursive --extensions .py .md',
        formatter_class=HelpFormatter,
    )
    replace_parser.add_argument("folder", type=Path, help="Folder to scan.")
    replace_parser.add_argument("find", help="Literal text to find.")
    replace_parser.add_argument("replace", help="Replacement text.")
    replace_parser.add_argument("--recursive", action="store_true", help="Scan nested folders.")
    replace_parser.add_argument("--extensions", nargs="+", help="Only include these extensions, for example .py .md.")
    replace_parser.add_argument("--dry-run", action="store_true", help="Preview replacements without changing files.")
    replace_parser.set_defaults(func=everyday.replace_text)

    json_parser = subparsers.add_parser(
        "json-format",
        help="Format or validate a JSON file.",
        description="Validate and pretty-print JSON. Print to stdout, write to another file, update in place, or check formatting.",
        epilog='Examples:\n  auto-tools json-format "C:\\Data\\input.json" --output "C:\\Data\\pretty.json"\n  auto-tools json-format "C:\\Data\\input.json" --in-place\n  auto-tools json-format "C:\\Data\\input.json" --check',
        formatter_class=HelpFormatter,
    )
    json_parser.add_argument("file", type=Path, help="JSON file to read.")
    json_parser.add_argument("--output", type=Path, help="Optional output JSON file.")
    json_parser.add_argument("--in-place", action="store_true", help="Rewrite the input file with formatted JSON.")
    json_parser.add_argument("--check", action="store_true", help="Return a non-zero code if the file is not formatted.")
    json_parser.add_argument("--indent", type=int, default=2, help="Indent size.")
    json_parser.add_argument("--sort-keys", action="store_true", help="Sort object keys.")
    json_parser.set_defaults(func=everyday.json_format)
