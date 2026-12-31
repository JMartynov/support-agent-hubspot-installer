from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

import build
from place import Here, Place, Ubuntu
from world import World


@pytest.fixture(scope="session")
def package() -> Path:
    folder = build.DIST / f"{build.NAME}-{build.SOURCES['version']}"
    if not (folder / "SHA256SUMS").is_file():
        pytest.skip("build the package first: python build.py")
    return folder


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--system", default="here", choices=["here", "ubuntu"])
    parser.addoption(
        "--folder",
        type=Path,
        help="install into this folder and keep it, so that the next run starts at once",
    )


@pytest.fixture(scope="session")
def place(
    request: pytest.FixtureRequest, package: Path, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[Place]:
    kept: Path | None = request.config.getoption("--folder")
    place: Place
    if request.config.getoption("--system") == "ubuntu":
        kept, place = None, Ubuntu(f"test-{os.getpid()}", package)
    else:
        place = Here(kept.resolve() if kept else tmp_path_factory.mktemp("place"), package)
    try:
        World(place).hubspot()
        if not (kept and place.files(Place.HOME)):
            place.install()
        place.start_hubspot()
        yield place
    finally:
        place.stop_hubspot()
        if not kept:
            place.remove()


@pytest.fixture(scope="session")
def world(place: Place) -> World:
    return World(place)
