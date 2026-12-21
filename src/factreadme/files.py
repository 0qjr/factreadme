import codecs
from collections.abc import Iterator
from pathlib import Path

from pathspec import GitIgnoreSpec
from pathspec.patterns.gitignore.base import GitIgnorePatternError

ALWAYS_IGNORED_FOLDERS = {".git", "node_modules", "__pycache__"}
IgnoreRules = list[tuple[Path, GitIgnoreSpec]]


def read_text(path: Path) -> str | None:
    if not path.is_file():
        return None
    content = path.read_bytes()
    is_utf16 = content.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE))
    return content.decode("utf-16" if is_utf16 else "utf-8-sig", errors="replace")


def load_outer_rules(folder: Path) -> IgnoreRules:
    parents = [folder, *folder.parents]
    root = next((parent for parent in parents if (parent / ".git").exists()), None)
    if root is None:
        return []
    outer_folders = reversed(parents[1 : parents.index(root) + 1])
    return [
        *load_rules(root, ".git/info/exclude"),
        *(rule for parent in outer_folders for rule in load_rules(parent)),
    ]


def load_rules(folder: Path, file_name: str = ".gitignore") -> IgnoreRules:
    text = read_text(folder / file_name)
    valid_lines = [line for line in (text or "").splitlines() if is_valid_rule(line)]
    return [(folder, GitIgnoreSpec.from_lines(valid_lines))] if valid_lines else []


def is_valid_rule(line: str) -> bool:
    try:
        GitIgnoreSpec.from_lines([line])
    except GitIgnorePatternError:
        return False
    return True


def is_ignored(path: Path, rules: IgnoreRules) -> bool:
    is_folder = path.is_dir() and not path.is_symlink()
    if is_folder and (path.name in ALWAYS_IGNORED_FOLDERS or (path / "pyvenv.cfg").exists()):
        return True
    for base, spec in reversed(rules):
        relative_path = path.relative_to(base).as_posix() + ("/" if is_folder else "")
        decision = spec.check_file(relative_path).include
        if decision is not None:
            return decision
    return False


def list_folder(folder: Path, outer_rules: IgnoreRules) -> tuple[list[Path], IgnoreRules]:
    rules = [*outer_rules, *load_rules(folder)]
    entries = [entry for entry in folder.iterdir() if not is_ignored(entry, rules)]
    return sorted(entries, key=sort_folders_first), rules


def sort_folders_first(path: Path) -> tuple[bool, str]:
    return not is_real_folder(path), path.name.lower()


def is_real_folder(path: Path) -> bool:
    return path.is_dir() and not path.is_symlink()


def walk_files(folder: Path, skipped_folders: frozenset[str] = frozenset()) -> Iterator[Path]:
    pending = [(folder, load_outer_rules(folder))]
    while pending:
        current, outer_rules = pending.pop()
        entries, rules = list_folder(current, outer_rules)
        for entry in entries:
            if is_real_folder(entry):
                if entry.name.lower() not in skipped_folders:
                    pending.append((entry, rules))
            elif entry.is_file() and not entry.is_symlink():
                yield entry
