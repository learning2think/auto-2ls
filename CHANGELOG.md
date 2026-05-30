# Changelog

## 0.3.0

- Added rules-based folder automation in `auto-tools.toml`.
- Added `rules-init`, `rules-list`, and `rules-run`.
- Added dry-run planning, first-match rule behavior, age/name/extension filters, and unique target names.
- Updated `doctor`, `config-show`, docs, smoke checks, and tests for automation rules.

## 0.2.0

- Refactored CLI registration into modular command groups.
- Added TOML configuration discovery with `AUTO_TOOLS_CONFIG`, local config, and user config fallback.
- Added `doctor`, `config-init`, `config-show`, and `config-path`.
- Added config defaults for notes, backups, OCR language, colors, replace-text extensions, and folder profiles.
- Added developer `smoke` and `version` commands.
- Rebuilt README in UTF-8 and added command reference plus roadmap docs.

## 0.1.0

- Added a single CLI entry point with everyday automation commands.
- Added file sorting, batch renaming, empty-folder cleanup, duplicate detection, zip backups, quick notes, timers, and TODO collection.
- Added DOCX text extraction, DOCX search, document collection, and Tesseract-based OCR.
- Added folder space reports and old-file cleanup/move workflows.
- Added file manifests, manifest verification, and folder comparison by SHA-256.
- Added popular everyday commands for file hashes, recent files, bulk text replacement, and JSON formatting/checking.
- Improved command output with shared status labels, summaries, and readable tables.
- Added automatic ANSI colors with `--color` / `--no-color` and expanded CLI help with workflows and examples.
- Added GitHub-ready project metadata and basic quality checks.
