from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


CONFIG_NAME = "auto-tools.toml"
ENV_CONFIG = "AUTO_TOOLS_CONFIG"


DEFAULT_REPLACE_EXTENSIONS = [
    ".bat",
    ".css",
    ".html",
    ".ini",
    ".js",
    ".json",
    ".md",
    ".ps1",
    ".py",
    ".toml",
    ".ts",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
]


@dataclass(frozen=True)
class AutomationRule:
    name: str
    action: str
    target: Path
    extensions: list[str] = field(default_factory=list)
    name_contains: str | None = None
    older_than_days: int | None = None


@dataclass(frozen=True)
class AutomationGroup:
    name: str
    source: Path
    recursive: bool = False
    rules: list[AutomationRule] = field(default_factory=list)


@dataclass(frozen=True)
class AutoToolsConfig:
    path: Path | None = None
    notes_dir: Path = Path("notes")
    backup_dir: Path | None = None
    ocr_lang: str = "rus+eng"
    color: str = "auto"
    replace_extensions: list[str] = field(default_factory=lambda: list(DEFAULT_REPLACE_EXTENSIONS))
    profiles: dict[str, Path] = field(default_factory=dict)
    automation: dict[str, AutomationGroup] = field(default_factory=dict)


def candidate_paths(cwd: Path | None = None, home: Path | None = None) -> list[Path]:
    cwd = (cwd or Path.cwd()).resolve()
    home = (home or Path.home()).resolve()
    paths: list[Path] = []
    if os.environ.get(ENV_CONFIG):
        paths.append(Path(os.environ[ENV_CONFIG]).expanduser().resolve())
    paths.append(cwd / CONFIG_NAME)
    paths.append(home / CONFIG_NAME)
    return paths


def default_config_path() -> Path:
    return Path.home() / CONFIG_NAME


def load_config(cwd: Path | None = None, home: Path | None = None) -> AutoToolsConfig:
    for path in candidate_paths(cwd=cwd, home=home):
        if path.is_file():
            return parse_config(path)
    return AutoToolsConfig()


def parse_config(path: Path) -> AutoToolsConfig:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    base = path.parent

    paths = data.get("paths", {})
    ocr = data.get("ocr", {})
    output = data.get("output", {})
    replace_text = data.get("replace_text", {})
    profiles = data.get("profiles", {})
    automation = data.get("automation", {})

    notes_dir = _path_value(paths.get("notes_dir"), base, Path("notes"))
    backup_dir = _optional_path(paths.get("backup_dir"), base)
    color = str(output.get("color", "auto"))
    if color not in {"auto", "always", "never"}:
        raise ValueError("output.color must be auto, always, or never")

    replace_extensions = replace_text.get("extensions", DEFAULT_REPLACE_EXTENSIONS)
    if not isinstance(replace_extensions, list) or not all(isinstance(item, str) for item in replace_extensions):
        raise ValueError("replace_text.extensions must be a list of strings")

    parsed_profiles: dict[str, Path] = {}
    if not isinstance(profiles, dict):
        raise ValueError("profiles must be a table")
    for name, value in profiles.items():
        if not isinstance(value, str):
            raise ValueError(f"profile {name!r} must be a path string")
        parsed_profiles[str(name)] = _path_value(value, base, Path(value))

    parsed_automation = _parse_automation(automation, base)

    return AutoToolsConfig(
        path=path,
        notes_dir=notes_dir,
        backup_dir=backup_dir,
        ocr_lang=str(ocr.get("lang", "rus+eng")),
        color=color,
        replace_extensions=list(replace_extensions),
        profiles=parsed_profiles,
        automation=parsed_automation,
    )


def write_default_config(path: Path | None = None, *, overwrite: bool = False) -> Path:
    target = (path or default_config_path()).expanduser().resolve()
    if target.exists() and not overwrite:
        raise FileExistsError(f"{target} already exists")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(default_config_text(), encoding="utf-8")
    return target


def default_config_text() -> str:
    return """# Daily Auto Tools configuration

[paths]
notes_dir = "notes"
# backup_dir = "D:/Backups"

[ocr]
lang = "rus+eng"

[output]
color = "auto"

[replace_text]
extensions = [".txt", ".md", ".py", ".js", ".ts", ".json", ".yml", ".yaml", ".toml", ".ps1"]

[profiles]
downloads = "~/Downloads"
work = "~/Documents"
screenshots = "~/Pictures/Screenshots"

[automation.downloads]
source = "~/Downloads"
recursive = false

[[automation.downloads.rules]]
name = "Images"
extensions = [".jpg", ".jpeg", ".png", ".webp"]
target = "~/Pictures/Inbox"
action = "move"

[[automation.downloads.rules]]
name = "Archives"
extensions = [".zip", ".rar", ".7z"]
older_than_days = 7
target = "D:/Archive/Downloads"
action = "move"
"""


