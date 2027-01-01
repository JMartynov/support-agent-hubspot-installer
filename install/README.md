# Support agent for HubSpot

Connects a **test account** of HubSpot with Claude on one computer. The agent reads tickets that you choose and writes internal
notes. It never writes to a customer.

## 1. Start

Open a terminal in this folder and run one line. Nothing else has to be installed before.

| System | Line |
| --- | --- |
| Windows | `powershell -ExecutionPolicy Bypass -File install.ps1` |
| Ubuntu, macOS | `sh install.sh` |

It looks first whether everything is there. If something is missing, it says what to do. Then it asks:

1. **Shall Claude guide you?** Both ways lead to the same result. Claude never sees the key.
2. **The key.** The program opens HubSpot and lists the rights to tick. You make the key there and paste it. A key of a real account is
   refused before a ticket is read.
3. **Which tickets are for the test?** Claude can open only these.
4. **In which statuses do you wait for the customer?** The program proposes them by their names.

## 2. Work with Claude

- **Terminal:** `support-agent start`
- **VS Code or a JetBrains IDE** with Claude Code: open the folder `support-agent/hubspot/workspace`

Then type `Triage ticket` and its number. Claude asks you before it writes a note.

## If something does not work

All messages, why they appear and what helps: [ERRORS.md](ERRORS.md).

| Command | What it does |
| --- | --- |
| `support-agent doctor --fix` | finds problems, repairs what is safe, and says what you have to do for the rest |
| `support-agent log` | shows the log. It holds no key, no account number and no ticket text |
| `support-agent undo` | removes key, settings and records from this computer. Then delete the key in HubSpot, too |

`support-agent` lies in the folder `support-agent` of your user folder. The setup shows the complete path.

## Good to know

- Text of the tickets goes to Claude, a service of Anthropic. Use made-up tickets until the responsible person has agreed.
- The key is in the password store of your computer. Other programs that you start could read it there.

## Disclaimer

This software is given away free of charge, as is and without warranty. The licence MIT applies, see [LICENSE](LICENSE); this text does not limit
the rights that it grants. No support, updates or availability are promised.

The software uses AI. Results can be wrong, incomplete or unsafe and need review by a person before use. It is not designed
for emergencies or for medical, legal, financial or other high-risk decisions. You choose which data goes to an AI provider.
You are responsible for data protection, your accounts and the terms of the connected services.

This is an independent project, neither affiliated with nor endorsed by the owners of the named products. Product names belong to
their owners and only say what the software works with.
