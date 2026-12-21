from collections import Counter
from pathlib import Path

from factreadme.files import walk_files

LANGUAGE_BY_EXTENSION = {
    ".c": "C",
    ".cpp": "C++",
    ".cs": "C#",
    ".css": "CSS",
    ".dart": "Dart",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".go": "Go",
    ".html": "HTML",
    ".java": "Java",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".cjs": "JavaScript",
    ".mjs": "JavaScript",
    ".kt": "Kotlin",
    ".lua": "Lua",
    ".php": "PHP",
    ".ps1": "PowerShell",
    ".py": "Python",
    ".rb": "Ruby",
    ".rs": "Rust",
    ".scss": "SCSS",
    ".sh": "Shell",
    ".sql": "SQL",
    ".svelte": "Svelte",
    ".swift": "Swift",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".vue": "Vue",
}
FOREIGN_FOLDERS = frozenset({"fixtures", "testdata", "vendor", "third_party"})


def is_source_file(path: Path) -> bool:
    return path.suffix.lower() in LANGUAGE_BY_EXTENSION and ".min." not in path.name


def detect_languages(folder: Path) -> list[str]:
    sizes: Counter[str] = Counter()
    for path in walk_files(folder, skipped_folders=FOREIGN_FOLDERS):
        if is_source_file(path):
            sizes[LANGUAGE_BY_EXTENSION[path.suffix.lower()]] += path.stat().st_size
    return [language for language, size in sizes.most_common() if size > 0]
