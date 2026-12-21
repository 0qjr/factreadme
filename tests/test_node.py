import json

import pytest

from factreadme.errors import FactreadmeError
from factreadme.manifest import Script
from factreadme.readers.node import read_node_manifest


@pytest.mark.parametrize(
    ("lock_file", "command"),
    [
        ("package-lock.json", "npm install"),
        ("pnpm-lock.yaml", "pnpm install"),
        ("yarn.lock", "yarn install"),
        ("bun.lock", "bun install"),
    ],
)
def test_package_manager_comes_from_the_lock_file(create_project, lock_file, command):
    folder = create_project({"package.json": "{}", lock_file: ""})

    assert read_node_manifest(folder).install_commands == [command]


def test_declared_package_manager_settles_several_lock_files(create_project):
    package = json.dumps({"packageManager": "yarn@4.9.0"})
    folder = create_project({"package.json": package, "yarn.lock": "", "package-lock.json": ""})

    assert read_node_manifest(folder).install_commands == ["yarn install"]


def test_automatic_scripts_are_left_out(create_project):
    scripts = {"build": "tsc", "prebuild": "clean", "prepare": "husky", "preview": "vite preview"}
    folder = create_project({"package.json": json.dumps({"scripts": scripts})})

    assert read_node_manifest(folder).scripts == [
        Script("npm run build", "tsc"),
        Script("npm run preview", "vite preview"),
    ]


def test_unexpected_types_are_ignored(create_project):
    package = {
        "name": 3,
        "scripts": ["a"],
        "dependencies": "b",
        "bin": 4,
        "license": {"type": "MIT"},
    }
    manifest = read_node_manifest(create_project({"package.json": json.dumps(package)}))

    assert (manifest.name, manifest.license) == (None, None)
    assert manifest.scripts == manifest.dependencies == manifest.commands == []


@pytest.mark.parametrize(
    ("repository", "expected"),
    [
        ("me/tool", "https://github.com/me/tool"),
        ({"url": "git+https://github.com/me/tool.git"}, "https://github.com/me/tool"),
        ({"url": "git+ssh://git@github.com/me/tool.git"}, "https://github.com/me/tool"),
        ("https://github.com/me/tool; rm -rf .", None),
        ("file:../tool", None),
    ],
)
def test_repository_address_is_normalized(create_project, repository, expected):
    folder = create_project({"package.json": json.dumps({"repository": repository})})

    assert read_node_manifest(folder).repository == expected


def test_invalid_package_is_reported(create_project):
    with pytest.raises(FactreadmeError):
        read_node_manifest(create_project({"package.json": "{"}))
