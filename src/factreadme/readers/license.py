import re
from pathlib import Path

from factreadme.files import read_text

LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "COPYING")
LICENSE_TEXTS = (
    ("AGPL-3.0", ("gnu affero general public license", "version 3")),
    ("LGPL-3.0", ("gnu lesser general public license", "version 3")),
    ("LGPL-2.1", ("gnu lesser general public license", "version 2.1")),
    ("GPL-3.0", ("gnu general public license", "version 3")),
    ("GPL-2.0", ("gnu general public license", "version 2")),
    ("Apache-2.0", ("apache license", "version 2.0")),
    ("MPL-2.0", ("mozilla public license", "2.0")),
    ("MIT", ("permission is hereby granted, free of charge", "the software is provided")),
    ("ISC", ("permission to use, copy, modify, and/or distribute this software",)),
    ("BSD-3-Clause", ("redistribution and use in source and binary forms", "neither the name")),
    ("BSD-2-Clause", ("redistribution and use in source and binary forms",)),
    ("Unlicense", ("this is free and unencumbered software released into the public domain",)),
    ("CC0-1.0", ("cc0 1.0 universal",)),
)
TITLE_LENGTH = 300


def find_license_file(folder: Path) -> Path | None:
    names = {entry.name.lower(): entry for entry in folder.iterdir() if entry.is_file()}
    return next((names[name.lower()] for name in LICENSE_FILES if name.lower() in names), None)


def identify_license(path: Path) -> str | None:
    text = re.sub(r"\s+", " ", read_text(path) or "").lower()
    for identifier, excerpts in LICENSE_TEXTS:
        searched = text[:TITLE_LENGTH] if excerpts[0].endswith("license") else text
        if all(excerpt in searched for excerpt in excerpts):
            return identifier
    return None
