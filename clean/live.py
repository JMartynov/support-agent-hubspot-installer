"""The real HubSpot, on the maintainer's own account for tests. Started by tests/test_live.py with
the Python of the installed program:

    python live.py ENV_FILE FOLDER

It makes one ticket, plays the setup with it, looks with the doctor, takes everything back and
deletes the ticket. Keys come from ENV_FILE and are never printed; the output holds only codes.
"""

import io
import json
import os
import re
import sys
import time
from pathlib import Path

import httpx
from saf_adapter_hs.setup import KEY_ENV, Setup
from saf_adapter_sdk.setup import Access
from saf_setup import cli

SUBJECT = "FAKE installer test, may be deleted"
API = "https://api.hubapi.com"
LINE = re.compile(r"^\s*(?:export )?([A-Z_]+)=(.*)$", re.MULTILINE)
FOUND_SEC = 40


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
    keep = sys.stdin, sys.stdout
    sys.stdin, sys.stdout = io.StringIO("".join(f"{t}\n" for t in typed)), io.StringIO()
    try:
        return cli.main(words), sys.stdout.getvalue()
    finally:
        sys.stdin, sys.stdout = keep


def main() -> dict[str, object]:
    env, folder = read_env(Path(sys.argv[1])), Path(sys.argv[2])
    number = env["HUBSPOT_PORTAL_ID"]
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
        ticket = ""
        try:
            stage = hubspot.get("/crm/v3/pipelines/tickets").json()["results"][0]
            values = {"subject": SUBJECT, "hs_pipeline": stage["id"]}
            values["hs_pipeline_stage"] = stage["stages"][0]["id"]
            made = hubspot.post("/crm/v3/objects/tickets", json={"properties": values})
            made.raise_for_status()
            ticket = str(made.json()["id"])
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
            if ticket:
                gone = hubspot.delete(f"/crm/v3/objects/tickets/{ticket}")
                result["deleted"] = gone.status_code == 204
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


print(json.dumps(main()))
