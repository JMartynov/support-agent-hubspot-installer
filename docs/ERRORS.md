# When something goes wrong

Every message of the installer has two parts: **what is wrong**, and after `->` or `Next:` **what to do**. This page explains more:
why it happens, and how to solve it. Search it for the words that you see.

## First try this

`support-agent` is in the folder `support-agent` of your user folder. Type the complete path:

| System | Example |
| --- | --- |
| Windows (PowerShell) | `& "$HOME\support-agent\support-agent.cmd" doctor` |
| Ubuntu, macOS | `~/support-agent/support-agent doctor` |

| Step | Command | What happens |
| --- | --- | --- |
| 1 | `support-agent doctor` | Looks at everything and changes nothing |
| 2 | `support-agent doctor --fix` | Repairs what is safe, and asks you for what it cannot know |
| 3 | `support-agent log` | Shows what happened. No key, no account number and no ticket text is in it |

**Nothing breaks if you repeat a command.** Finished steps are not done twice. If the installer stops before the first change, it says
"nothing was installed" or "nothing was stored", and that is meant literally.

## Where are you?

- [Installing on your computer](#1-installing-on-your-computer)
- [Making the key in HubSpot](#2-making-the-key-in-hubspot)
- [Connecting with HubSpot](#3-connecting-with-hubspot)
- [Daily use](#4-daily-use)
- [Removing everything](#5-removing-everything)
- [Reporting an error](#6-reporting-an-error)

## 1. Installing on your computer

| You see | Why | What helps |
| --- | --- | --- |
| **This kind of computer is not supported**, or **This Windows is not supported** | The program exists for 64-bit Windows 10 and later, macOS, and Linux on x86_64 or ARM64 | Use another computer |
| **This Linux uses musl** | Small systems such as Alpine lack a part that Python needs | Use Debian, Ubuntu or Fedora |
| **This runs as root** | Everything would belong to the administrator, and Claude could not use it | Start it without `sudo` |
| **Only … MB are free** | Python and its packages need about 600 MB while they are installed | Make room, or choose another disk with `SUPPORT_AGENT_HOME` as shown |
| **… cannot be written** | The folder belongs to somebody else or is protected | Choose another folder as shown |
| **Basic programs are missing** (Linux) | A very small system has no `curl` or `tar` | Run the line that is shown; it fits your system |
| **Files of this package are damaged or were changed** | The download stopped early, or somebody changed a file. The installer uses none of them | Unpack the original again. If it happens twice, download it again |
| **… cannot be reached** | No internet, or your company allows it only through a proxy | Open the address in a browser. If that works, ask your IT for the proxy and set `HTTPS_PROXY` as shown |
| **The certificate of … is not trusted here** | Your company reads HTTPS traffic with its own certificate, or `ca-certificates` is missing | Ask your IT for the certificate file and set it as shown. **Do not** switch the check off |
| **The support agent is running, so its files are locked** (Windows) | Claude or your IDE still uses it | Close them and start again |
| **not understood: …** | A typing mistake in the command | Use one of the lines that are shown |
| **"…" was not reached** | A step stopped, often because of the internet | Start the same line again. It goes on where it stopped |
| **"…" was checked and is not right** | The step ended without an error, but its result is wrong | Start again. If it stays, [report it](#6-reporting-an-error) |
| **"…" cannot start, because an earlier step is not complete** | Something was deleted in between | Start again |
| **An unexpected error** | We did not think of this | Start again. If it stays, [report it](#6-reporting-an-error) |

## 2. Making the key in HubSpot

| You see | Why | What helps |
| --- | --- | --- |
| There is no menu "Service keys" | Your user lacks the right *Developer tools access* | Ask a super admin of the account |
| **This is no service key** | Another text was in the clipboard. A service key starts with `pat-` | In HubSpot choose *Show* and then *Copy* |
| **The key is not complete** | A part was lost while copying | Copy it again with the button |
| **HubSpot does not know this key** | It was deleted or replaced, or the test account has ended. That happens after 90 days without use | Copy it again or make a new one. Renew the account under *Development > Testing > Test accounts* |
| **This key belongs to a real account** | It was made in the wrong account. No ticket was read | Choose the test account at the top of HubSpot and make the key there |
| **This key belongs to an account for app developers** | Such an account has no tickets | Make a test account inside it, and the key there |
| **HubSpot does not name the kind of account** | It is a kind that this program does not know. It does not guess | Use a test account, and [report it](#6-reporting-an-error) |
| **The key lacks these rights: …** | Boxes were not ticked | Open the key in HubSpot, choose *Edit*, tick them, save. The key stays the same |
| **This key can write to customers** | *conversations.write* is ticked. A new key with this right is not stored. The agent must not have it | Open the key, choose *Edit*, take it away |

**Why does the key need the right to change tickets?** HubSpot wants it for writing notes, and we know no smaller one. The agent has no tool for
changing a ticket. The setup shows this as a warning (**The key could change tickets**).

## 3. Connecting with HubSpot

| You see | Why | What helps |
| --- | --- | --- |
| **The address api.hubapi.com was not found** | No internet, or your network does not allow it | Open a website. If that works, ask your IT |
| **HubSpot cannot be reached** | A firewall, or only a proxy is allowed. The program sends the key through no proxy | Ask your IT to allow `api.hubapi.com` directly |
| **HubSpot took too long to answer** | Busy, or a slow connection | Wait a minute |
| **The certificate of the connection is not trusted by this computer** | Your company reads HTTPS traffic | Ask your IT for the file of its authority, and name it when the setup asks. **Do not** switch the check off |
| **The answer does not come from HubSpot** | A filter in your network answers instead, often with a page "blocked" | Ask your IT to allow `api.hubapi.com` |
| **HubSpot reports an internal error** | A fault there | Look at [HubSpot's status page](https://status.hubspot.com), try later. Nothing was changed |
| **HubSpot refuses a request for a reason that this program does not know** | For example, the account is blocked. The number and the word at the end come from HubSpot | Look whether you can open the account in HubSpot, wait a minute, try again. If it stays, [report it](#6-reporting-an-error) with this reason |
| **HubSpot asks to wait: too many requests in ten seconds** | Another program uses the same account. The setup has already waited once | Wait a minute |
| **HubSpot accepts no more requests today** | The limit of the account for one day is reached | Try tomorrow. Find out which program uses it up |
| **This key belongs to another HubSpot account than before** | The key was exchanged. No ticket was read | If it is right, `support-agent setup` |
| **Your rules may come from another account** (a warning in the setup) | The key belongs to another account than before, or the old settings are gone. Your rules stay | Check the statuses in `policy.yaml`, or delete the file and run the setup again |
| **This file cannot be read, or holds no certificate as text** | The file of the authority is in the binary form | Export it again as "Base-64 encoded"; it begins with `-----BEGIN CERTIFICATE-----` |
| **The key is not on this computer any more** | It was deleted in the password store, or you are another user | `doctor --fix`, then type it again. HubSpot shows it at any time |
| **the helpdesk is not connected; nothing was stored** | You stopped before it worked | Solve the point marked with X, then `support-agent setup` |
| **the account cannot be read**, **the tickets cannot be read** or **the statuses cannot be read** (nothing was stored) | HubSpot stopped answering in the middle | The point marked with X says why. Then `support-agent setup` |
| **Connected, but not ready** | No test ticket is chosen | Make one, then `support-agent setup` |
| **the setup is not finished** | You stopped, or Claude ended early | `support-agent setup` goes on |
| **There is no ticket yet** | A new account is empty | Make a test ticket, then `support-agent setup` |

## 4. Daily use

| You see | Why | What helps |
| --- | --- | --- |
| **nothing is set up yet** | The program is installed, but not connected | `support-agent setup` |
| **Claude Code is too old to keep to the support tools, or does not tell its version** | Before version 2.1.295, Claude Code goes on with a tool even if the check before it cannot run | Look with `claude --version`, then `claude update`. In VS Code, update the extension as well: the program cannot see its version |
| **Claude Code is not installed**, or **The command 'claude' was not found** | The program works with Claude Code, but does not bring it | Install Claude Code, or use the extension in VS Code |
| **saf.yaml is missing**, or **cannot be read** | Deleted, or a mistake while editing, often a wrong indent | `support-agent setup`. It writes the file again. Your last file stays next to it as `saf.yaml.before`. If the file is gone, you type the key again |
| **saf.yaml holds a value that does not fit** | A mistake while editing. The message names the setting | Correct it, or `support-agent setup` |
| **saf.yaml lacks a setting that the setup wrote** | Somebody deleted it. The number of the test account, for example, keeps real customers out | `support-agent setup` |
| **policy.yaml** or **kill_switch.yaml is missing** | Deleted | `doctor --fix` writes the example again |
| **… is no valid YAML** | A mistake while editing. The program does not overwrite your rules | Correct the file. Or delete it, then `doctor --fix` |
| **The folder for Claude was changed** | Somebody edited its files, or an older version of this program made them | `doctor --fix` puts them back |
| **the key … is missing in the password store** | It was deleted, or you are another user | `doctor --fix` |
| **No test ticket is chosen** | Claude can open none | `support-agent setup` |
| **The test ticket cannot be opened** | It was deleted in HubSpot, or merged with another one | `support-agent setup`, and choose another |
| **The server for Claude did not answer within a minute** | The computer is busy, or a virus scanner looks at the new files | Wait, then `support-agent doctor` |
| **The server for Claude stops at once**<br>**The server for Claude is not complete**<br>**The server for Claude refuses requests** | Files are missing or damaged | Read what stands after "It says". Install the package again; your settings stay |
| **the last check found a problem** | Everything is stored, but the trial did not work. The point marked with X says why | `doctor --fix` |
| **it is not clear which helpdesk** | More than one is installed | Add `--helpdesk` with one of the names that are shown |
| Claude says that it may not open a ticket | It is not one of your test tickets. That is on purpose | `support-agent setup`, if it is really for the test |
| Claude knows no tools for tickets | Claude was started in another folder, or you refused the server | `support-agent start`. In an IDE open the folder `workspace` and accept the server |

## 5. Removing everything

| You see | Why | What helps |
| --- | --- | --- |
| **a file is in use** | Claude or your IDE is still open | Close them, then `support-agent undo` |
| **the password store did not delete the key** | The store of your computer is locked | Unlock it (macOS: Keychain Access, Ubuntu: Passwords), then `support-agent undo` |
| **The password store of this computer is locked, so it was not searched** | The key was in a file and is deleted. An older key could still be in the store | Unlock the store and delete what is named `support-agent` |

Three things stay until you delete them: **the key in HubSpot** (*Development > Keys > Service keys*), the program (folder `support-agent` in your
user folder), and notes that the agent wrote in tickets.

## 6. Reporting an error

1. Run `support-agent doctor` and `support-agent log`.
2. Open an [issue](https://github.com/JMartynov/support-agent-hubspot-installer/issues/new/choose) and fill in the form.
3. **Look through the text before you send it.** The log holds no key, but what you copy from the screen can. **Never send** a key, a password, the
   number of your account or the text of a real ticket.

A key was sent by mistake? In HubSpot open the key and choose *Rotate and expire now*.

**A security problem never goes into an issue.** Use
[a private report](https://github.com/JMartynov/support-agent-hubspot-installer/security/advisories/new).
