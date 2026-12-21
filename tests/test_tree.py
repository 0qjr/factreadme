from factreadme.files import walk_files
from factreadme.languages import detect_languages
from factreadme.tree import MAXIMUM_ENTRIES, draw_tree


def test_tree_respects_nested_ignore_files(create_project):
    folder = create_project(
        {
            ".gitignore": "*.log\n!\nbroken\\\nbuild/\n",
            "app/.gitignore": "!keep.log\nsecret.txt\n",
            "app/keep.log": "",
            "app/other.log": "",
            "app/secret.txt": "",
            "app/deep/file.txt": "",
            "build/output.txt": "",
            "node_modules/package/index.js": "",
            "environment/pyvenv.cfg": "",
            "README.md": "",
        }
    )

    assert draw_tree(folder) == [
        "├── app/",
        "│   ├── deep/",
        "│   ├── .gitignore",
        "│   └── keep.log",
        "└── .gitignore",
    ]


def test_rules_of_the_enclosing_repository_apply(create_project):
    folder = create_project(
        {
            ".git/info/exclude": "notes.md\n",
            ".gitignore": "/packages/one/generated/\n",
            "packages/one/generated/file.txt": "",
            "packages/one/notes.md": "",
            "packages/one/main.py": "",
        }
    )

    assert draw_tree(folder / "packages/one") == ["└── main.py"]


def test_long_folders_are_shortened(create_project):
    folder = create_project({f"file{number:02}.txt": "" for number in range(MAXIMUM_ENTRIES + 5)})
    lines = draw_tree(folder)

    assert len(lines) == MAXIMUM_ENTRIES
    assert lines[-1] == "└── ... (+6)"


def test_languages_are_sorted_by_size_without_foreign_code(create_project):
    folder = create_project(
        {
            "main.py": "x" * 50,
            "style.css": "x" * 90,
            "library.min.js": "x" * 900,
            "tests/fixtures/file.lua": "x" * 900,
            "vendor/file.go": "x" * 900,
            "empty.rb": "",
        }
    )

    assert detect_languages(folder) == ["CSS", "Python"]
    assert len(list(walk_files(folder))) == 6
