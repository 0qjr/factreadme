import re
from pathlib import Path

from factreadme.files import read_text

DOCKERFILE = "Dockerfile"
STAGE = re.compile(r"^\s*FROM\s", re.IGNORECASE | re.MULTILINE)
EXPOSED_PORTS = re.compile(r"^\s*EXPOSE\s+(.+)$", re.IGNORECASE | re.MULTILINE)
PORT = re.compile(r"(\d{1,5})(/udp|/tcp)?", re.IGNORECASE)


def read_docker_commands(folder: Path, project_name: str) -> list[str]:
    source = read_text(folder / DOCKERFILE)
    if source is None:
        return []
    image = build_image_name(project_name)
    ports = "".join(f"-p {port} " for port in list_ports(source))
    return [f"docker build -t {image} .", f"docker run {ports}{image}"]


def build_image_name(project_name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", project_name.lower()).strip("-") or "app"


def list_ports(source: str) -> list[str]:
    final_stage = STAGE.split(source)[-1]
    values = [value for line in EXPOSED_PORTS.findall(final_stage) for value in line.split()]
    matches = filter(None, map(PORT.fullmatch, values))
    return [
        f"{match[1]}:{match[1]}{'/udp' if (match[2] or '').lower() == '/udp' else ''}"
        for match in matches
    ]
