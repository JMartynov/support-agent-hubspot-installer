# Architecture

How the installer brings HubSpot, the support agent and Claude together. Decisions with their reasons are in [decisions](decisions/README.md); a number such as D-009 leads there.

## What it must reach

| Goal | How we see that it is reached | Decision |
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
| What the setup must know about HubSpot | saf-adapter-hs, `setup.py` | Exists |
| Install scripts, package, clean systems, tests, demo | here | Exists; the install scripts are the same as for osTicket |
| Emulator of HubSpot for tests | saf-adapter-hs | Exists, with rights of keys and kinds of accounts |

The setup program finds the connector through the entry point `saf.setups` and fulfils the contract `saf_adapter_sdk/setup.py`. HubSpot has no
part that we install there: what is a plugin for osTicket is a **key with chosen rights** here.

## The way through the setup

1. One line starts the script. It looks at everything it needs and shows one list. Then it installs into one folder.
2. The setup asks whether Claude shall guide.
3. It opens the page for keys in HubSpot and lists the rights to choose. The person makes the key and types it into a hidden field (D-207).
4. **It asks HubSpot for the account that belongs to the key.** Anything but a test account stops here (D-201).
5. It tries each right: those that are needed are there, and answering in conversations is refused. For writing and sending it uses two requests that
   HubSpot can never carry out: a note with an unknown property, and an empty message in a conversation that does not exist. Refused with 403 and
   `MISSING_SCOPES` means "no right"; 400 or 404 means that the key has it. Any other answer is reported as unknown, never as good.
6. The person chooses test tickets. The agent can open only these.
7. It reads the statuses and proposes in which of them you wait for the customer. The person confirms.
8. It starts the MCP server as Claude does and reads one ticket. Only then it says "Ready".

## The way of one ticket

After the setup, this happens when somebody types `Triage ticket 104`:

```mermaid
sequenceDiagram
  actor P as Person
  participant C as Claude Code
  participant S as MCP server<br>on this computer
  participant H as HubSpot<br>test account
  P->>C: Triage ticket 104
  C->>S: read_ticket
  S->>S: Is 104 a test ticket?
  S->>H: HTTPS, with the key
  H-->>S: ticket and messages
  S->>S: apply policy.yaml, write a record
  S-->>C: the ticket
  C-->>P: what it is about, what is missing
  C->>P: May I write this note?
  P-->>C: yes
  C->>S: write the note
  S->>H: one internal note
```

1. `support-agent start` opens Claude Code in the folder `workspace`. Its file `.mcp.json` names the **MCP server**, the program that gives Claude
   its tools. Claude Code starts it with `support-agent serve`.
