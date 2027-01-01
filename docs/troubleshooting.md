# Something does not work

Find what you see. Every single message of the installer is explained in [ERRORS.md](ERRORS.md).

## The short way

```powershell
& "$HOME\support-agent\support-agent.cmd" doctor --fix
```

```bash
~/support-agent/support-agent doctor --fix
```

It looks at everything, repairs what is safe and says what you have to do for the rest. **It works when** the last line is
`Everything works.`

Repeating a command breaks nothing: finished steps are not done twice.

## The installation stops

| You see | Cause | What to do | It works when |
| --- | --- | --- | --- |
| "running scripts is disabled on this system" | You started `install.ps1` directly | Use the whole line: `powershell -ExecutionPolicy Bypass -File install.ps1` | The list "Looking at this computer" appears |
| "… cannot be reached" | No internet, or only through a proxy | Set [`HTTPS_PROXY`](configuration.md#environment-variables) | `-Check` or `--check` shows only `ok` |
| "The certificate of … is not trusted here" | Your company checks HTTPS traffic | Ask your IT for the certificate file. [More](ERRORS.md#1-installing-on-your-computer) | The same |
| "Files of this package are damaged or were changed" | You started a script from `install/` of the repository, or the package is incomplete | [Build the package](installation.md#1-get-the-package), and start the script in `dist/` | "This package is complete and unchanged" |
| "This runs as root" | You used `sudo` | Without `sudo` | The list goes on |
| "… was not reached" | A download stopped | Run the same line again. It goes on where it stopped | `ok` for this step |
| `build: … failed` | Git or uv is missing, or there is no internet | Look at the lines below it. Check `git --version` and `uv --version` | Two paths are printed |

## The key or HubSpot

| You see | Cause | What to do | It works when |
| --- | --- | --- | --- |
| There is no menu "Service keys" | Your user may not make keys | A super admin gives you *Developer tools access* | The menu is there |
| "This key belongs to a real account" | The key was made in the wrong account. No ticket was read | Choose the test account at the top of HubSpot and make the key there | "HubSpot test account … is connected" |
| "The key lacks these rights: …" | Boxes were not ticked | In HubSpot open the key, choose *Edit*, tick them, save. The key stays the same | The line is gone |
| "This key can write to customers" | `conversations.write` is ticked | In HubSpot open the key, choose *Edit*, take it away | "The key cannot answer customers in conversations" |
| "HubSpot does not know this key" | It was deleted, or the test account ended after 90 days without use | Copy it again, or make a new one | "is connected" |
| "HubSpot cannot be reached" | A firewall, or only a proxy is allowed | Ask your IT to allow `api.hubapi.com` directly | "is connected" |
| "HubSpot accepts no more requests today" | The limit of the account for one day | Try tomorrow | "is connected" |
| `!` "The key could change tickets" | HubSpot wants this right for notes | Nothing. This warning is normal | – |

More: [making the key](ERRORS.md#2-making-the-key-in-hubspot), [the connection](ERRORS.md#3-connecting-with-hubspot).

## Claude

| You see | Cause | What to do | It works when |
| --- | --- | --- | --- |
| "Claude Code is not installed" or "is too old" | Version 2.1.295 or later is needed | [Install or update it](https://code.claude.com/docs/en/setup), then `claude --version` | `ok  Claude Code is installed` |
| Claude knows no tools for tickets | It was started in another folder, or you refused the server | `support-agent start`. In an IDE open the folder `workspace`, and accept the server | `/mcp` in Claude shows the server |
| Claude says that it may not open a ticket | It is not one of your test tickets. This is on purpose | `support-agent setup`, and choose it | Claude reads it |
| Claude does not write a draft | The topic is in `stop_topics_high` | This is on purpose. Your rules: [policy.yaml](configuration.md#policyyaml) | – |
| "There is no ticket yet" | The helpdesk is empty | Make a test ticket, then `support-agent setup` | The ticket is in the list |
| "The folder for Claude was changed" | A file in `workspace` was edited | `support-agent doctor --fix` | "Repaired" |
| A change in `saf.yaml` or `policy.yaml` does nothing | They are read at the start | Close Claude and start it again | – |
| `support-agent` is not found | It is not in the search path | Type the [whole path](cli.md#support-agent) | – |

More: [daily use](ERRORS.md#4-daily-use), [removing everything](ERRORS.md#5-removing-everything).

## Look into the log

```bash
~/support-agent/support-agent log
```

```text
…/support-agent/hubspot/log/setup.log
2027-01-01 20:30:16,435 INFO found: ok settings
2027-01-01 20:30:16,796 INFO found: ok helpdesk
2027-01-01 20:30:16,828 INFO found: ok workspace
```

It holds no key, no account number and no ticket text. The install script has its own: `support-agent/install.log`.

## Ask for help

Not in the list? [Report it](https://github.com/JMartynov/support-agent-hubspot-installer/issues/new/choose), with the message, your system
and the
version of the package. Never send a key, the number of your account or the text of a real
ticket. A security problem goes the way in [SECURITY.md](../SECURITY.md).
