import json

import pytest

from factreadme.check import check_readme
from factreadme.project import read_project

PACKAGE = json.dumps({"scripts": {"build": "tsc", "test": "node --test"}})


@pytest.fixture
def find_differences(create_project):
    def find(readme: str, files: dict[str, str]) -> list[tuple[int | None, str]]:
        folder = create_project({"README.md": readme, **files})
        differences = check_readme(folder / "README.md", read_project(folder))
        return [(item.line, item.message_key) for item in differences]

    return find


def test_missing_script_is_reported(find_differences):
    readme = "`npm run build`\n\n```\n$ npm run deploy\nnpm test\n```\nnpm run prose\n"

    assert find_differences(readme, {"package.json": PACKAGE}) == [(4, "missing_script")]


def test_scripts_of_sub_packages_are_known(find_differences):
    files = {"web/package.json": PACKAGE}

    assert find_differences("`npm run build`", files) == []


def test_other_package_manager_is_reported(find_differences):
    files = {"package.json": PACKAGE, "pnpm-lock.yaml": ""}

    assert find_differences("```\nyarn install\n```", files) == [(2, "other_manager")]


def test_alternative_package_manager_is_accepted(find_differences):
    files = {"package.json": PACKAGE, "pnpm-lock.yaml": ""}

    assert find_differences("```\npnpm install\nnpm install\n```", files) == []


def test_missing_files_are_reported(find_differences):
    readme = "\n".join(
        [
            "[guide](docs/guide.md#start) ![image](docs/image.png)",
            "[site](https://example.com) [anchor](#usage) [mail](mailto:a@example.com)",
            "`src/main.py` `src/gone.py` `other/path.py` `and/or`",
            "```",
            "python main.py",
            "src/",
            "├── main.py",
            "└── old.py",
            "```",
        ]
    )
    files = {"docs/guide.md": "", "src/main.py": ""}

    assert find_differences(readme, files) == [
        (1, "missing_file"),
        (3, "missing_file"),
        (5, "missing_file"),
        (7, "missing_file"),
        (8, "missing_file"),
    ]


def test_example_documents_are_not_checked(find_differences):
    readme = "````markdown\n```\nnpm run gone\n└── gone.py\n```\n````\n`npm run gone`"

    assert find_differences(readme, {"package.json": PACKAGE}) == [(7, "missing_script")]


def test_variables_are_compared_in_both_directions(find_differences):
    readme = "`API_KEY` `OLD_NAME` `USED_IN_CODE`"
    files = {".env.example": "API_KEY=\nNEW_NAME=\n", "main.py": "print('USED_IN_CODE')"}

    assert find_differences(readme, files) == [
        (1, "unknown_variable"),
        (None, "undocumented_variable"),
    ]


def test_undocumented_command_is_reported(find_differences):
    pyproject = '[project]\nname = "a"\n[project.scripts]\nmytool = "a:main"\n'

    assert find_differences("mytool-extra", {"pyproject.toml": pyproject}) == [
        (None, "undocumented_command")
    ]


def test_license_is_compared(find_differences):
    files = {"LICENSE": "Apache License Version 2.0"}

    assert find_differences("Uses MIT code\n\n## License\n\nMIT\n", files) == [(5, "other_license")]


@pytest.mark.parametrize(
    ("readme", "expected"),
    [("# Name", [(None, "missing_license")]), ("This is BSD licensed code.", [])],
)
def test_unmentioned_license_is_reported(find_differences, readme, expected):
    assert find_differences(readme, {"LICENSE": "text"}) == expected
