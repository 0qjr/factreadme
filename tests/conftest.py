import shutil
from collections.abc import Callable
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"
CopyFixture = Callable[[str], Path]
CreateProject = Callable[[dict[str, str]], Path]


@pytest.fixture
def copy_fixture(tmp_path: Path) -> CopyFixture:
    return lambda name: Path(shutil.copytree(FIXTURES / name, tmp_path / name))


@pytest.fixture
def create_project(tmp_path: Path) -> CreateProject:
    def create(files: dict[str, str]) -> Path:
        folder = tmp_path / "sample"
        folder.mkdir()
        for name, content in files.items():
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        return folder

    return create
