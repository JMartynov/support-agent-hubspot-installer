# support-agent-hubspot-installer

Connects a **test account** of HubSpot Service Hub with Claude. One line installs everything: the access to HubSpot, the MCP server on your
computer, and a ready folder for Claude Code. Part of the [Support Agent Framework](https://github.com/JMartynov/support-agent-core).

> **Status:** early. Tested on Windows 11 and Ubuntu 24.04 with an emulated HubSpot, and on Windows with one HubSpot account that is used only
> for tests. **Not tested on macOS yet**, nor with an account that HubSpot itself names a test account, nor with a key that
> has exactly the listed rights. Real accounts are refused.

## What you can do with it

| You want to | Say to Claude | What happens |
| --- | --- | --- |
| Understand a new ticket quickly | `Triage ticket 1` | Claude reads it, says what it is about, what is missing and what to do next |
| Prepare a reply | `Draft a reply that asks for the missing data` | You get a text. **You** copy and send it |
| Hand a case over | `Write a note for the second level` | An internal note with the facts, after you have said yes |

**What it never does:** write to a customer, change a ticket, or open a ticket that you did not choose for the test.

## What you need

- A HubSpot **test account**. HubSpot describes how to make one under *Development > Testing > Test accounts*
- There the right to make a key: super admin, or the right *Developer tools access*
- A computer with Windows 10 or later, Ubuntu or macOS, and about 600 MB of space
- For the work with Claude: [Claude Code](https://code.claude.com/docs/en/setup) 2.1.295 or later and an account

## Install

> **There is no public download yet.** Until the first release the package has to be [built](#for-developers); it is then in `dist/`. The
> scripts in `install/` do not work without it.

**1.** Unpack the package, open a terminal in its folder and run one line. Nothing else has to be installed before.

| System | Line |
| --- | --- |
| Windows | `powershell -ExecutionPolicy Bypass -File install.ps1` |
| Ubuntu, macOS | `sh install.sh` |

Only want to look? Add `-Check` on Windows or `--check` elsewhere: it lists what is missing and installs nothing.

**2.** Answer the questions.

| Question | What to answer |
| --- | --- |
| Shall Claude guide you? | As you like. Both ways lead to the same result, and Claude never sees the key |
| Open HubSpot in your browser? | Yes. Make a service key there and tick exactly the rights that are listed |
| Key | Paste it. It is not shown. The program asks HubSpot first whether this is a test account |
| Which tickets are for the test? | One or two made-up tickets. Claude can open only these |
| In which statuses do you wait for the customer? | Enter, if the proposal is right |

**3.** At the end you read "Ready". Start Claude with `support-agent start`, or open the folder `support-agent/hubspot/workspace` in
your IDE. Then type `Triage ticket` and its number.

## Commands for later

`support-agent` is in the folder `support-agent` of your user folder, so type for example `~/support-agent/support-agent doctor`, or on Windows
`& "$HOME\support-agent\support-agent.cmd" doctor`.

| Command | What it does |
| --- | --- |
| `support-agent start` | Opens Claude in the right folder |
| `support-agent doctor --fix` | Finds problems, repairs what is safe, and says what you have to do for the rest |
| `support-agent setup` | Other tickets or another key. Your rules stay |
| `support-agent log` | Shows what happened, without keys, account number and ticket text |
| `support-agent undo` | Removes key, settings and records from this computer. The program stays until you delete the folder `support-agent` |

After `undo`, delete the key in HubSpot, too: *Development > Keys > Service keys*. Notes in tickets stay.

## Something does not work?

**[All errors, what they mean and how to solve them](docs/ERRORS.md).** The short way: `support-agent doctor --fix`.

Not in the list? [Report it](https://github.com/JMartynov/support-agent-hubspot-installer/issues/new/choose). Never send a key, the number of your
account or the text of a real ticket.

## Good to know

- **Text of the tickets goes to Claude,** a service of Anthropic. Use made-up tickets until the responsible person has agreed.
- **The key could change tickets.** HubSpot wants this right for writing notes. The agent has no tool for it.
- **A key that can answer customers in conversations is refused.** The program cannot see other rights that you tick in addition, so tick only
  the listed ones.
- The key lies in the password store of your computer. Other programs that you start could read it there.
- HubSpot ends a test account after 90 days without use.

## For developers

```sh
python build.py                                  # builds the package into dist/ (needs git and uv)
python -m pytest                                 # package, decisions, completeness: a second
python -m pytest -m installer                    # installs on this computer into a temporary folder
python -m pytest -m clean                        # emulated HubSpot, with each fault once
python -m pytest -m clean --system ubuntu        # the same on an empty Ubuntu in Docker
python demo.py                                   # shows the whole way, step by step
```

| Document | For what |
| --- | --- |
| [Architecture](docs/ARCHITECTURE.md) | Parts, steps, checks, tests, open points |
| [Decisions](docs/decisions/README.md) | What was chosen, what was refused and why. They bind everybody |
| [Rules](AGENTS.md) | For people and coding agents, with five skills |
| [Text in the package](install/README.md) | The short guide that users get |

## Disclaimer

This software is given away free of charge, as is and without warranty. The [licence](LICENSE) applies; this text does not limit
the rights that it grants. No support, updates or availability are promised.

The software uses AI. Results can be wrong, incomplete or unsafe and need review by a person before use. It is not designed
for emergencies or for medical, legal, financial or other high-risk decisions. You choose which data goes to an AI provider.
You are responsible for data protection, your accounts and the terms of the connected services.

This is an independent project, neither affiliated with nor endorsed by the owners of the named products. Product names belong to
their owners and only say what the software works with.

## Licence

MIT, see [LICENSE](LICENSE).

### Licence of contributions

By opening a pull request you offer your contribution under the licence of this repository. Sign off each commit
(`git commit -s`) to confirm the [Developer Certificate of Origin](https://developercertificate.org/): you may submit this code,
and your employer or others with rights to it agree. Check generated code for copied parts before you submit it.
