import re
import tomllib
from collections.abc import Iterable
from pathlib import Path

from factreadme.errors import FactreadmeError
from factreadme.files import read_text
from factreadme.manifest import Manifest
from factreadme.repository import normalize_repository
from factreadme.values import as_table, as_texts, clean_text

INSTALL_COMMANDS = {
    "uv.lock": "uv sync",
    "poetry.lock": "poetry install",
    "pdm.lock": "pdm install",
    "Pipfile.lock": "pipenv install",
}
REPOSITORY_LABELS = ("repository", "source", "source code", "github", "homepage")
REQUIREMENT_NAME = re.compile(
    r"([A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)\s*(?:\[[^\]]*\])?\s*(?=$|[<>=!~;@(#])"
)


def load_pyproject(folder: Path) -> dict | None:
    path = folder / "pyproject.toml"
    text = read_text(path)
    if text is None:
        return None
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise FactreadmeError("error_invalid_file", path=path, details=error) from error


def read_python_manifest(folder: Path) -> Manifest | None:
    pyproject = load_pyproject(folder) or {}
    requirements = read_text(folder / "requirements.txt")
    project = as_table(pyproject.get("project"))
    poetry = as_table(as_table(pyproject.get("tool")).get("poetry"))
    if not project and not poetry and requirements is None:
        return None
    poetry_dependencies = as_table(poetry.get("dependencies"))
    declared_dependencies = [
        *read_requirement_names(as_texts(project.get("dependencies"))),
        *(name for name in map(clean_text, poetry_dependencies) if name != "python"),
    ]
    return Manifest(
        name=clean_text(project.get("name")) or clean_text(poetry.get("name")),
        description=clean_text(project.get("description")) or clean_text(poetry.get("description")),
        license=read_license(project) or clean_text(poetry.get("license")),
        repository=read_repository(project, poetry),
        requirement=read_python_requirement(project, poetry_dependencies),
        dependencies=declared_dependencies
        or read_requirement_names((requirements or "").splitlines()),
        install_commands=[
            find_install_command(folder, is_package=bool(project or poetry)),
        ],
        commands=read_commands(project, poetry),
    )


def read_requirement_names(lines: Iterable[str]) -> list[str]:
    matches = (REQUIREMENT_NAME.match(line.strip()) for line in lines)
    return [match[1] for match in matches if match]


def read_license(project: dict) -> str | None:
    declared = project.get("license")
    if isinstance(declared, dict):
        text = clean_text(declared.get("text"))
        return text if text and len(text.split()) <= 3 else None
    return clean_text(declared)


def read_repository(project: dict, poetry: dict) -> str | None:
    addresses = {
        label.lower(): normalize_repository(clean_text(address))
        for label, address in as_table(project.get("urls")).items()
    }
    declared = [addresses.get(label) for label in REPOSITORY_LABELS]
    poetry_repository = normalize_repository(clean_text(poetry.get("repository")))
    return next((address for address in [*declared, poetry_repository] if address), None)


def read_python_requirement(project: dict, poetry_dependencies: dict) -> str | None:
    version = clean_text(project.get("requires-python")) or clean_text(
        poetry_dependencies.get("python")
    )
    return f"Python {version}" if version else None


def find_install_command(folder: Path, is_package: bool) -> str:
    for file_name, command in INSTALL_COMMANDS.items():
        if (folder / file_name).is_file():
            return command
    return "pip install ." if is_package else "pip install -r requirements.txt"


def read_commands(project: dict, poetry: dict) -> list[str]:
    tables = (project.get("scripts"), project.get("gui-scripts"), poetry.get("scripts"))
    return [name for table in tables for name in map(clean_text, as_table(table)) if name]
