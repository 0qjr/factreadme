from pathlib import Path

import pytest

from factreadme.check import check_readme
from factreadme.markdown import escape_text, format_code
from factreadme.project import read_project
from factreadme.render import render_readme

EXPECTED = Path(__file__).parent / "expected"


@pytest.mark.parametrize("name", ["python", "node", "garage"])
def test_fixture_gives_the_expected_readme(copy_fixture, name):
    folder = copy_fixture(name)

    assert render_readme(read_project(folder), "en") == (EXPECTED / f"{name}.md").read_text(
        encoding="utf-8"
    )


@pytest.mark.parametrize("name", ["python", "node", "garage"])
@pytest.mark.parametrize("language", ["en", "fr"])
def test_generated_readme_has_no_difference(copy_fixture, name, language):
    folder = copy_fixture(name)
    project = read_project(folder)
    readme = folder / "README.md"
    readme.write_text(render_readme(project, language), encoding="utf-8")

    assert check_readme(readme, project) == []


def test_private_and_ignored_files_are_never_shown(copy_fixture):
    folder = copy_fixture("python")
    (folder / ".env").write_text("PRIVATE_NAME=secret", encoding="utf-8")
    (folder / "dist").mkdir()

    content = render_readme(read_project(folder), "en")

    assert content == (EXPECTED / "python.md").read_text(encoding="utf-8")


def test_empty_project_only_has_facts(tmp_path):
    folder = tmp_path / "empty"
    folder.mkdir()

    assert render_readme(read_project(folder), "fr") == (
        "# empty\n\n**À compléter : ce que fait ce projet, en une phrase.**\n"
    )


def test_project_texts_cannot_add_markup():
    assert escape_text("<b> [a](b) `c` *d* snake_case") == (
        r"\<b\> \[a\](b) \`c\` \*d\* snake_case"
    )
    assert escape_text("# title") == r"\# title"
    assert format_code("a `b`") == "`` a `b` ``"
