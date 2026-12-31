# Decisions

One file for each decision that is expensive to reverse. **These decisions bind everybody who changes this repository, people and
coding agents.** Whoever wants something else asks the owner first and does not start to build.

| Nr | Decision | Status |
| --- | --- | --- |
| [D-001](D-001.md) | One small repository for each helpdesk; the shared setup program lives in the core. | accepted |
| [D-002](D-002.md) | osTicket comes first, then HubSpot. | accepted |
| [D-003](D-003.md) | One line starts the installation, and nothing has to be installed before. | accepted |
| [D-004](D-004.md) | Windows, macOS and Ubuntu are supported, and the pipeline tests all three. | accepted |
| [D-005](D-005.md) | The setup works with Claude and without it, and asks at the start. | accepted |
| [D-006](D-006.md) | Claude never sees a key, a connection code, an address or the text of a ticket during the setup. | accepted |
| [D-007](D-007.md) | Keys are kept in the password store of the operating system. | accepted |
| [D-008](D-008.md) | First all conditions are checked and shown as one list. Nothing is changed before all are met. | accepted |
| [D-009](D-009.md) | Each step checks its own condition, works, and checks its result. | accepted |
| [D-010](D-010.md) | Every message is meaningful: what is wrong, and what to do next. | accepted |
| [D-011](D-011.md) | Every problem that an installer can report has a test that causes it. | accepted |
| [D-012](D-012.md) | The installers find problems, repair what is safe, and write a log without secrets. | accepted |
| [D-013](D-013.md) | Steps are automatic where possible. A manual step shows the exact command, and the program checks the result itself. | accepted |
| [D-014](D-014.md) | Easy for people comes first: few questions, a sensible answer already given, progress, and one next step at the end. | accepted |
| [D-015](D-015.md) | Everything that an installer makes can be taken back, except notes in tickets. | accepted |
| [D-016](D-016.md) | Replies to customers and changes of tickets stay off. | accepted |
| [D-017](D-017.md) | Automatic runs with a real Claude use only a subscription, never a paid key. | accepted |
| [D-018](D-018.md) | The package is built once, from fixed commits, and exactly this package is tested on all systems. | accepted |
| [D-019](D-019.md) | The scripts are written in the shell of the system. There is no installer program. | accepted |
| [D-020](D-020.md) | Claude Code comes first. A package for the Claude desktop app follows later. | accepted |
| [D-201](D-201.md) | The account is checked before the first ticket is read, and only a test account is accepted. | accepted |
| [D-202](D-202.md) | Live tests run only on the maintainer's test account and delete only what they made. | accepted |
| [D-203](D-203.md) | Keys for live tests come from a local .env file that git ignores. They are never shown, logged or given to Claude. | accepted |
| [D-204](D-204.md) | The person makes the key in HubSpot; the program opens the page, lists the rights and proves that the key can do no more. | replaced |
| [D-205](D-205.md) | The first version supports only a service key. | accepted |
| [D-206](D-206.md) | The key may have the right to change tickets, because HubSpot wants it for notes; the setup says so. | accepted |
| [D-207](D-207.md) | The person makes the key in HubSpot; the program opens the page, lists the rights, and refuses a key that can answer in conversations. | accepted |

*Accepted* means in force. *Proposed* means that the code follows it, but the maintainer has not confirmed it yet.
Numbers below 100 are the same in both installer repositories.

## What a record holds

`title`, `status`, `date`, `owner` who can say yes, `why`, `rejected` with its best argument, `price`, `reopen when`, and `check`: the
file that notices a break. `check missing` says why there is none.

## How a decision changes

1. Write a new record with `replaces: D-…`. Do not rewrite the old one: set its status to `replaced` and add `replaced by: D-…`.
2. Correct this table, [ARCHITECTURE.md](../ARCHITECTURE.md), [AGENTS.md](../../AGENTS.md) and the test in the same change.
3. Do not invent a reason that nobody remembers. Write "reason unknown".

`tests/test_decisions.py` checks the fields, the links and this table.
