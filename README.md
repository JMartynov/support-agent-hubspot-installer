# support-agent-hubspot-installer

Will connect a **test account** of HubSpot Service Hub with Claude: the access to HubSpot, the MCP server on your computer, and a
ready folder for Claude Code. Part of the [Support Agent Framework](https://github.com/JMartynov/support-agent-core).

> **Status: planned. There is no installer yet.** This page describes how it will work, so that you can say early what is missing. The
> [installer for osTicket](https://github.com/JMartynov/support-agent-osticket-installer) already works this way. HubSpot can be connected by
> hand today: [guide](https://github.com/JMartynov/saf-adapter-hs/blob/main/docs/claude-mcp-quickstart.md).

## What you will be able to do

| You want to | Say to Claude | What happens |
| --- | --- | --- |
| Understand a new ticket quickly | `Triage ticket 1` | Claude reads it, says what it is about, what is missing and what to do next |
| Prepare a reply | `Draft a reply that asks for the missing data` | You get a text. **You** send it |
| Hand a case over | `Write a note for the second level` | An internal note, after you have said yes |

**What it will never do by itself:** write to a customer, change a ticket, or read a real account.

## How the installation will go (planned)

1. Run one line, as for osTicket. Nothing else has to be installed before.
2. Choose whether Claude shall guide you. Claude never sees the key.
3. In HubSpot, open **Development > Keys > Service keys > Create service key** and tick the rights that the program lists. HubSpot allows this
   for super admins and people with the right *Developer tools access*.
4. Type the key into the hidden field. The program finds the account, and **stops if it is not a test account**.
5. Confirm statuses and owner, and choose one or two test tickets.

## Something does not work?

[Errors, what they mean and how to solve them](docs/ERRORS.md) (planned, written before the program so that each gets its answer and a test).
Ideas and mistakes in the plan: [write an issue](https://github.com/JMartynov/support-agent-hubspot-installer/issues/new/choose), never with a
key, a password or the text of a real ticket.

## For developers

| Document | For what |
| --- | --- |
| [Architecture](docs/ARCHITECTURE.md) | Parts, steps, checks, tests, open points |
| [Decisions](docs/decisions/README.md) | What was chosen, what was refused and why. They bind everybody |
| [Rules](AGENTS.md) | For people and coding agents, with five skills |

`python -m pytest` checks the rules and decisions.

## Licence

MIT, without any warranty. HubSpot and Claude belong to their owners.
