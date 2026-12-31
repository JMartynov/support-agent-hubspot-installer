# Architecture

How the installer will bring HubSpot, the support agent and Claude together. **Everything in this document is planned**, unless a line
says that it exists. Decisions with their reasons are in [decisions](decisions/README.md); a number such as D-009 leads there.

## What it must reach

| Goal | How we will see that it is reached | Decision |
| --- | --- | --- |
| A support engineer manages it alone | One line, few questions, each problem with a next step | D-003, D-010, D-014 |
| No real customer is ever read by mistake | A key of another account is refused before the first ticket | D-201 |
| Nothing is left half done | Conditions first, each step proved, a second run goes on | D-008, D-009 |
| Secrets stay secret | A real Claude is asked for the key and cannot get it | D-006, D-007, D-203 |
| It can go again | The computer is searched for remains; the program says how to delete the key in HubSpot | D-015 |

**Not a goal:** real accounts, replies to customers, changes of tickets (D-016), an app in HubSpot's marketplace.

## The parts

```text
   Computer of the support engineer                          HubSpot (cloud)
 ┌──────────────────────────────────────┐                 ┌──────────────────────┐
 │ install.ps1 / install.sh             │                 │ test account         │
 │ support-agent (setup program)        │ 1. a person ──▶ │   key with few rights│
 │ MCP server ◀── Claude (terminal, IDE)│ 2. HTTPS ─────▶ │   tickets, notes     │
 └──────────────────────────────────────┘    with the key └──────────────────────┘
```

| Part | Where the code belongs | State |
| --- | --- | --- |
| Setup program: questions, checks, repairs, log, removal, guide for Claude | support-agent-core, `packages/setup` | Exists, used by the osTicket installer |
| What the setup must know about HubSpot | saf-adapter-hs, `setup.py` | Planned |
| Install scripts, package, clean systems, tests, demo | here | Planned; the same form as for osTicket |
| Emulator of HubSpot for tests | saf-adapter-hs | Exists. It knows no rights, so refused calls are to be added |

The setup program finds the connector through the entry point `saf.setups` and fulfils the contract `saf_adapter_sdk/setup.py`. HubSpot has no
part that we install there: what is a plugin for osTicket is a **key with chosen rights** here.

## The way through the setup

1. One line starts the script. It looks at everything it needs and shows one list. Then it installs into one folder.
2. The setup asks whether Claude shall guide.
3. It opens the page for keys in HubSpot and lists the rights to choose. The person makes the key and types it into a hidden field (D-204).
4. **It asks HubSpot for the account that belongs to the key.** Anything but a test account stops here (D-201).
5. It tests each right: those that are needed are there, and sending to customers is refused.
6. It finds statuses, owners and fields, and proposes them. The person confirms.
7. The person chooses test tickets. The agent can open only these.
8. It starts the MCP server as Claude does and reads one ticket. Only then it says "Ready".

## Each step

A step has three parts: **condition**, **work**, **result** (D-009). The building blocks exist in `saf_setup/steps.py`.

| Step | Condition | Result that is proved |
| --- | --- | --- |
| Program | System, space, internet, unchanged package | It starts and shows its help |
| Key | It has the form of a key | HubSpot knows it and names the account |
| Account | It is a test account | The number is written into the settings, and the connector accepts no other |
| Rights | The account was accepted | Each needed right answers; sending is refused |
| Settings | All answers are there | Read back and equal |
| Claude | Settings and key are stored | A ticket was read through the MCP server |

## What HubSpot gives us

Checked in HubSpot's documentation on 2026-12-31. "Open" means that a trial has to show it.

| Fact | What follows for the installer | State |
| --- | --- | --- |
| The account details name the kind of account: `STANDARD`, `DEVELOPER_TEST`, `SANDBOX`, `APP_DEVELOPER` | Only `DEVELOPER_TEST` and `SANDBOX` go on. Each other or unknown value stops (D-201) | Documented; the connector already has this list |
| Which kind a *configurable test account* has | Its value decides whether it can be used | Open |
| Whether a service key may read the account details, and with which right | The first request of the setup depends on it | Open. It worked with the key of the maintainer's test account |
| Test accounts end after 90 days without a request; renewal by a program needs an app with OAuth | The doctor should show the way in HubSpot; a request of ours may not renew it | Documented |
| Pipelines come in one answer, with stages. `ticketState` is `OPEN` or `CLOSED` | Proposals for the statuses. A stage without the value is asked, not guessed | Documented for writing; for reading: open |
| An owner has `id` and `userId`; only `id` may be assigned | The person chooses a name, the program stores `id` | Documented |
| A refused request can name the missing rights in `context.missingScopes` | "The right … is missing". Without this field the program tries the rights one by one | Only an example in the documentation |
| Rights of a key can be changed later without a new key | "Open the key, choose Edit" instead of "start again" | Documented |
| Limits: 100 or 190 requests in 10 seconds, by subscription; answer 429 names which limit | Wait for the short one, stop at the limit of the day | Documented |
| Paths carry a date, for example `/2026-09/`; the numbered ones end in 2027 | New code uses only dated paths | Documented |

## Problems that the setup must name

The complete list for users is in [ERRORS.md](ERRORS.md).


| Problem | Next step for the person |
| --- | --- |
| Wrong or deleted key | Make a new one; the page opens |
| Key of a real account | Choose the test account at the top of HubSpot, then make the key there |
| A right is missing | Its exact name, and where to tick it |
| The key can do too much | Which right to take away |
| HubSpot limits the number of requests | Wait; the program goes on alone |
| HubSpot does not answer | Try later; nothing was changed |
| There is no ticket | Make a test ticket; the page opens |
| Company proxy or foreign certificate | What to set, as for osTicket |

Each of them gets a test that causes it (D-011).

## Claude and secrets

As for osTicket: Claude gets three tools during the setup, sees states and codes, and never a key, an address or the text of a ticket (D-006).
The key goes into the password store (D-007).

For live tests a `.env` file with the maintainer's keys may lie in this folder. Git ignores it, and no program prints it (D-203).

## Tests

| Kind | System | When |
| --- | --- | --- |
| Rules and decisions | none | Every change. **Exists** |
| Install scripts, each condition missing once | Windows, macOS, Ubuntu | Every change |
| Good way and each fault | Emulator, on an empty Ubuntu in Docker | Every change |
| Real rights, real statuses, real limits | The maintainer's test account (D-202) | Before a release, started by a person |
| Setup with a real Claude | A Claude subscription (D-017) | Started by a person |

**Limit:** HubSpot exists only as a cloud service. A really clean account cannot be made by a program, so the emulator is the clean system,
and differences to the real HubSpot show only in the live tests.

## Open points

| Point | Who |
| --- | --- |
| Which rights are needed to write a note without the right to change tickets | A trial with a key made for it |
| Which kind HubSpot names for a configurable test account | A trial; until then it is refused if it is not in the list |
| Statuses: proposed by the program or asked one by one | Architect, with the first trial |
