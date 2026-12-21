import argparse
import sys
from collections.abc import Sequence
from io import TextIOWrapper
from pathlib import Path

from factreadme import __version__
from factreadme.check import Difference, check_readme, find_readmes
from factreadme.errors import FactreadmeError
from factreadme.project import read_project
from factreadme.render import render_readme
from factreadme.translation import LANGUAGES, detect_system_language, translate
from factreadme.tree import README_FILE

SUCCESS = 0
DIFFERENCES_FOUND = 1
EXECUTION_ERROR = 2


def select_language(arguments: Sequence[str]) -> str:
    parser = argparse.ArgumentParser(add_help=False, exit_on_error=False)
    parser.add_argument("--lang")
    known, _ = parser.parse_known_args(arguments)
    return known.lang if known.lang in LANGUAGES else detect_system_language()


def build_parser(language: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="factreadme", description=translate(language, "help_description")
    )
    parser.add_argument("path", nargs="?", default=".", help=translate(language, "help_path"))
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--write", action="store_true", help=translate(language, "help_write"))
    action.add_argument("--check", action="store_true", help=translate(language, "help_check"))
    parser.add_argument("--force", action="store_true", help=translate(language, "help_force"))
    parser.add_argument("--lang", choices=LANGUAGES, help=translate(language, "help_language"))
    parser.add_argument("--version", action="version", version=f"factreadme {__version__}")
    return parser


def write_readme(folder: Path, content: str, force: bool) -> Path:
    names = (entry for entry in folder.iterdir() if entry.name.lower() == README_FILE.lower())
    existing = next(names, None)
    if existing and not force:
        raise FactreadmeError("error_readme_exists", path=existing)
    path = existing or folder / README_FILE
    path.write_text(content, encoding="utf-8", newline="\n")
    return path


def check(folder: Path, language: str) -> int:
    readmes = find_readmes(folder)
    if not readmes:
        raise FactreadmeError("error_readme_missing", path=folder)
    project = read_project(folder)
    differences = [item for readme in readmes for item in check_readme(readme, project)]
    for difference in differences:
        print(format_difference(difference, language))
    if differences:
        return DIFFERENCES_FOUND
    print(translate(language, "no_difference", files=", ".join(path.name for path in readmes)))
    return SUCCESS


def format_difference(difference: Difference, language: str) -> str:
    location = f"{difference.file}:{difference.line}" if difference.line else difference.file
    return f"{location}  {translate(language, difference.message_key, **difference.values)}"


def run(language: str, options: argparse.Namespace) -> int:
    folder = Path(options.path)
    if not folder.is_dir():
        raise FactreadmeError("error_folder_missing", path=folder)
    if options.check:
        return check(folder, language)
    content = render_readme(read_project(folder), language)
    if options.write:
        path = write_readme(folder, content, options.force)
        print(translate(language, "readme_written", path=path))
    else:
        print(content, end="")
    return SUCCESS


def prepare_output(stream: TextIOWrapper) -> None:
    encoding = stream.encoding if stream.isatty() else "utf-8"
    stream.reconfigure(encoding=encoding, errors="backslashreplace")


def main(arguments: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        prepare_output(stream)
    given = sys.argv[1:] if arguments is None else arguments
    language = select_language(given)
    parser = build_parser(language)
    options = parser.parse_args(given)
    if options.force and not options.write:
        parser.error(translate(language, "error_force_alone"))
    try:
        return run(language, options)
    except FactreadmeError as error:
        print(translate(language, error.message_key, **error.values), file=sys.stderr)
    except OSError as error:
        print(translate(language, "error_system", details=error), file=sys.stderr)
    return EXECUTION_ERROR
