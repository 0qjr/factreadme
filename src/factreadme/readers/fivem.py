import re
from collections.abc import Iterator
from pathlib import Path

from factreadme.files import read_text
from factreadme.manifest import Manifest
from factreadme.repository import normalize_repository
from factreadme.values import clean_text

MANIFEST_FILE = "fxmanifest.lua"
TOKEN = re.compile(
    r"""
    (?P<comment>--\[(?P<level>=*)\[.*?\](?P=level)\]|--[^\n]*)
    |(?P<long_text>\[(?P<text_level>=*)\[.*?\](?P=text_level)\])
    |(?P<text>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')
    |(?P<word>[A-Za-z_]\w*)
    |(?P<symbol>\.\.|[^\s])
    """,
    re.VERBOSE | re.DOTALL,
)
BLOCK_STARTS = {"function", "if", "do", "repeat"}
BLOCK_ENDS = {"end", "until"}
SCRIPT_FIELDS = (
    "shared_script",
    "shared_scripts",
    "client_script",
    "client_scripts",
    "server_script",
    "server_scripts",
)
Token = tuple[str, str]


def read_fivem_manifest(folder: Path) -> Manifest | None:
    source = read_text(folder / MANIFEST_FILE)
    if source is None:
        return None
    fields = parse_fields(source)
    return Manifest(
        name=read_single_value(fields, "name"),
        description=read_single_value(fields, "description"),
        license=read_single_value(fields, "license"),
        repository=normalize_repository(read_single_value(fields, "repository")),
        dependencies=list(dict.fromkeys(list_dependencies(fields))),
    )


def read_single_value(fields: dict[str, list[str]], name: str) -> str | None:
    return next(filter(None, map(clean_text, fields.get(name, []))), None)


def list_dependencies(fields: dict[str, list[str]]) -> Iterator[str]:
    for name in ("dependency", "dependencies"):
        yield from filter(None, map(clean_text, fields.get(name, [])))
    for name in SCRIPT_FIELDS:
        for path in fields.get(name, []):
            if path.startswith("@") and "/" in path:
                yield path[1:].split("/")[0]


def parse_fields(source: str) -> dict[str, list[str]]:
    tokens = tokenize(source)
    fields: dict[str, list[str]] = {}
    depth = 0
    position = 0
    while position < len(tokens):
        kind, value = tokens[position]
        position += 1
        if kind != "word":
            continue
        if value in BLOCK_STARTS:
            depth += 1
        elif value in BLOCK_ENDS:
            depth -= 1
        elif depth == 0:
            values, position = read_field_values(tokens, position)
            fields.setdefault(value, []).extend(values)
    return fields


def tokenize(source: str) -> list[Token]:
    tokens = []
    for match in TOKEN.finditer(source):
        kind = match.lastgroup
        if match["comment"] is not None:
            continue
        if match["long_text"] is not None:
            margin = len(match["text_level"]) + 2
            tokens.append(("text", match["long_text"][margin:-margin]))
        elif kind == "text":
            tokens.append(("text", re.sub(r"\\(.)", r"\1", match["text"][1:-1])))
        else:
            tokens.append((kind, match[kind]))
    return [*tokens, ("symbol", "")]


def read_field_values(tokens: list[Token], position: int) -> tuple[list[str], int]:
    if tokens[position] == ("symbol", "("):
        position += 1
    kind, value = tokens[position]
    if kind == "text":
        is_computed = tokens[position + 1] == ("symbol", "..")
        return ([] if is_computed else [value]), position + 1
    if (kind, value) == ("symbol", "{"):
        return read_list(tokens, position + 1)
    return [], position


def read_list(tokens: list[Token], position: int) -> tuple[list[str], int]:
    values = []
    depth = 1
    while depth > 0 and position < len(tokens) - 1:
        kind, value = tokens[position]
        if kind == "text" and depth == 1 and is_plain_item(tokens, position):
            values.append(value)
        elif kind == "symbol":
            depth += {"{": 1, "}": -1}.get(value, 0)
        position += 1
    return values, position


def is_plain_item(tokens: list[Token], position: int) -> bool:
    before = tokens[position - 1]
    after = tokens[position + 1]
    return before in (("symbol", "{"), ("symbol", ","), ("symbol", ";")) and after in (
        ("symbol", "}"),
        ("symbol", ","),
        ("symbol", ";"),
    )
