import json
import re
import string
from importlib.resources import files

import pytest

from factreadme import __version__
from factreadme.cli import main


def test_readme_is_printed_without_writing(copy_fixture, capsys):
    folder = copy_fixture("python")

    assert main([str(folder), "--lang", "fr"]) == 0
    assert "## Utilisation" in capsys.readouterr().out
    assert not (folder / "README.md").exists()


def test_existing_readme_needs_force(copy_fixture, capsys):
    folder = copy_fixture("node")
    readme = folder / "README.md"

    assert main([str(folder), "--write"]) == 0
    readme.write_text("mine", encoding="utf-8")
    assert main([str(folder), "--write", "--lang", "en"]) == 2
    assert "--force" in capsys.readouterr().err
    assert readme.read_text(encoding="utf-8") == "mine"
    assert main([str(folder), "--write", "--force"]) == 0
    assert "photo-wall" in readme.read_text(encoding="utf-8")


def test_translated_readme_is_never_replaced(copy_fixture):
    folder = copy_fixture("node")
    translated = folder / "README.fr.md"
    translated.write_text("traduit", encoding="utf-8")

    assert main([str(folder), "--write", "--force"]) == 0
    assert translated.read_text(encoding="utf-8") == "traduit"
    assert (folder / "README.md").exists()


def test_check_exit_codes(copy_fixture, capsys):
    folder = copy_fixture("node")

    assert main([str(folder), "--check"]) == 2
    assert main([str(folder), "--write"]) == 0
    assert main([str(folder), "--check"]) == 0
    (folder / "README.fr.md").write_text("`pnpm run gone`", encoding="utf-8")
    capsys.readouterr()
    assert main([str(folder), "--check", "--lang", "en"]) == 1
    assert capsys.readouterr().out == (
        'README.fr.md:1  The script "gone" does not exist in package.json.\n'
    )


@pytest.mark.parametrize("arguments", [["--force"], ["--write", "--check"], ["--lang", "de"]])
def test_invalid_options_are_refused(arguments):
    with pytest.raises(SystemExit) as error:
        main(arguments)
    assert error.value.code == 2


def test_missing_folder_and_invalid_file_are_explained(create_project, capsys):
    folder = create_project({"package.json": "{"})

    assert main([str(folder / "gone"), "--lang", "en"]) == 2
    assert main([str(folder), "--lang", "en"]) == 2
    assert re.search(r"Folder not found.*\nInvalid file.*package\.json", capsys.readouterr().err)


def test_version(capsys):
    with pytest.raises(SystemExit):
        main(["--version"])
    assert capsys.readouterr().out == f"factreadme {__version__}\n"


def test_languages_have_the_same_messages():
    english, french = (
        json.loads((files("factreadme") / "locales" / f"{language}.json").read_text("utf-8"))
        for language in ("en", "fr")
    )

    assert english.keys() == french.keys()
    for key, message in english.items():
        assert list_fields(message) == list_fields(french[key])


def list_fields(message: str) -> set[str | None]:
    return {field for _, field, _, _ in string.Formatter().parse(message)} - {None}
