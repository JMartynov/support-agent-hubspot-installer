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
        # Everything lies in the folder that is removed at the end, also the file with the key.
        words = [str(place.python), str(HERE / "live.py"), str(ENV), str(place.folder)]
        done = subprocess.run(
            words,
            env=place.environment(),
            capture_output=True,
            encoding="utf-8",
            timeout=280,
            check=False,
        )
        lines = done.stdout.splitlines()  # never in an "assert": it could hold a key
        found = json.loads(lines[-1]) if lines else {"stopped": "no output"}
        if "stopped" in found:
            pytest.fail(f"live.py stopped: {found['stopped']}", pytrace=False)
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
