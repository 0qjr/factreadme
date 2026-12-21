from pathlib import Path

from factreadme.files import IgnoreRules, is_real_folder, list_folder, load_outer_rules
from factreadme.values import clean_text

MAXIMUM_DEPTH = 2
MAXIMUM_ENTRIES = 15
README_FILE = "README.md"


def draw_tree(folder: Path) -> list[str]:
    return draw_level(folder, load_outer_rules(folder), depth=1)


def draw_level(folder: Path, outer_rules: IgnoreRules, depth: int) -> list[str]:
    entries, rules = list_folder(folder, outer_rules)
    if depth == 1:
        entries = [entry for entry in entries if entry.name.lower() != README_FILE.lower()]
    shown = entries if len(entries) <= MAXIMUM_ENTRIES else entries[: MAXIMUM_ENTRIES - 1]
    hidden_count = len(entries) - len(shown)
    lines = []
    for position, entry in enumerate(shown, start=1):
        is_last = position == len(shown) and hidden_count == 0
        is_folder = is_real_folder(entry)
        name = (clean_text(entry.name) or "") + ("/" if is_folder else "")
        lines.append(f"{'└' if is_last else '├'}── {name}")
        if is_folder and depth < MAXIMUM_DEPTH:
            margin = "    " if is_last else "│   "
            lines.extend(margin + line for line in draw_level(entry, rules, depth + 1))
    if hidden_count:
        lines.append(f"└── ... (+{hidden_count})")
    return lines
