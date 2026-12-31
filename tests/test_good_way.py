"""The whole way with nothing missing: set up, look, set up again, take back.

python -m pytest -m clean                      on this computer
python -m pytest -m clean --system ubuntu      on an empty Ubuntu in Docker
"""

from __future__ import annotations

import json

import pytest

from place import Place
from world import GOOD, KEY, SUBJECT, TYPED, World, works

pytestmark = pytest.mark.clean


@pytest.fixture(scope="module", autouse=True)
def start(world: World) -> None:
    world.place.delete(Place.OFFICE)
    world.hubspot()
    world.requests()


def test_the_setup_connects_and_reads_a_ticket(world: World) -> None:
    text = works(world.setup())

    assert "HubSpot test account 1000001 is connected" in text
    assert "reads a test ticket" in text
    assert "Ready" in text and "Triage ticket 1" in text
    assert KEY not in text


def test_the_account_was_asked_first_and_nothing_was_written(world: World) -> None:
    asked = world.requests()

    assert asked[0] == "GET /account-info/v3/details"
    writes = {line for line in asked if not line.startswith("GET") and "/search" not in line}
    writes = {line for line in writes if "/batch/read" not in line}
    # Two requests that HubSpot cannot carry out: they show what the key could do.
    assert writes == {
        "POST /crm/v3/objects/notes",
        "POST /conversations/v3/conversations/threads/1/messages",
    }


def test_the_settings_accept_only_this_account(world: World) -> None:
    settings = world.place.read(f"{Place.OFFICE}/settings/saf.yaml")

    assert "test_account_id: '1000001'" in settings
    assert "ticket_replies" not in settings and "ticket_changes" not in settings


def test_the_statuses_are_stored_as_the_person_chose(world: World) -> None:
    policy = world.place.read(f"{Place.OFFICE}/settings/policy.yaml")

    assert "waiting_client_statuses" in policy


def test_the_key_is_only_in_its_own_place(world: World) -> None:
    """This installation uses the file for computers without a password store."""
    place = world.place
    assert KEY in place.read(f"{Place.OFFICE}/settings/keys.json")
    for name in ("settings/saf.yaml", "settings/policy.yaml", "log/setup.log"):
        assert KEY not in place.read(f"{Place.OFFICE}/{name}"), name
    for name in (".mcp.json", ".claude/settings.json", "README.md"):
        assert KEY not in place.read(f"{Place.OFFICE}/workspace/{name}"), name


def test_the_log_tells_no_secrets(world: World) -> None:
    text = works(world.place.run("log"))

    for secret in (KEY, GOOD["portal"], SUBJECT):
        assert secret not in text


def test_claude_gets_only_support_tools(world: World) -> None:
    settings = json.loads(world.place.read(f"{Place.OFFICE}/workspace/.claude/settings.json"))

    assert {"Bash", "Read", "Write", "WebFetch"} <= set(settings["permissions"]["deny"])


def test_the_doctor_is_content(world: World) -> None:
    assert "Everything works" in works(world.place.run("doctor"))


def test_a_second_setup_asks_only_for_tickets(world: World) -> None:
    text = works(world.setup("y", "1"))

    assert "Your rules stay as they are." in text


def test_everything_can_be_taken_back(world: World) -> None:
    text = works(world.place.run("undo", "y"))

    assert "open the key and delete it" in text
    assert world.place.files(Place.OFFICE) == []
    works(world.setup(*TYPED))
