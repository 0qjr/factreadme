import re
from dataclasses import dataclass
from typing import Literal

SPECIAL_CHARACTERS = re.compile(r"([\\`*\[\]<>])|(?<!\w)(_)|(_)(?!\w)|^([#+-])(?=\s)")
FENCE = re.compile(r"\s*(`{3,}|~{3,})\s*([\w-]*)")
DOCUMENT_LANGUAGES = ("markdown", "md")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
LINK_TARGET = re.compile(r"\]\(\s*<?([^\s)>]+)")


@dataclass(frozen=True)
class Excerpt:
    line: int
    kind: Literal["block", "span", "link", "text"]
    text: str


def escape_text(text: str) -> str:
    return SPECIAL_CHARACTERS.sub(r"\\\g<0>", text)


def format_code(text: str) -> str:
    longest_run = max(map(len, re.findall(r"`+", text)), default=0)
    fence = "`" * (longest_run + 1)
    padding = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{fence}{padding}{text}{padding}{fence}"


def format_cell(text: str) -> str:
    return format_code(text).replace("|", "\\|")


def format_block(lines: list[str]) -> str:
    return "\n".join(["```", *lines, "```"])


def list_excerpts(document: str) -> list[Excerpt]:
    excerpts = []
    fence = None
    is_example = False
    for number, line in enumerate(document.splitlines(), start=1):
        marker = FENCE.match(line)
        if fence is None and marker:
            fence = marker[1]
            is_example = marker[2].lower() in DOCUMENT_LANGUAGES
        elif fence is not None and marker and line.strip().startswith(fence):
            fence = None
        elif fence is not None:
            excerpts.extend([] if is_example else [Excerpt(number, "block", line)])
        else:
            excerpts.extend(read_text_line(number, line))
    return excerpts


def read_text_line(number: int, line: str) -> list[Excerpt]:
    spans = [Excerpt(number, "span", match[2].strip()) for match in CODE_SPAN.finditer(line)]
    text = CODE_SPAN.sub("", line)
    links = [Excerpt(number, "link", target) for target in LINK_TARGET.findall(text)]
    return [Excerpt(number, "text", line), *spans, *links]
