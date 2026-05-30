from __future__ import annotations

import shutil
import time
from dataclasses import dataclass
from pathlib import Path

from auto_tools.config import AutomationGroup, AutomationRule, default_config_path, get_config
from auto_tools.console import empty, section, success, summary, table, warning


RULES_EXAMPLE = """[automation.downloads]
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


@dataclass(frozen=True)
class RulePlanItem:
    source: Path
    rule: AutomationRule
    target: Path


def rules_init(args) -> int:
    target = (args.output or default_config_path()).expanduser().resolve()
    if args.dry_run:
        section("Rules init plan")
        table(("File", "Action"), ((target, "would write automation example"),))
        print()
        section("Example")
        print(RULES_EXAMPLE, end="")
        summary((("Mode", "dry run"),))
        return 0

    if target.exists() and not args.force:
        raise FileExistsError(f"{target} already exists")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(RULES_EXAMPLE, encoding="utf-8")
    success("Rules example written.")
    summary((("File", target),))
    return 0


def rules_list(args) -> int:
    config = get_config(args)
    groups = config.automation
    if args.group:
        group = groups.get(args.group)
        if not group:
            warning(f"Automation group not found: {args.group}")
            return 1
        _print_group(group)
        return 0

    if not groups:
        empty("No automation groups configured.")
        return 0

    section("Automation groups")
    table(
        ("Group", "Source", "Recursive", "Rules"),
        ((group.name, group.source, group.recursive, len(group.rules)) for group in groups.values()),
    )
    return 0


def rules_run(args) -> int:
    config = get_config(args)
    group = config.automation.get(args.group)
    if not group:
        warning(f"Automation group not found: {args.group}")
        return 1
    if not group.source.is_dir():
        raise NotADirectoryError(f"{group.source} is not a folder")

    plan = _build_plan(group, args.limit)
    if not plan:
        empty("No files matched automation rules.")
        return 0

    section("Rules run plan" if args.dry_run else "Rules run")
    table(
        ("File", "Rule", "Action", "Target"),
        ((item.source, item.rule.name, item.rule.action, item.target) for item in plan),
    )

    moved = 0
    if not args.dry_run:
        for item in plan:
            item.target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(item.source), str(item.target))
            moved += 1
        success("Rules applied.")

    summary(
        (
            ("Group", group.name),
            ("Mode", "dry run" if args.dry_run else "apply"),
            ("Matched", len(plan)),
            ("Moved", moved),
        )
    )
    return 0


def _print_group(group: AutomationGroup) -> None:
    section(f"Automation group: {group.name}")
    table((("Source", "Recursive", "Rules")), ((group.source, group.recursive, len(group.rules)),))
    if not group.rules:
        empty("No rules configured for this group.")
        return
    print()
    section("Rules")
    table(
        ("Order", "Name", "Action", "Extensions", "Name contains", "Older than", "Target"),
        (
            (
                index,
                rule.name,
                rule.action,
                " ".join(rule.extensions) if rule.extensions else "*",
                rule.name_contains or "*",
                rule.older_than_days if rule.older_than_days is not None else "*",
                rule.target,
            )
            for index, rule in enumerate(group.rules, start=1)
        ),
    )


def _build_plan(group: AutomationGroup, limit: int | None) -> list[RulePlanItem]:
    files = sorted(_iter_files(group.source, group.recursive))
    plan: list[RulePlanItem] = []
    planned_targets: set[Path] = set()
    for path in files:
        rule = _first_matching_rule(path, group.rules)
        if not rule:
            continue
        target = _unique_path(rule.target / path.name, planned_targets)
        planned_targets.add(target)
        plan.append(RulePlanItem(source=path, rule=rule, target=target))
        if limit is not None and len(plan) >= max(0, limit):
            break
    return plan


def _iter_files(source: Path, recursive: bool):
    iterator = source.rglob("*") if recursive else source.iterdir()
    return (path for path in iterator if path.is_file())


def _first_matching_rule(path: Path, rules: list[AutomationRule]) -> AutomationRule | None:
    for rule in rules:
        if _matches_rule(path, rule):
            return rule
    return None


def _matches_rule(path: Path, rule: AutomationRule) -> bool:
    if rule.extensions and path.suffix.lower() not in rule.extensions:
        return False
    if rule.name_contains and rule.name_contains.casefold() not in path.name.casefold():
        return False
    if rule.older_than_days is not None:
        cutoff = time.time() - (rule.older_than_days * 24 * 60 * 60)
        if path.stat().st_mtime > cutoff:
            return False
    return True


def _unique_path(path: Path, reserved: set[Path]) -> Path:
    if not path.exists() and path not in reserved:
        return path
    counter = 2
    while True:
        candidate = path.with_name(f"{path.stem}_{counter}{path.suffix}")
        if not candidate.exists() and candidate not in reserved:
            return candidate
        counter += 1
