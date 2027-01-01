# Installation

What you need, how to install step by step, and how to update or remove it. In a hurry? [quick-start.md](quick-start.md).
What the other repositories need: [overview in the core](https://github.com/JMartynov/support-agent-core/blob/main/docs/installation.md).

Use it only for a test. The program refuses an account with real customers.

## What you need

**Always, on your computer:**

| What | Version | Why | How to check | Where to get it |
| --- | --- | --- | --- | --- |
| Windows, or Linux, or macOS | 64-bit Windows 10 or later. Linux for x86_64 or ARM64 with glibc, such as Ubuntu | The program runs here | `winver`, or `uname -sm` | |
| Space | 600 MB | Python and its packages | The installer looks | |
| Internet | | `github.com`, `pypi.org` and `files.pythonhosted.org` are needed once; `api.hubapi.com` always | The installer looks at the first three, the setup at HubSpot | |
| Claude Code | 2.1.295 or later | Claude works with the tickets in it | `claude --version` | [Claude Code](https://code.claude.com/docs/en/setup) |

**You do not need** Python, an administrator account on your computer, or Docker: the installer brings its own Python 3.13 and the program
uv
0.14.0 into one folder. A very small Linux may lack `curl` or `tar`; the installer then shows the line that installs them.

Claude Code can also be installed later. Without it you can connect the helpdesk, but not start Claude.

**To build the package** (needed today, because there is no finished release yet):

| Program | Version | How to check | Where to get it |
| --- | --- | --- | --- |
| Git | Any current one | `git --version` | [git-scm.com](https://git-scm.com/downloads) |
| Python | 3.11 or later | `python --version` | [python.org](https://www.python.org/downloads/) |
| uv, which builds Python packages | Any current one | `uv --version` | [docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/) |

**Only for work on the code:** the packages pytest, ruff and mypy (`uv sync` installs them). Docker only for the tests on an empty Ubuntu.

## Operating systems

| System | State |
| --- | --- |
| Windows 11 | Tested |
| Windows 10, 64 bit | Prepared, not tested |
| Ubuntu 24.04 | Tested, as an empty system in Docker |
| Other Linux systems with glibc | Prepared, not tested |
| macOS | The installation passes on GitHub's computers. The whole way by hand was **not tested** |
| Alpine and other systems with musl, 32-bit systems | Refused |

## Accounts, keys and rights

| You need | For | Who gives it |
| --- | --- | --- |
| A HubSpot **test account** (`DEVELOPER_TEST` or `SANDBOX`) | Real accounts are refused before a ticket is read | You make one: HubSpot describes it under *Development > Testing > Test accounts* |
| Super admin there, or the right *Developer tools access* | To make a key | A super admin of the account |
| A service key with [these rights](#the-rights-of-the-key) | The agent reads tickets and writes notes with it | You make it during the setup |
| An account for Claude Code | Claude | You, or the person who manages it in your company |
| The consent of the responsible person | The text of the tickets goes to Anthropic | Your company. Until then use made-up tickets |

### The rights of the key

Tick exactly these. The setup shows the same list.

```text
conversations.read
crm.objects.owners.read
sales-email-read
crm.objects.deals.read
crm.objects.companies.read
crm.objects.contacts.read
crm.objects.tickets.read
crm.objects.tickets.write
```

**Never tick `conversations.write`:** a key with it could write to customers, and the setup refuses it.
`crm.objects.tickets.write` is there only because HubSpot wants it for writing notes. The agent has no tool that changes a ticket.

## 1. Get the package

There is no download yet. Build the package from the source. No other repository has to lie next to this one: `build.py` loads what it
needs from GitHub, in the versions that are written in `sources.toml`.

```bash
git clone https://github.com/JMartynov/support-agent-hubspot-installer.git
cd support-agent-hubspot-installer
python build.py
```

The commands are the same in PowerShell and in Bash. On Linux and macOS the program may be called `python3`.

**Check:** the last two lines are the folder and the same as a zip file:

```text
…/support-agent-hubspot-installer/dist/support-agent-hubspot-0.1.0
…/support-agent-hubspot-installer/dist/support-agent-hubspot-0.1.0.zip
```

```text
support-agent-hubspot-0.1.0/
├── install.ps1, install.sh     the two install scripts
├── README.md, ERRORS.md        the short guide and all messages
├── packages/                   the program
└── SHA256SUMS                  checksums of all files
```

To install on another computer, copy the zip file there. That computer needs neither Git nor Python.

## 2. Look first

Open a terminal in the folder of the package.

Windows PowerShell:

```powershell
cd dist\support-agent-hubspot-0.1.0
powershell -ExecutionPolicy Bypass -File install.ps1 -Check
```

Ubuntu, macOS:

```bash
cd dist/support-agent-hubspot-0.1.0
sh install.sh --check
```

**Check:** every line has `ok`. This command installs nothing. A line with `X` says below it what to do.

```text
Looking at this computer
  ok  Windows 10.0.26200.0
  ok  C:\Users\you\support-agent can be written, 319878 MB are free
  ok  This package is complete and unchanged
  ok  Claude Code is installed

Everything is ready. Next: powershell -ExecutionPolicy Bypass -File "C:\…\install.ps1"
```

(Windows 11 also calls itself 10.0.)

## 3. Install

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

```bash
sh install.sh
```

Do not use `sudo`. `-ExecutionPolicy Bypass` allows this one script and changes no setting of Windows.

**Check:** you read `ok` for uv, Python, the packages and the program, and then `Installed:` with a path. After that the setup starts with
its first question. If it stops, run the same line again: finished steps are not repeated.

To install now and connect later, add `-NoSetup` or `--no-setup`, and start `support-agent setup` when you are ready.

## 4. Connect HubSpot

The setup asks [a few questions](quick-start.md#3-answer-the-questions).

**Check:** the last part says `Ready`. You can repeat the check at any time:

```powershell
& "$HOME\support-agent\support-agent.cmd" doctor
```

```bash
~/support-agent/support-agent doctor
```

The last line is `Everything works.`

## Update, go back, remove

**Update:** close Claude. Build or unpack the newer package and run its install script. Your settings, rules and test tickets
stay.

**Go back:** the same with the older package, then `support-agent doctor`. This way was not tested.

**Remove:**

```bash
~/support-agent/support-agent undo
```

Then, in this order:

1. In HubSpot: *Development > Keys > Service keys*, open the key and delete it. Until then it still works.
2. On your computer, delete the folder `support-agent` in your user folder. That removes the program with its Python. **Is osTicket
   connected too?** It uses the same folder: first run `support-agent undo --helpdesk osticket` and remove the plugin on its server,
   or keep the folder.

**What stays:** the notes in the tickets, the folder where you unpacked the package, and Claude Code. The installer does not add itself to
the search path.
