# Quick start

From the package to a first ticket with Claude. What you need, and the details of each step: [installation.md](installation.md).

Only want to see it? The [demo](#without-a-helpdesk-the-demo) needs no helpdesk.

## 1. Build the package

```bash
git clone https://github.com/JMartynov/support-agent-hubspot-installer.git
cd support-agent-hubspot-installer
python build.py
cd dist/support-agent-hubspot-0.1.0
```

`build.py` prints the folder and the zip file that it made. It needs [Git, Python and uv](installation.md#what-you-need).

## 2. Run one line

| System | Line |
| --- | --- |
| Windows | `powershell -ExecutionPolicy Bypass -File install.ps1` |
| Ubuntu, macOS | `sh install.sh` |

It looks first, then it installs into the folder `support-agent` in your user folder:

```text
Looking at this computer
  ok  …

Installing, a few minutes at the first time
  ok  The helper program uv 0.14.0 is loaded
  ok  Python 3.13 is installed, only for this program
  ok  All packages are installed and fit together
  ok  The program starts

Installed: …/support-agent/support-agent
```

## 3. Answer the questions

| Question | What to answer |
| --- | --- |
| Shall Claude guide you? | As you like. Both ways lead to the same result, and Claude never sees the key |
| Open HubSpot in your browser? | `y`. Make a service key there and tick [exactly the listed rights](installation.md#the-rights-of-the-key) |
| Key | Paste it. It is not shown. The program first asks HubSpot whether this is a test account |
| Which tickets are for the test? | One or two made-up tickets. Claude can open only these |
| In which statuses do you wait for the customer? | Enter, if the proposal is right |

This is how it looks, with made-up data:

```text
Support agent for HubSpot
Nothing is written to the helpdesk during the setup. Stop with Ctrl+C at any time.

1 of 4  Connect the helpdesk
  …
  Open HubSpot in your browser? [y/N]: n
  Key:
  ok  HubSpot test account 1000001 is connected.
  ok  The key cannot answer customers in conversations.
  !   The key could change tickets. No smaller right for writing notes is known.
      -> The agent has no tool for it. Use the key for nothing else, and delete it after
         the test.

2 of 4  Choose test tickets
  Claude can open only the tickets that you choose. Take test tickets.
   1  #1  FAKE Cannot connect after the update
Tickets for the test (numbers with commas): 1

3 of 4  Rules
  In which statuses do you wait for the CUSTOMER?
  Only in: Waiting on contact  (Support Pipeline)? [Y/n]: y
  ok  The key is stored outside of the settings and of Claude.
  ok  The settings are written.
  ok  The folder for Claude is ready.
  ok  Everything can be taken back with 'undo'.

4 of 4  Try everything once
  …
  ok  The server for Claude starts and reads a test ticket.

Ready. Start Claude in one of these ways:
  Terminal:            support-agent start
  VS Code, JetBrains:  open the folder …/support-agent/hubspot/workspace
Then type: Triage ticket 1
```

`ok` is done, `!` works but deserves a look, `X` must be solved. The `!` about changing tickets is normal.

## 4. Ask Claude

```powershell
& "$HOME\support-agent\support-agent.cmd" start
```

```bash
~/support-agent/support-agent start
```

Type the last line that the setup showed, for example `Triage ticket 1`. The number is the one that HubSpot uses inside; the setup
names it.

| Say to Claude | What happens |
| --- | --- |
| `Triage ticket 1` | It says what the ticket is about, what is missing and what to do next |
| `Draft a reply that asks for the missing data` | You get a text. **You** copy and send it |
| `Write a note for the second level` | Claude Code asks you first. After your yes, an internal note is in the ticket |

Look into the ticket in HubSpot: the note is there, and the customer did not get anything.

## 5. Take it back

```bash
~/support-agent/support-agent undo
```

It says what is left to do in HubSpot. Everything about it: [removal](installation.md#update-go-back-remove).

## Without a helpdesk: the demo

```bash
python demo.py
```

On Ubuntu and macOS the command is often `python3`. The demo needs the built package and the internet, and its step 6 needs Claude Code
with an account; no Docker and no HubSpot account. An emulator on your computer plays HubSpot. It shows the whole way
in 7 steps: install, connect, refuse, repair, remove. Everything lies in the folder `.demo`. If you stop in the middle:
`python demo.py --cleanup`.

## If something does not work

[troubleshooting.md](troubleshooting.md), or the short way: `support-agent doctor --fix`.
