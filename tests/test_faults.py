"""Everything that can stand in the way between the computer and HubSpot, each once. Every report
says what is wrong and what to do, and the program goes on as soon as it is solved.

    python -m pytest -m clean tests/test_faults.py
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import pytest

from place import Here, Place, Ubuntu
from world import GOOD, KEY, OTHER_KEY, RIGHTS, TYPED, World, fails, problems, works

pytestmark = pytest.mark.clean
CONFIG = f"{Place.OFFICE}/settings/saf.yaml"
POLICY = f"{Place.OFFICE}/settings/policy.yaml"


@pytest.fixture(scope="module", autouse=True)
def connected(world: World) -> None:
    """A working installation, which each test breaks."""
    world.place.delete(Place.OFFICE)
    world.hubspot()
    works(world.setup())
    world.place.copy(Place.OFFICE, "saved")


@pytest.fixture(autouse=True)
def untouched(world: World) -> Iterator[None]:
    world.requests()
    yield
    world.hubspot()
    world.place.copy("saved", Place.OFFICE)


def is_named(found: dict[str, str], what: str, advice: str) -> bool:
    return any(what in text and advice in found[text] for text in found)


# What is different in HubSpot -> what is said, what to do.
ACCOUNTS: dict[str, tuple[dict[str, Any], str, str]] = {
    "key_unknown": ({"key": OTHER_KEY}, "HubSpot does not know this key", "90 days"),
    "real_account": ({"kind": "STANDARD"}, "belongs to a real account", "Choose your test account"),
    "developer_account": (
        {"kind": "APP_DEVELOPER"},
        "belongs to an account for app developers",
        "Choose your test account",
    ),
    "account_kind_unknown": ({"kind": "NEW"}, "does not name the kind", "does not guess"),
}


@pytest.mark.parametrize("code", ACCOUNTS)
def test_a_wrong_account_is_never_read(world: World, code: str) -> None:
    changes, what, advice = ACCOUNTS[code]
    world.place.delete(Place.OFFICE)
    world.hubspot(**changes)

    text = fails(world.setup("n", KEY, "n", "n"))

    assert is_named(problems(text), what, advice), text
    assert "nothing was stored" in text
    assert set(world.requests()) == {"GET /account-info/v3/details"}
    assert world.place.files(f"{Place.OFFICE}/settings") == []


@pytest.mark.parametrize("right", RIGHTS)
def test_each_missing_right_is_named(world: World, right: str) -> None:
    world.hubspot(rights=[name for name in RIGHTS if name != right])

    found = problems(fails(world.place.run("doctor")))

    assert is_named(found, f"The key lacks these rights: {right}", "The key stays the same")


def test_a_key_that_can_write_to_customers(world: World) -> None:
    world.hubspot(rights=[*RIGHTS, "conversations.write"])

    found = problems(fails(world.place.run("doctor")))

    assert is_named(found, "can write to customers", "Take the right 'conversations.write' away")


# What HubSpot or the network does -> what is said, what to do.
FAULTS = {
    "limit_day": ("no more requests today", "Try again tomorrow"),
    "limit_short": ("too many requests in ten seconds", "Wait a minute"),
    "hubspot_error": ("reports an internal error", "status.hubspot.com"),
    "strange_refusal": ("a reason that this program does not know: 403", "report it"),
    "unexpected_answer": ("does not come from HubSpot", "Ask your IT"),
    "timeout": ("took too long to answer", "Try again in a minute"),
    "certificate": ("is not trusted by this computer", "Never switch the check off"),
}


@pytest.mark.parametrize("code", FAULTS)
def test_a_fault_on_the_way_to_hubspot(world: World, code: str) -> None:
    world.hubspot(fault=code)

    found = problems(fails(world.place.run("doctor")))

    assert is_named(found, *FAULTS[code]), found
    assert len(found) == 1, "what only follows from the first problem is not shown"


def test_nobody_answers_at_this_address(world: World) -> None:
    world.place.stop_hubspot()
    try:
        found = problems(fails(world.place.run("doctor")))
    finally:
        world.place.start_hubspot()

    assert is_named(found, "HubSpot cannot be reached", "firewall"), found  # no_connection


def test_the_name_is_not_found(world: World) -> None:
    if not isinstance(world.place, Here):
        pytest.skip("without its own address the real HubSpot would be asked")
    world.place.write("hubspot/unknown", "")
    try:
        found = problems(fails(world.place.run("doctor")))
    finally:
        world.place.delete("hubspot/unknown")

    assert is_named(found, "api.hubapi.com was not found", "is online"), found  # host_unknown


def test_a_key_of_another_account_is_not_used(world: World) -> None:
    world.hubspot(portal="1000009")

    found = problems(fails(world.place.run("doctor")))

    assert is_named(found, "another HubSpot account than before", "support-agent"), found
    assert "other_helpdesk" in world.place.read(f"{Place.OFFICE}/log/setup.log")


def test_the_authority_of_the_company_solves_it(world: World) -> None:
    """With the certificates of the operating system, as for a real person."""
    world.place.write("hubspot/system-store", "")
    world.hubspot(fault="certificate")
    try:
        text = works(world.place.run("doctor --fix", world.place.path("hubspot/company.pem")))
    finally:
        world.place.delete("hubspot/system-store")

    assert "Everything works" in text or "Repaired." in text
    assert "company.pem" in world.place.read(CONFIG)


def test_a_refused_key_is_not_stored(world: World) -> None:
    keys = f"{Place.OFFICE}/settings/keys.json"
    world.hubspot(key=OTHER_KEY, rights=[*RIGHTS, "conversations.write"])

    text = fails(world.place.run("doctor --fix", "y", OTHER_KEY, "n"))

    assert is_named(problems(text), "can write to customers", "Take the right")
    assert KEY in world.place.read(keys) and OTHER_KEY not in world.place.read(keys)


def test_a_wrong_setting(world: World) -> None:
    settings = world.place.read(CONFIG)
    world.place.write(CONFIG, settings.replace("    token_env:", "    tiemout: 1\n    token_env:"))

    found = problems(fails(world.place.run("doctor")))

    assert is_named(found, "holds a value that does not fit: tiemout", "run the setup")
    works(world.setup(*TYPED[:3]))
    works(world.place.run("doctor"))


def test_the_binding_to_the_test_account_was_deleted(world: World) -> None:
    settings = world.place.read(CONFIG)
    world.place.write(CONFIG, settings.replace("    test_account_id: '1000001'\n", ""))

    found = problems(fails(world.place.run("doctor")))

    assert is_named(found, "lacks a setting that the setup wrote: test_account_id", "setup")
    works(world.setup("y", "1"))  # "settings_lost"
    assert "test_account_id" in world.place.read(CONFIG)


def test_a_replaced_key_is_asked_again(world: World) -> None:
    world.hubspot(key=OTHER_KEY)

    text = works(world.place.run("doctor --fix", "y", "hello", "pat-eu1-short", OTHER_KEY))

    assert "This is no service key" in text and "The key is not complete" in text
    assert "hello" not in text and OTHER_KEY not in text
    works(world.place.run("doctor"))


@pytest.mark.parametrize(
    ("part", "what"),
    [
        ("/crm/v3/objects/tickets/search", "the tickets cannot be read"),
        ("/crm/v3/pipelines/tickets", "the statuses cannot be read"),
    ],
)
def test_hubspot_stops_answering_in_the_middle(world: World, part: str, what: str) -> None:
    world.place.delete(Place.OFFICE)
    world.hubspot(fault="hubspot_error", fault_at=part)

    text = fails(world.setup(*TYPED))

    assert what in text and "nothing was stored" in text
    assert world.place.files(f"{Place.OFFICE}/settings") == []


# what is broken, what is said, what to do, whether "doctor --fix" repairs it alone
FILES: dict[str, tuple[str, str | None, str, str, bool]] = {
    "settings_missing": (CONFIG, None, "saf.yaml is missing", "setup", False),
    "settings_broken": (CONFIG, "[", "saf.yaml cannot be read", "setup", False),
    "policy_missing": (POLICY, None, "missing", "doctor --fix", True),
    "policy_broken": (POLICY, "[", "valid YAML", "Correct", False),
    "workspace_changed": (
        f"{Place.OFFICE}/workspace/.claude/settings.json",
        "{}",
        "folder for Claude was changed",
        "doctor --fix",
        True,
    ),
    "key_missing": (
        f"{Place.OFFICE}/settings/keys.json",
        None,
        "The key is not on this computer any more",
        "Type it again",
        False,
    ),
}


@pytest.mark.parametrize("code", FILES)
def test_damaged_files(world: World, code: str) -> None:
    file, content, what, advice, is_repaired = FILES[code]
    world.place.delete(file)
    if content is not None:
        world.place.write(file, content)

    text = fails(world.place.run("doctor"))

    assert what in text and advice in text, text
    if is_repaired:
        assert "Repaired." in works(world.place.run("doctor --fix"))
        works(world.place.run("doctor"))


def test_the_test_ticket_is_gone(world: World) -> None:
    settings = world.place.read(CONFIG)
    assert "- '1'" in settings
    world.place.write(CONFIG, settings.replace("- '1'", "- '999999'"))

    found = problems(fails(world.place.run("doctor")))

    assert is_named(found, "test ticket cannot be opened", "choose another one"), found


def test_the_input_ends_in_the_middle(world: World) -> None:
    world.place.delete(Place.OFFICE)

    text = fails(world.setup("n"))

    assert "setup" in text.split("Next: ")[1]
    assert world.place.files(f"{Place.OFFICE}/settings") == []


def test_a_command_before_the_setup(world: World) -> None:
    world.place.delete(Place.OFFICE)

    for command in ("doctor", "start", "undo"):
        text = fails(world.place.run(command))
        assert "nothing is set up yet" in text and " setup" in text


def test_an_account_without_tickets(world: World) -> None:
    """Connected, but honest: Claude can open nothing yet."""
    world.place.delete(Place.OFFICE)
    world.hubspot()
    text = works(world.setup("n", KEY, "", "y"))

    assert "Connected, but not ready" in text and "Next: " in text


def test_claude_is_not_installed(world: World) -> None:
    if isinstance(world.place, Here):
        pytest.skip("this computer may have Claude Code")
    text = fails(world.place.run("start"))

    assert "Claude Code is not installed" in text and "https://code.claude.com" in text
    assert GOOD["portal"] not in text


def test_an_old_claude(world: World) -> None:
    """claude_too_old"""
    if not isinstance(world.place, Ubuntu):
        pytest.skip("this computer may have Claude Code")
    world.place.write("old/claude", "#!/bin/sh\necho 2.1.294\n")

    for command in ("doctor", "start"):
        text = fails(world.place.run_with("old", command))
        assert "too old to keep to the support tools" in text and "claude update" in text


def test_the_doctor_warns_but_ends_well(world: World) -> None:
    """Nothing is broken, but the person should know it."""
    text = works(world.place.run("doctor"))

    assert problems(text) == {}
    warning = text.split("The key could change tickets")[1]  # key_can_change_tickets
    assert "Use the key for nothing else" in warning
    if not isinstance(world.place, Here):  # this computer may have Claude Code
        assert "  !   The command 'claude' was not found" in text  # claude_missing


def test_the_doctor_says_that_no_ticket_was_chosen(world: World) -> None:
    world.place.delete(Place.OFFICE)
    works(world.setup("n", KEY, "", "y"))

    text = works(world.place.run("doctor"))  # no_test_ticket

    assert problems(text) == {}
    assert "  !   No test ticket is chosen" in text
