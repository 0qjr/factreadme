import re

GITHUB_SHORTHAND = re.compile(r"(?:github:)?([\w.-]+/[\w.-]+)")
WEB_ADDRESS = re.compile(r"https://[\w.-]+(?:/[\w.~-]+){2,}")


def normalize_repository(value: str | None) -> str | None:
    if value is None:
        return None
    shorthand = GITHUB_SHORTHAND.fullmatch(value)
    if shorthand:
        return f"https://github.com/{shorthand[1]}"
    address = (
        value.removeprefix("git+")
        .replace("git://", "https://", 1)
        .replace("ssh://git@", "https://", 1)
        .removesuffix("/")
        .removesuffix(".git")
    )
    return address if WEB_ADDRESS.fullmatch(address) else None
