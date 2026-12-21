import json
import re
import shlex
from pathlib import Path

from factreadme.errors import FactreadmeError
from factreadme.files import read_text
from factreadme.manifest import Manifest, Script
from factreadme.repository import normalize_repository
from factreadme.values import as_table, clean_text

LOCK_FILES = {
    "package-lock.json": "npm",
    "npm-shrinkwrap.json": "npm",
    "pnpm-lock.yaml": "pnpm",
    "yarn.lock": "yarn",
    "bun.lock": "bun",
    "bun.lockb": "bun",
}
DEFAULT_PACKAGE_MANAGER = "npm"
DECLARED_MANAGER = re.compile(r"(npm|pnpm|yarn|bun)@")
INSTALL_HOOKS = {
    "preinstall",
    "install",
    "postinstall",
    "prepublish",
    "prepublishOnly",
    "preprepare",
    "prepare",
    "postprepare",
    "prepack",
    "postpack",
}


def load_package(folder: Path) -> dict | None:
    text = read_text(folder / "package.json")
    if text is None:
        return None
    try:
        return as_table(json.loads(text))
    except json.JSONDecodeError as error:
        raise FactreadmeError(
            "error_invalid_file", path=folder / "package.json", details=error
        ) from error


def read_node_manifest(folder: Path) -> Manifest | None:
    package = load_package(folder)
    if package is None:
        return None
    manager = find_package_manager(folder, package) or DEFAULT_PACKAGE_MANAGER
    node_version = clean_text(as_table(package.get("engines")).get("node"))
    return Manifest(
        name=clean_text(package.get("name")),
        description=clean_text(package.get("description")),
        license=read_license(package),
        repository=read_repository(package),
        requirement=f"Node.js {node_version}" if node_version else None,
        dependencies=[name for name in map(clean_text, as_table(package.get("dependencies")))],
        install_commands=[f"{manager} install"],
        scripts=[
            Script(f"{manager} run {shlex.quote(name)}", definition)
            for name, definition in list_scripts(package).items()
        ],
        commands=list_commands(package),
    )


def find_package_manager(folder: Path, package: dict) -> str | None:
    managers = {
        manager for file_name, manager in LOCK_FILES.items() if (folder / file_name).is_file()
    }
    if len(managers) == 1:
        return managers.pop()
    declared = DECLARED_MANAGER.match(clean_text(package.get("packageManager")) or "")
    return declared[1] if declared else None


def list_scripts(package: dict) -> dict[str, str]:
    scripts = {
        clean_text(name): clean_text(definition)
        for name, definition in as_table(package.get("scripts")).items()
    }
    return {
        name: definition
        for name, definition in scripts.items()
        if name and definition and not is_automatic(name, scripts)
    }


def is_automatic(name: str, scripts: dict) -> bool:
    return name in INSTALL_HOOKS or any(
        name.startswith(prefix) and name.removeprefix(prefix) in scripts
        for prefix in ("pre", "post")
    )


def list_commands(package: dict) -> list[str]:
    executables = package.get("bin")
    if isinstance(executables, str):
        name = clean_text(package.get("name"))
        return [name.split("/")[-1]] if name else []
    return [name for name in map(clean_text, as_table(executables)) if name]


def read_license(package: dict) -> str | None:
    declared = clean_text(package.get("license"))
    is_reference = declared is not None and declared.upper().startswith("SEE LICENSE")
    return None if is_reference else declared


def read_repository(package: dict) -> str | None:
    repository = package.get("repository")
    if isinstance(repository, dict):
        repository = repository.get("url")
    return normalize_repository(clean_text(repository))
