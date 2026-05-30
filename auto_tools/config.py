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
class AutoToolsConfig:
    path: Path | None = None
    notes_dir: Path = Path("notes")
    backup_dir: Path | None = None
    ocr_lang: str = "rus+eng"
    color: str = "auto"
    replace_extensions: list[str] = field(default_factory=lambda: list(DEFAULT_REPLACE_EXTENSIONS))
    profiles: dict[str, Path] = field(default_factory=dict)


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

    return AutoToolsConfig(
        path=path,
        notes_dir=notes_dir,
        backup_dir=backup_dir,
        ocr_lang=str(ocr.get("lang", "rus+eng")),
        color=color,
        replace_extensions=list(replace_extensions),
        profiles=parsed_profiles,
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
