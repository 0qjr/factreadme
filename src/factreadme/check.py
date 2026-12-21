import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

from factreadme.files import read_text, walk_files
from factreadme.languages import FOREIGN_FOLDERS, is_source_file
from factreadme.markdown import Excerpt, list_excerpts
from factreadme.project import Project
from factreadme.readers.node import find_package_manager, load_package
from factreadme.values import as_table

README_NAME = re.compile(r"readme(\.[a-z]{2}(-[a-z]{2})?)?\.md", re.IGNORECASE)
MANAGERS = "npm|pnpm|yarn|bun"
SCRIPT_CALL = re.compile(rf"(?<![\w-])(?:{MANAGERS}) run ([\w:.@/-]+)|(?<![\w-])npm (test)\b")
MANAGER_CALL = re.compile(rf"(?:^|&&)\s*({MANAGERS}) (?:run \S+|ci|install)\s*(?=$|&&)")
FILE_ARGUMENT = re.compile(
    r"(?:^|&&)\s*(?:python3?|node|pip install -r|cp) ((?:\./)?[\w.-]+(?:/[\w.-]+)*\.\w+)(?=\s|$)"
)
PATH_SPAN = re.compile(r"(?:\./)?[\w.-]+(?:/[\w.-]+)+/?")
VARIABLE_SPAN = re.compile(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+")
TREE_ENTRY = re.compile(r"^([\s│|]*)[├└]── ([^\s].*?)/?(?:\s{2,}.*)?$")
TREE_INDENT = 4
LICENSE_WORD = re.compile(r"licen[cs]e", re.IGNORECASE)
LICENSE_TITLE = re.compile(r"#+\s*licen[cs]e", re.IGNORECASE)
LICENSE_NAMES = {
    "AGPL": re.compile(r"\bAGPL|Affero", re.IGNORECASE),
    "LGPL": re.compile(r"\bLGPL|Lesser General Public", re.IGNORECASE),
    "GPL": re.compile(r"\bGPL|GNU General Public", re.IGNORECASE),
    "Apache": re.compile(r"\bApache\b", re.IGNORECASE),
    "MPL": re.compile(r"\bMPL|Mozilla Public", re.IGNORECASE),
    "MIT": re.compile(r"\bMIT\b"),
    "ISC": re.compile(r"\bISC\b"),
    "BSD": re.compile(r"\bBSD\b"),
    "Unlicense": re.compile(r"\bUnlicense\b", re.IGNORECASE),
    "CC0": re.compile(r"\bCC0\b"),
}


@dataclass(frozen=True)
class Difference:
    file: str
    line: int | None
    message_key: str
    values: dict[str, str] = field(default_factory=dict)


def find_readmes(folder: Path) -> list[Path]:
    entries = [entry for entry in folder.iterdir() if entry.is_file()]
    return sorted(
        (entry for entry in entries if README_NAME.fullmatch(entry.name)),
        key=lambda entry: (len(entry.name), entry.name),
    )


def check_readme(readme: Path, project: Project) -> list[Difference]:
    folder = readme.parent
    document = read_text(readme) or ""
    excerpts = list_excerpts(document)
    differences = [
        *check_scripts(folder, excerpts),
        *check_package_manager(folder, excerpts),
        *check_paths(folder, excerpts),
        *check_tree(folder, excerpts),
        *check_unknown_variables(folder, project, excerpts),
        *check_missing_names(project, document),
        *check_license(project, excerpts),
    ]
    unique_differences = {
        (line, key, *values.items()): Difference(readme.name, line, key, values)
        for line, key, values in differences
    }
    return sorted(unique_differences.values(), key=lambda item: (item.line is None, item.line or 0))


Finding = tuple[int | None, str, dict[str, str]]


def list_commands(excerpts: list[Excerpt]) -> Iterator[tuple[int, str]]:
    for excerpt in excerpts:
        if excerpt.kind in ("block", "span"):
            yield excerpt.line, re.sub(r"^\s*(?:[$>]\s+)?", "", excerpt.text)


def check_scripts(folder: Path, excerpts: list[Excerpt]) -> Iterator[Finding]:
    packages = [
        load_package(path.parent) or {}
        for path in walk_files(folder, skipped_folders=FOREIGN_FOLDERS)
        if path.name == "package.json"
    ]
    if not packages:
        return
    known_scripts = {name for package in packages for name in as_table(package.get("scripts"))}
    for line, command in list_commands(excerpts):
        for match in SCRIPT_CALL.finditer(command):
            script = match[1] or match[2]
            if script not in known_scripts:
                yield line, "missing_script", {"script": script}


def check_package_manager(folder: Path, excerpts: list[Excerpt]) -> Iterator[Finding]:
    package = load_package(folder)
    expected = find_package_manager(folder, package) if package is not None else None
    if expected is None:
        return
    calls = [
        (line, manager)
        for line, command in list_commands(excerpts)
        for manager in MANAGER_CALL.findall(command)
    ]
    if any(manager == expected for _, manager in calls):
        return
    for line, manager in calls:
        yield line, "other_manager", {"manager": manager, "expected": expected}


def check_paths(folder: Path, excerpts: list[Excerpt]) -> Iterator[Finding]:
    for excerpt in excerpts:
        if excerpt.kind == "link" and is_relative_link(excerpt.text):
            path = unquote(re.split(r"[#?]", excerpt.text)[0]).lstrip("/")
            if not (folder / path).exists():
                yield excerpt.line, "missing_file", {"path": path}
        if excerpt.kind == "span" and PATH_SPAN.fullmatch(excerpt.text):
            path = excerpt.text.removeprefix("./")
            if (folder / path.split("/")[0]).is_dir() and not (folder / path).exists():
                yield excerpt.line, "missing_file", {"path": path}
    if has_folder_change(excerpts):
        return
    for line, command in list_commands(excerpts):
        for path in FILE_ARGUMENT.findall(command):
            if not (folder / path).exists():
                yield line, "missing_file", {"path": path.removeprefix("./")}


def is_relative_link(target: str) -> bool:
    return not target.startswith(("#", "//")) and re.match(r"[a-zA-Z][\w+.-]*:", target) is None


def has_folder_change(excerpts: list[Excerpt]) -> bool:
    return any("cd " in command for _, command in list_commands(excerpts))


def check_tree(folder: Path, excerpts: list[Excerpt]) -> Iterator[Finding]:
    parents: list[str] = []
    for excerpt in excerpts:
        match = TREE_ENTRY.match(excerpt.text) if excerpt.kind == "block" else None
        if match is None:
            parents = []
            continue
        depth = len(match[1]) // TREE_INDENT
        parents = [*parents[:depth], match[2]]
        path = "/".join(parents)
        if not match[2].startswith("...") and not (folder / path).exists():
            yield excerpt.line, "missing_file", {"path": path}


def check_unknown_variables(
    folder: Path, project: Project, excerpts: list[Excerpt]
) -> Iterator[Finding]:
    cited = [
        excerpt
        for excerpt in excerpts
        if excerpt.kind == "span"
        and VARIABLE_SPAN.fullmatch(excerpt.text)
        and excerpt.text not in project.variables
    ]
    if not project.variables or not cited:
        return
    used_names = find_used_names(folder)
    for excerpt in cited:
        if excerpt.text not in used_names:
            yield excerpt.line, "unknown_variable", {"variable": excerpt.text}


def find_used_names(folder: Path) -> set[str]:
    names: set[str] = set()
    for path in walk_files(folder):
        if is_source_file(path) or path.name == "Dockerfile":
            names.update(re.findall(r"[A-Z][A-Z0-9_]+", read_text(path) or ""))
    return names


def check_missing_names(project: Project, document: str) -> Iterator[Finding]:
    for key, names in (
        ("undocumented_variable", project.variables),
        ("undocumented_command", project.commands),
    ):
        for name in names:
            if not re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", document):
                yield None, key, {"name": name}


def check_license(project: Project, excerpts: list[Excerpt]) -> Iterator[Finding]:
    texts = [excerpt for excerpt in excerpts if excerpt.kind == "text"]
    start = next(
        (index for index, item in enumerate(texts) if LICENSE_TITLE.match(item.text)), None
    )
    if start is None:
        is_mentioned = any(LICENSE_WORD.search(excerpt.text) for excerpt in excerpts)
        if project.license_file and not is_mentioned:
            yield None, "missing_license", {"file": project.license_file}
        return
    expected = identify_family(project.license or "")
    for excerpt in texts[start + 1 :]:
        if excerpt.text.startswith("#"):
            return
        cited = identify_family(excerpt.text)
        if cited and expected and cited != expected:
            yield excerpt.line, "other_license", {"cited": cited, "expected": project.license or ""}


def identify_family(text: str) -> str | None:
    return next((name for name, pattern in LICENSE_NAMES.items() if pattern.search(text)), None)
