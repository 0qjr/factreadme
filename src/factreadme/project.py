from dataclasses import dataclass
from pathlib import Path

from factreadme.languages import detect_languages
from factreadme.manifest import Manifest, Script
from factreadme.readers.docker import read_docker_commands
from factreadme.readers.environment import read_variable_names
from factreadme.readers.fivem import MANIFEST_FILE, read_fivem_manifest
from factreadme.readers.license import find_license_file, identify_license
from factreadme.readers.node import read_node_manifest
from factreadme.readers.python import read_python_manifest
from factreadme.tree import draw_tree
from factreadme.values import clean_text


@dataclass(frozen=True)
class Project:
    name: str
    description: str | None
    languages: list[str]
    repository: str | None
    requirements: list[str]
    install_commands: list[str]
    docker_commands: list[str]
    resource_folder: str | None
    commands: list[str]
    scripts: list[Script]
    variables: list[str]
    dependencies: list[str]
    tree: list[str]
    license: str | None
    license_file: str | None


def read_project(folder: Path) -> Project:
    folder = folder.resolve()
    readers = (read_python_manifest, read_node_manifest, read_fivem_manifest)
    manifests = [manifest for reader in readers if (manifest := reader(folder))]
    folder_name = clean_text(folder.name) or "project"
    name = find_first(manifests, "name") or folder_name
    license_file = find_license_file(folder)
    identified_license = identify_license(license_file) if license_file else None
    return Project(
        name=name,
        description=find_first(manifests, "description"),
        languages=detect_languages(folder),
        repository=find_first(manifests, "repository"),
        requirements=[item.requirement for item in manifests if item.requirement],
        install_commands=merge(manifests, "install_commands"),
        docker_commands=read_docker_commands(folder, name),
        resource_folder=folder_name if (folder / MANIFEST_FILE).is_file() else None,
        commands=merge(manifests, "commands"),
        scripts=merge(manifests, "scripts"),
        variables=read_variable_names(folder),
        dependencies=merge(manifests, "dependencies"),
        tree=draw_tree(folder),
        license=identified_license or find_first(manifests, "license"),
        license_file=license_file.name if license_file else None,
    )


def find_first(manifests: list[Manifest], attribute: str) -> str | None:
    return next(filter(None, (getattr(manifest, attribute) for manifest in manifests)), None)


def merge(manifests: list[Manifest], attribute: str) -> list:
    return list(
        dict.fromkeys(item for manifest in manifests for item in getattr(manifest, attribute))
    )