def config_as_rows(config: AutoToolsConfig) -> list[tuple[str, object]]:
    rows: list[tuple[str, object]] = [
        ("config_path", config.path or "not found"),
        ("notes_dir", config.notes_dir),
        ("backup_dir", config.backup_dir or "not set"),
        ("ocr.lang", config.ocr_lang),
        ("output.color", config.color),
        ("replace_text.extensions", " ".join(config.replace_extensions)),
    ]
    for name, path in sorted(config.profiles.items()):
        rows.append((f"profile.{name}", path))
    rows.append(("automation.groups", len(config.automation)))
    for group_name, group in sorted(config.automation.items()):
        rows.append((f"automation.{group_name}", f"{group.source} ({len(group.rules)} rule(s))"))
    return rows


def get_config(args: Any) -> AutoToolsConfig:
    return getattr(args, "config", AutoToolsConfig())


def _path_value(value: object, base: Path, default: Path) -> Path:
    if value is None:
        return default
    if not isinstance(value, str):
        raise ValueError("path values must be strings")
    path = Path(value).expanduser()
    return path if path.is_absolute() else (base / path).resolve()


def _optional_path(value: object, base: Path) -> Path | None:
    if value in (None, ""):
        return None
    return _path_value(value, base, Path(str(value)))


def _parse_automation(raw_automation: object, base: Path) -> dict[str, AutomationGroup]:
    if raw_automation in (None, {}):
        return {}
    if not isinstance(raw_automation, dict):
        raise ValueError("automation must be a table")

    groups: dict[str, AutomationGroup] = {}
    for group_name, raw_group in raw_automation.items():
        if not isinstance(raw_group, dict):
            raise ValueError(f"automation.{group_name} must be a table")
        source = raw_group.get("source")
        if not isinstance(source, str):
            raise ValueError(f"automation.{group_name}.source must be a path string")
        recursive = bool(raw_group.get("recursive", False))
        raw_rules = raw_group.get("rules", [])
        if not isinstance(raw_rules, list):
            raise ValueError(f"automation.{group_name}.rules must be a list")

        rules: list[AutomationRule] = []
        for index, raw_rule in enumerate(raw_rules, start=1):
            if not isinstance(raw_rule, dict):
                raise ValueError(f"automation.{group_name}.rules[{index}] must be a table")
            rules.append(_parse_rule(str(group_name), index, raw_rule, base))

        groups[str(group_name)] = AutomationGroup(
            name=str(group_name),
            source=_path_value(source, base, Path(source)),
            recursive=recursive,
            rules=rules,
        )
    return groups


def _parse_rule(group_name: str, index: int, raw_rule: dict[str, object], base: Path) -> AutomationRule:
    name = raw_rule.get("name", f"Rule {index}")
    if not isinstance(name, str):
        raise ValueError(f"automation.{group_name}.rules[{index}].name must be a string")

    action = str(raw_rule.get("action", "move"))
    if action != "move":
        raise ValueError(f"automation.{group_name}.rules[{index}].action must be move")

    target = raw_rule.get("target")
    if not isinstance(target, str):
        raise ValueError(f"automation.{group_name}.rules[{index}].target must be a path string")

    extensions = raw_rule.get("extensions", [])
    if extensions is None:
        extensions = []
    if not isinstance(extensions, list) or not all(isinstance(item, str) for item in extensions):
        raise ValueError(f"automation.{group_name}.rules[{index}].extensions must be a list of strings")

    name_contains = raw_rule.get("name_contains")
    if name_contains is not None and not isinstance(name_contains, str):
        raise ValueError(f"automation.{group_name}.rules[{index}].name_contains must be a string")

    older_than_days = raw_rule.get("older_than_days")
    if older_than_days is not None:
        if not isinstance(older_than_days, int) or older_than_days < 0:
            raise ValueError(f"automation.{group_name}.rules[{index}].older_than_days must be zero or greater")

    return AutomationRule(
        name=name,
        action=action,
        target=_path_value(target, base, Path(target)),
        extensions=_normalize_extensions(extensions),
        name_contains=name_contains,
        older_than_days=older_than_days,
    )


def _normalize_extensions(extensions: list[str]) -> list[str]:
    normalized = []
    for extension in extensions:
        extension = extension.lower()
        normalized.append(extension if extension.startswith(".") else f".{extension}")
    return normalized
