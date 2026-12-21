import pytest

from factreadme.errors import FactreadmeError
from factreadme.readers.python import read_python_manifest


def test_requirements_file_is_read_without_options_or_addresses(create_project):
    requirements = "\n".join(
        [
            "Flask==3.1.3  # web",
            "requests[socks]>=2",
            "tool @ https://example.com/tool.zip",
            "colorama; sys_platform == 'win32'",
            "-r other.txt",
            "--index-url https://example.com",
            "https://example.com/other.zip",
            "./local",
            "",
        ]
    )
    manifest = read_python_manifest(create_project({"requirements.txt": requirements}))

    assert manifest.dependencies == ["Flask", "requests", "tool", "colorama"]
    assert manifest.install_commands == ["pip install -r requirements.txt"]


def test_utf16_requirements_are_read(tmp_path):
    (tmp_path / "requirements.txt").write_text("flask==3.1.3\n", encoding="utf-16")

    assert read_python_manifest(tmp_path).dependencies == ["flask"]


def test_poetry_project_is_read(create_project):
    pyproject = """
[tool.poetry]
name = "sample"
description = "A sample"
license = "ISC"
[tool.poetry.dependencies]
python = "^3.12"
httpx = "*"
[tool.poetry.scripts]
sample = "sample:main"
"""
    manifest = read_python_manifest(
        create_project({"pyproject.toml": pyproject, "poetry.lock": ""})
    )

    assert (manifest.name, manifest.license) == ("sample", "ISC")
    assert manifest.requirement == "Python ^3.12"
    assert manifest.dependencies == ["httpx"]
    assert manifest.commands == ["sample"]
    assert manifest.install_commands == ["poetry install"]


def test_tool_settings_alone_are_not_a_package(create_project):
    folder = create_project({"pyproject.toml": "[tool.ruff]\nline-length = 100\n"})

    assert read_python_manifest(folder) is None


def test_invalid_pyproject_is_reported(create_project):
    with pytest.raises(FactreadmeError):
        read_python_manifest(create_project({"pyproject.toml": "[project"}))
