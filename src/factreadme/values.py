import re

HIDDEN_CHARACTERS = re.compile(r"[\x00-\x1f\x7f-\x9f\u200e\u200f\u202a-\u202e\u2066-\u2069\s]+")


def clean_text(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    return HIDDEN_CHARACTERS.sub(" ", value).strip() or None


def as_table(value: object) -> dict:
    return value if isinstance(value, dict) else {}


def as_texts(value: object) -> list[str]:
    items = value if isinstance(value, list) else []
    return [text for text in map(clean_text, items) if text]