2. Only this process takes the key from the password store. It is not in a file of `workspace`, and Claude cannot ask for it.
3. The server refuses each ticket that is not in `test_ticket_allowlist`.
4. The connector, [saf-adapter-hs](https://github.com/JMartynov/saf-adapter-hs/blob/main/docs/how-it-works.md), checks that the key belongs to the
   account in `saf.yaml`, and calls HubSpot.
5. Reading, searching tickets and searching articles happen without a question. Before every other tool, such as the one for a note, Claude Code
   asks the person.
6. Each step leaves a record in `data/saf_mcp.sqlite` on this computer. What is in it:
   [stored data](https://github.com/JMartynov/support-agent-core/blob/main/docs/stored-data.md).

Inside the core: [how it works](https://github.com/JMartynov/support-agent-core/blob/main/docs/how-it-works.md). The setup program is in
[`packages/setup`](https://github.com/JMartynov/support-agent-core/tree/main/packages/setup/src/saf_setup): `cli.py` (commands), `doctor.py`
(checks), `steps.py` (condition, work, result), `keys.py` (password store), `workspace.py` (the folder for Claude), `guard.py` (which tools
Claude may use).

## Each step

A step has three parts: **condition**, **work**, **result** (D-009). The building blocks exist in `saf_setup/steps.py`.

| Step | Condition | Result that is proved |
| --- | --- | --- |
| Program | System, space, internet, unchanged package | It starts and shows its help |
| Key | It has the form of a key | HubSpot knows it and names the account |
| Account | It is a test account | The number is written into the settings, and the connector accepts no other |
| Rights | The account was accepted | Each needed right answers; a key that can answer in conversations is refused |
| Settings | All answers are there | Read back and equal |
| Claude | Settings and key are stored | A ticket was read through the MCP server |

## What HubSpot gives us

Checked on 2026-12-31 in HubSpot's documentation, and with three keys of one account ("tried").

| Fact | What follows for the installer | State |
| --- | --- | --- |
| The account details name the kind of account: `STANDARD`, `DEVELOPER_TEST`, `SANDBOX`, `APP_DEVELOPER` | Only `DEVELOPER_TEST` and `SANDBOX` go on. Each other or unknown value stops (D-201) | Documented; the connector already has this list |
| Which kind a *configurable test account* has | Its value decides whether it can be used | Open. The maintainer's account for tests reports `STANDARD` and is refused |
| Whether a service key may read the account details, and with which right | The first request of the setup depends on it | Tried: each key may, without any right |
| Test accounts end after 90 days without a request; renewal by a program needs an app with OAuth | The doctor should show the way in HubSpot; a request of ours may not renew it | Documented |
| Pipelines come in one answer, with stages. `ticketState` is `OPEN` or `CLOSED` | Proposals for the statuses. `ticketState` does not say for whom a ticket waits, so that is asked | Tried |
| A refused request (403) lists every right that would do, sometimes dozens, sometimes none | The program has its own list with one name for each request | Tried |
| Rights of a key can be changed later without a new key | "Open the key, choose Edit" instead of "start again" | Documented |
| Limits: 100 or 190 requests in 10 seconds, by subscription; answer 429 names which limit | Wait for the short one, stop at the limit of the day | Documented |
| Paths carry a date, for example `/2026-09/`; the numbered ones end in 2027 | The setup uses the same paths as the connector, so both change together | Documented |

## Problems that the setup must name

The complete list for users is in [ERRORS.md](ERRORS.md).

| Problem | Next step for the person |
| --- | --- |
| Wrong or deleted key | Copy it again or make a new one |
| Key of a real account | Choose the test account at the top of HubSpot, then make the key there |
| A right is missing | Its exact name, and where to tick it |
| The key can do too much | Which right to take away |
| HubSpot limits the number of requests | Wait; the program goes on alone |
| HubSpot does not answer | Try later; nothing was changed |
| There is no ticket | Make a test ticket |
| Company proxy or foreign certificate | What to set, as for osTicket |

Each of them gets a test that causes it (D-011).

## Claude and secrets

As for osTicket: Claude gets three tools during the setup, sees states and codes, and never a key, an address or the text of a ticket (D-006).
The key goes into the password store (D-007).

Before each tool, Claude Code asks a program of the setup, which lets only the support tools run. So ticket text cannot leave through
another tool of Claude, also not through one that a later version brings (`test_with_claude.py`).

For live tests a `.env` file with the maintainer's keys may lie in this folder. Git ignores it, and no program prints it (D-203).

## Where things are

| What | Where |
| --- | --- |
| Program | `~/support-agent/app` |
| Settings, rules, log, records | `~/support-agent/hubspot` |
| Key | The password store of the computer. Without one: `hubspot/settings/keys.json`, which only the user can read |
| Folder to open in Claude or an IDE | `~/support-agent/hubspot/workspace` |
| In HubSpot | The key, until somebody deletes it, and the notes in the tickets |

`support-agent undo` takes everything back on this computer. Each single file: [configuration.md](configuration.md#files-on-your-computer).

## Tests

| Kind | System | When |
| --- | --- | --- |
| Rules, decisions, completeness of tests and guide | none | Every change |
| Install scripts, each condition missing once | Windows, macOS, Ubuntu | Every change |
| Good way and each fault | Emulator behind HTTPS, on this computer or on an empty Ubuntu in Docker | Every change |
| Real rights and statuses, one made-up ticket | The maintainer's account for tests (D-202) | Before a release, started by a person |
| Setup with a real Claude | A Claude subscription (D-017) | Started by a person |

**Limit:** HubSpot exists only as a cloud service. A really clean account cannot be made by a program, so the emulator is the clean system,
and differences to the real HubSpot show only in the live tests.

The account of the maintainer reports `STANDARD`. The live test confirms this one account in its own settings; the program for users has no such
switch, so D-201 holds.

On this computer the tests redirect `api.hubapi.com` inside their temporary installation. On Ubuntu nothing is redirected inside the program:
the name leads to the emulator, and the system trusts its certificate.

## Open points

| Point | Who |
| --- | --- |
| Whether a key can write notes without the right to change tickets (D-206) | A trial with a key made for it |
| Which kind HubSpot names for a configurable test account | A trial; until then it is refused if it is not in the list |
| Whether exactly the listed rights are enough; the live test used a key with more | The same trial |
| Other rights that can reach customers are not tried (D-207) | HubSpot would have to name the rights of a key |
| The whole way on a Mac (the installation passes on GitHub), and a real `DEVELOPER_TEST` account | Somebody with a Mac; somebody with such an account |
