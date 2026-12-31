"""An emulated HubSpot and the computer of a support engineer, as the tests see them."""

from __future__ import annotations

import json
import re
from typing import Any

from place import Done, Place

SUBJECT = "FAKE Cannot connect after the update"
RIGHTS = (
    *("conversations.read", "sales-email-read", "crm.objects.tickets.write"),
    *(
        f"crm.objects.{name}.read"
        for name in ["tickets", "contacts", "companies", "deals", "owners"]
    ),
)
#: Made here, so that no file holds something that looks like a key.
KEY, OTHER_KEY = ("pat-eu1-" + "-".join((c * 8, c * 4, c * 4, c * 4, c * 12)) for c in "ab")
GOOD: dict[str, Any] = {
    "portal": "1000001",
    "kind": "DEVELOPER_TEST",
    "key": KEY,
    "rights": RIGHTS,
    "fault": "",
    "fault_at": "/",
    "ticket": {"subject": SUBJECT, "content": "The app does not connect any more."},
}
#: What a person types: no browser, the key, the first ticket, the proposed status.
TYPED = ("n", KEY, "1", "y")
#: A problem on the screen: a sign, the text, and on the next line what to do. After a question it
#: stands in the same line, because typed text is not shown here.
PROBLEM = re.compile(r"(?:^| )  X   (.+)\n((?: {6,}.+\n?)+)", re.MULTILINE)


class World:
    def __init__(self, place: Place) -> None:
        self.place = place

    def hubspot(self, **changes: Any) -> None:
        """How HubSpot is from now on: everything is right, except ``changes``."""
        self.place.write("hubspot/state.json", json.dumps(GOOD | changes))

    def requests(self) -> list[str]:
        """What HubSpot was asked since the last call."""
        if "requests.txt" not in self.place.files("hubspot"):
            return []
        text = self.place.read("hubspot/requests.txt")
        self.place.delete("hubspot/requests.txt")
        return text.splitlines()

    def setup(self, *typed: str) -> Done:
        return self.place.run("setup --without-claude", *(typed or TYPED))


def hidden(text: str) -> str:
    return text.replace(KEY, "pat-***").replace(OTHER_KEY, "pat-***")


def works(done: Done) -> str:
    assert done.code == 0, hidden(done.text)
    return done.text


def fails(done: Done) -> str:
    """It stopped, and said what to do. Never with the words of a programmer."""
    text = hidden(done.text)
    assert done.code == 1, text
    assert "Next: " in text or problems(text), text
    for word in ("Traceback", "Fatal error", "Stack trace", "No such file", "command not found"):
        assert word not in text, text
    return done.text


def problems(text: str) -> dict[str, str]:
    """What is wrong -> what to do."""
    found = {what: " ".join(advice.split()) for what, advice in PROBLEM.findall(text)}
    signs = set(re.findall(r"(?:^| )  X   (.+)$", text, re.MULTILINE))
    assert signs == set(found) and all("-> " in advice for advice in found.values()), (
        f"a problem without a next step:\n{hidden(text)}"
    )
    return found
