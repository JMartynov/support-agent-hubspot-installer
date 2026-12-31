"""The real HubSpot, on the maintainer's own account for tests. Started by tests/test_live.py with
the Python of the installed program:

    python live.py ENV_FILE FOLDER

It makes one ticket, plays the setup with it, looks with the doctor, takes everything back and
deletes the ticket. Keys come from ENV_FILE and are never printed; the output holds only codes.
"""

import _thread
import contextlib
import io
import json
import os
import re
import sys
import threading
import time
import traceback
from pathlib import Path

import httpx
from saf_adapter_hs.setup import KEY_ENV, Setup
from saf_adapter_sdk.setup import Access
from saf_setup import cli

SUBJECT = "FAKE installer test, may be deleted"
API = "https://api.hubapi.com"
LINE = re.compile(r"^\s*(?:export )?([A-Z_]+)=(.*)$", re.MULTILINE)
FOUND_SEC = 40
#: Shorter than the limit of the test, so that the ticket is always deleted.
LIMIT_SEC = 200
STOPPED = threading.Event()


def read_env(file: Path) -> dict[str, str]:
    found = LINE.findall(file.read_text(encoding="utf-8"))
    return {name: value.strip().strip("\"'") for name, value in found}


def confirmed_account(folder: Path, number: str) -> Path:
    """HubSpot names this account STANDARD. Its owner confirms here that it is only for tests."""
    file = folder / "account.yaml"
    guard = {
        "allowed_sandbox_portal_ids": [number],
        "forbidden_prod_portal_ids": ["1"],
        "owner_confirmed_test_portal": number,
    }
    file.write_text(json.dumps({"portal_guard": guard}), encoding="utf-8")
    return file


def play(words: list[str], *typed: str) -> tuple[int, str]:
    """What the person sees, both outputs together."""
    keep, sys.stdin = sys.stdin, io.StringIO("".join(f"{t}\n" for t in typed))
    shown = io.StringIO()
    try:
        with contextlib.redirect_stdout(shown), contextlib.redirect_stderr(shown):
            code = cli.main(words)
        if STOPPED.is_set():  # the program itself takes an interrupt for a Ctrl+C of the person
            raise TimeoutError
        return code, shown.getvalue()
    finally:
        sys.stdin = keep


def stop() -> None:
    STOPPED.set()
    _thread.interrupt_main()


def delete(hubspot: httpx.Client, ticket: str, note: Path) -> bool:
    """Only a ticket whose number this program has noted, and only with its own subject."""
    path = f"/crm/v3/objects/tickets/{ticket}"
    found = hubspot.get(path, params={"properties": "subject"})
    is_gone = found.status_code == 404
    if found.status_code == 200 and found.json()["properties"]["subject"] == SUBJECT:
        is_gone = hubspot.delete(path).status_code == 204
    if is_gone:
        note.unlink(missing_ok=True)
    return is_gone


def main() -> dict[str, object]:
    env, folder = read_env(Path(sys.argv[1])), Path(sys.argv[2])
    number = env["HUBSPOT_PORTAL_ID"]
    note = Path(sys.argv[1] + ".live-ticket")
    account = confirmed_account(folder, number)
    key = env["HUBSPOT_SANDBOX_TOKEN"]
    os.environ["SUPPORT_AGENT_HOME"] = str(folder / "home")

    def codes(name: str, **options: Path) -> list[str]:
        settings = {"mode": "live", "token_env": KEY_ENV}
        settings |= {name: str(value) for name, value in options.items()}
        access = Access(settings, {KEY_ENV: env[name]})
        return [f.code for f in Setup(**options).examine(access)] if env.get(name) else []

    result: dict[str, object] = {
        "not_confirmed": codes("HUBSPOT_SANDBOX_TOKEN"),
        "sending_key": codes("HUBSPOT_REPLY_TOKEN", sandbox_config=account),
        "reading_key": codes("HUBSPOT_TICKET_READ_TOKEN", sandbox_config=account),
    }

    class Entry:
        def load(self):
            return lambda: Setup(sandbox_config=account)

    cli.installed = lambda: {"hubspot": Entry()}
    headers = {"Authorization": f"Bearer {key}"}
    with httpx.Client(base_url=API, headers=headers, timeout=20, trust_env=False) as hubspot:
        details = hubspot.get("/account-info/v3/details").json()
        if str(details.get("portalId")) != number:
            return result | {"stopped": "the key belongs to another account"}
        # A note is there only if an earlier run was killed.
        if note.is_file() and not delete(hubspot, note.read_text("utf-8"), note):
            return result | {"stopped": f"delete the ticket named in {note.name} by hand"}
        ticket = ""
        try:
            stage = hubspot.get("/crm/v3/pipelines/tickets").json()["results"][0]
            values = {"subject": SUBJECT, "hs_pipeline": stage["id"]}
            values["hs_pipeline_stage"] = stage["stages"][0]["id"]
            made = hubspot.post("/crm/v3/objects/tickets", json={"properties": values})
            made.raise_for_status()
            ticket = str(made.json()["id"])
            note.write_text(ticket, encoding="utf-8")
            choice = wait_for(ticket, account, key)
            setup = play(["setup", "--without-claude"], "n", key, choice, "y")
            doctor = play(["doctor"])
            log = play(["log"])[1]
            undo = play(["undo"], "y")
            texts = setup[1] + doctor[1] + log + undo[1]
            result |= {
                "setup": setup[0],
                "ready": "Ready" in setup[1],
                "read": "reads a test ticket" in doctor[1],
                "doctor": doctor[0],
                "undo": undo[0],
                "key_shown": key in texts,
                "log_is_clean": not any(x in log for x in (number, SUBJECT, ticket)),
            }
        finally:
            LIMIT.cancel()  # nothing interrupts the deletion
            if ticket:
                result["deleted"] = delete(hubspot, ticket, note)
    return result


def wait_for(ticket: str, account: Path, key: str) -> str:
    """HubSpot's search finds a new ticket only after some seconds."""
    settings = {"mode": "live", "token_env": KEY_ENV, "sandbox_config": str(account)}
    end = time.monotonic() + FOUND_SEC
    while time.monotonic() < end:
        found = Setup(sandbox_config=account).tickets(Access(settings, {KEY_ENV: key}))
        for place, choice in enumerate(found, 1):
            if choice.value == ticket:
                return str(place)
        time.sleep(3)
    raise SystemExit("the new ticket was not found")


LIMIT = threading.Timer(LIMIT_SEC, stop)
LIMIT.daemon = True
LIMIT.start()
try:
    print(json.dumps(main()))
except BaseException as error:  # noqa: BLE001 - its text could hold a key, so only its place
    place = traceback.extract_tb(error.__traceback__)[-1]
    where = f"{type(error).__name__} at {Path(place.filename).name}:{place.lineno}"
    print(json.dumps({"stopped": where}))
finally:
    LIMIT.cancel()
