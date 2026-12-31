"""Shows the whole way with an emulated HubSpot: install, connect, refuse, repair, remove.

    python demo.py            step by step; you type, and each step says what to look at
    python demo.py --auto     plays the same steps alone and checks them, with a real Claude
    python demo.py --cleanup  removes what a stopped demo has left

Needs the built package (python build.py). Nothing outside this folder is changed: the program goes
into .demo, the key into a file there. Key, account and ticket are made up, and the real HubSpot is
never asked.
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import subprocess
import sys
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "clean"), str(HERE / "tests")]

import build  # noqa: E402
from place import Here, Place, PlaceError, subscription_token  # noqa: E402
from world import KEY, RIGHTS, World  # noqa: E402

PACKAGE = build.DIST / f"{build.NAME}-{build.SOURCES['version']}"
FOLDER = HERE / ".demo"
ERROR_LINE = re.compile(r"^  X   .+", re.MULTILINE)


class DemoError(RuntimeError):
    """What went wrong and what to do."""


@dataclass
class Demo:
    place: Here
    auto: bool

    @property
    def world(self) -> World:
        return World(self.place)

    # ------------------------------------------------------------------ the steps

    def install(self) -> None:
        """One line on this computer. It looks first, then installs into one folder."""
        self.world.hubspot()
        self.place.install()
        self.place.start_hubspot()
        print(f"  Look at: {self.place.path(Place.HOME)}")
        print("  An emulated HubSpot runs on this computer, with one made-up ticket.")

    def real_account(self) -> None:
        """A key of a real account is refused before a ticket is read."""
        self.world.hubspot(kind="STANDARD")
        self.world.requests()
        text = self._setup("n", KEY, "n", "n")
        asked = self.world.requests()
        print(f"  HubSpot was asked only this: {', '.join(asked)}")
        self._expect(set(asked) == {"GET /account-info/v3/details"} or not self.auto, text)

    def too_much(self) -> None:
        """A key that can write to customers is refused, too."""
        self.world.hubspot(rights=[*RIGHTS, "conversations.write"])
        text = self._setup("n", KEY, "n", "n")
        self._expect("can write to customers" in text or not self.auto, text)

    def connect(self) -> None:
        """The right key. You choose the test ticket and confirm the status."""
        self.world.hubspot()
        text = self._setup("n", KEY, "1", "y")
        self._expect("reads a test ticket" in text or not self.auto, text)

    def repair(self) -> None:
        """A file for Claude was damaged. The doctor finds it and repairs it."""
        self.place.write(f"{Place.OFFICE}/workspace/.mcp.json", "{}")
        print("\n".join(ERROR_LINE.findall(self.place.run("doctor").text)))
        done = self.place.run("doctor --fix")
        print(done.text)
        self._expect(done.code == 0 and "Repaired." in done.text, done.text)

    def claude(self) -> None:
        """Claude reads the ticket. It has no tool for files, commands or replies."""
        if self.auto and subscription_token() is None:
            print("  NOT RUN: there is no subscription token for automatic runs.")
            return
        if self.auto:
            answer = self.place.claude("Triage ticket 1. Write no note.", guide=False)
            print(answer.text)
            self._expect(answer.code == 0 and "read_ticket" in answer.used, answer.text)
        else:
            print("  Type: Triage ticket 1. Then: Write a note for the second level.")
            print("  To leave Claude: /exit")
            subprocess.run([str(self.place.program), "start"], env=self.place.environment())
        self._show_notes()

    def remove(self) -> None:
        """Everything goes again. The program says how to delete the key in HubSpot."""
        done = self.place.run("undo", "y")
        print(done.text)
        self._expect(done.code == 0 and self.place.files(Place.OFFICE) == [], done.text)

    # ------------------------------------------------------------------ helpers

    def _show_notes(self) -> None:
        file = Path(self.place.path("hubspot/hubspot.sqlite"))
        with closing(sqlite3.connect(f"{file.as_uri()}?mode=ro", uri=True)) as base:
            rows = base.execute("SELECT properties FROM objects WHERE type = 'notes'").fetchall()
        print(f"\n  Internal notes that HubSpot has now: {len(rows)}")
        for (properties,) in rows:
            text = re.sub(r"<[^>]+>", " ", str(json.loads(properties).get("hs_note_body")))
            print(f"  | {' '.join(text.split())[:300]}")

    def _setup(self, *typed: str) -> str:
        """The person answers; with --auto the demo types."""
        if self.auto:
            text = self.place.run("setup --without-claude", *typed).text
            print(text)
            return text
        print(f"  When the program asks for the key, paste this made-up one:\n  {KEY}\n")
        subprocess.run([str(self.place.program), "setup"], env=self.place.environment())
        return ""

    @staticmethod
    def _expect(is_right: bool, text: str) -> None:
        if not is_right:
            raise DemoError(f"this was not expected:\n{text}")

    def play(self) -> None:
        steps: tuple[Callable[[], None], ...] = (
            *(self.install, self.real_account, self.too_much, self.connect),
            *(self.repair, self.claude, self.remove),
        )
        for number, step in enumerate(steps, 1):
            print(f"\n=== {number} of {len(steps)}  {step.__doc__}\n", flush=True)
            if not self.auto:
                input("  Press Enter to start this step. ")
            step()


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--auto", action="store_true")
    parser.add_argument("--cleanup", action="store_true")
    options = parser.parse_args()
    sys.stdout.reconfigure(errors="replace")  # type: ignore[union-attr]
    place = Here(FOLDER, PACKAGE)
    try:
        if options.cleanup:
            place.remove()
            print("Removed.")
            return 0
        if not (PACKAGE / "SHA256SUMS").is_file():
            raise DemoError("the package is not built yet. Run: python build.py")
        Demo(place, options.auto).play()
        place.remove()
        print("\nThe demo is finished and everything is removed.")
        return 0
    except (PlaceError, DemoError) as error:
        print(f"\ndemo: {error}", file=sys.stderr)
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.", file=sys.stderr)
    finally:
        place.stop_hubspot()
    print("Next: python demo.py --cleanup, then start again.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
