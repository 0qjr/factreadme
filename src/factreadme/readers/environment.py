import re
from pathlib import Path

from factreadme.files import read_text

EXAMPLE_FILE = ".env.example"
ASSIGNED_NAME = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=", re.MULTILINE)


def read_variable_names(folder: Path) -> list[str]:
    names = ASSIGNED_NAME.findall(read_text(folder / EXAMPLE_FILE) or "")
    return list(dict.fromkeys(names))
