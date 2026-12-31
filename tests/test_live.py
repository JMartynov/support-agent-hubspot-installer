"""The real HubSpot. Only with the maintainer's .env in this folder, started by a person.

python -m pytest -m live
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from place import HERE, Here

pytestmark = pytest.mark.live
ENV = HERE.parent / ".env"


def test_the_way_on_the_real_hubspot(package: Path, tmp_path: Path) -> None:
    if not ENV.is_file():
        pytest.skip("no .env with the keys of a test account")
    place = Here(tmp_path / "place", package)
    try:
        place.install()
        done = subprocess.run(
            [str(place.python), str(HERE / "live.py"), str(ENV), str(tmp_path)],
            env=place.environment(), capture_output=True,
            encoding="utf-8", timeout=280, check=False,
        )  # fmt: skip
        assert done.returncode == 0, "live.py stopped; its text is not shown, it could hold a key"
        found = json.loads(done.stdout.splitlines()[-1])
    finally:
        place.remove()

    assert found.pop("not_confirmed") == ["real_account"]
    assert found.pop("sending_key") in (["can_send"], [])
    assert found.pop("reading_key") in (["right_missing"], [])
    assert found == {
        "setup": 0,
        "ready": True,
        "read": True,
        "doctor": 0,
        "undo": 0,
        "key_shown": False,
        "log_is_clean": True,
        "deleted": True,
    }
