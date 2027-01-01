# Configuration

You need none of this for a normal installation: the setup asks for everything and writes the files. This page says what they
contain and what you can change.

## Environment variables

Set them in the terminal before you start the install script.

| Variable | Meaning | Default |
| --- | --- | --- |
| `SUPPORT_AGENT_HOME` | Folder for the program, its settings and its log. Needs 600 MB | `support-agent` in your user folder |
| `HTTPS_PROXY` | The proxy of your company, for the downloads, such as `http://proxy.example.com:8080` | None |
| `SSL_CERT_FILE` | File with the certificate of your company, if it checks HTTPS traffic. Ubuntu and macOS | The certificates of the system |
| `SUPPORT_AGENT_ALLOW_ROOT` | `install.sh` only: allows the installation as root. For tests in containers; leave it alone otherwise | Root is refused |

```powershell
$env:SUPPORT_AGENT_HOME = "D:\support-agent"
```

```bash
export SUPPORT_AGENT_HOME=/other/folder
```

The start file `support-agent` remembers its folder, so later you do not need `SUPPORT_AGENT_HOME` any more. It sets
`SUPPORT_AGENT_COMMAND` (how the program is called) and `SUPPORT_AGENT_SERVER_FILES` (the files for the server) itself, and the program
sets `SUPPORT_AGENT_HELPDESK`. Do not set these three.

The proxy is used only for the installation. The key is sent to HubSpot directly and through no proxy, so `api.hubapi.com` has to be
reachable.

## Files on your computer

All of them are below `support-agent` in your user folder.

| File | What it is | May I change it? |
| --- | --- | --- |
| `app/` | The program with its own Python | No |
| `support-agent` or `support-agent.cmd` | The start file | No |
| `install.log` | What the install script did | Only to read |
| `hubspot/settings/saf.yaml` | [The settings](#safyaml) | Yes |
| `hubspot/settings/saf.yaml.before` | The settings before the last setup | Only to read |
| `hubspot/settings/policy.yaml` | [The rules](#policyyaml) | Yes, you should |
| `hubspot/settings/kill_switch.yaml` | [The switch for everything](#kill_switchyaml) | Yes |
| `hubspot/settings/keys.json` | The key. Only if the computer has no password store | No |
| `hubspot/data/saf_mcp.sqlite` | The agent's own records | No |
| `hubspot/log/setup.log` | The log, without keys, addresses and ticket text | Only to read |
| `hubspot/installed.json` | What the setup made, for `doctor` and `undo` | No |
| `hubspot/workspace/` | The folder to open in Claude Code or an IDE | No: `doctor` reports changes, and `doctor --fix` takes them back |
| `hubspot/guide/` | The same for a setup that Claude guides | No |

**The key** is in the password store of the system, for example the Credential Manager of Windows or the Keychain of macOS. It is never in
`saf.yaml`.

**When a change works:** `saf.yaml` and `policy.yaml` are read when Claude starts the server. Close Claude and start it again. Then run
`support-agent doctor`.

### saf.yaml

Written by `support-agent setup`. A new setup writes it again and keeps the file before as `saf.yaml.before`.

```yaml
adapter:
  plugin: hubspot
  settings:
    mode: live
    token_env: HUBSPOT_SANDBOX_TOKEN
    test_account_id: '1000001'
core:
  knowledge_visibility: internal
  policy_files: [/home/you/support-agent/hubspot/settings/policy.yaml]
  kill_switch_file: /home/you/support-agent/hubspot/settings/kill_switch.yaml
mcp:
  tenant_id: hubspot_test
  acl_scopes: [support, all]
  staff_ref: engineer_1
  database: /home/you/support-agent/hubspot/data/saf_mcp.sqlite
  test_ticket_allowlist: ['104']
  ticket_search:
    enabled: true
```

| Setting | Meaning |
| --- | --- |
| `adapter.plugin` | The helpdesk: `hubspot` |
| `adapter.settings.mode` | `live`: the connected test account, no emulator |
| `adapter.settings.token_env` | **Name** of the variable with the key. The program fills it from the password store |
| `adapter.settings.test_account_id` | The one account that is allowed. If the key belongs to another one, the program stops |
| `adapter.settings.ca_file` | Only if you named a certificate of your company |
| `core.knowledge_visibility` | `internal`: Claude may also read internal articles |
| `core.policy_files`, `core.kill_switch_file` | Where the next two files are |
| `mcp.tenant_id`, `mcp.staff_ref` | Names for the agent's records. They mean nothing outside |
| `mcp.acl_scopes` | Which groups of articles may be read |
| `mcp.database` | The agent's own records |
| `mcp.test_ticket_allowlist` | **The tickets that Claude may open.** Better changed with `support-agent setup` |
| `mcp.ticket_search.enabled` | Whether Claude may list tickets |

There are more settings. They belong to the
[core](https://github.com/JMartynov/support-agent-core/blob/main/docs/configuration.md) and to
[saf-adapter-hs](https://github.com/JMartynov/saf-adapter-hs/blob/main/docs/configuration.md). Replies to customers and changes of tickets
are
not in this file, so they are off.

### policy.yaml

Rules that the program applies to every ticket. Claude cannot change them. **They are examples:** go through them with the person who is
responsible for support. A new setup keeps your file.

| Part | Meaning |
| --- | --- |
| `version` | `1` |
| `topics` | The topics, each with the risk `LOW` or `HIGH` |
| `stop_topics_high` | A ticket about one of these goes to a person, and no draft is written |
| `topic_keywords` | Words that show a topic, as regular expressions in single quotes |
| `waiting_client_statuses` | Numbers of the statuses in which you wait for the customer. Asked by the setup |
| `waiting_staff_statuses` | Statuses in which the customer waits for you |
| `not_waiting_statuses` | Statuses in which nobody waits, such as closed |

### kill_switch.yaml

```yaml
default:
  ai_enabled: true
```

`false` stops the agent: it writes nothing more, without a restart.

## For developers

### sources.toml

What `build.py` puts into the package. Change it on purpose: the commits were tested together.

| Key | Meaning |
| --- | --- |
| `version` | Version of the package, part of its name |
| `python` | The Python that the install scripts load |
| `helpdesk` | `hubspot` |
| `[projects]` | Repository = commit. One line for each source |
| `[uv]` `version` | The version of uv that the scripts load |
| `SUM_LINUX_X64`, `SUM_LINUX_ARM`, `SUM_MAC_ARM`, `SUM_MAC_X64`, `SUM_WINDOWS` | Its checksum for each system. A file with another one is not unpacked |

`third-party.txt` lists all packages of others with version and checksums. Do not edit it: `python build.py --lock` writes it.

### Tests with a real Claude

`pytest -m claude` and `demo.py --auto` need `CLAUDE_CODE_OAUTH_TOKEN`, the token of a Claude **subscription**. A paid key is not used
([D-017](decisions/D-017.md)).

### Live tests

`pytest -m live` reads a file `.env` in this folder. Git ignores it, and no program prints it
([D-202](decisions/D-202.md), [D-203](decisions/D-203.md)).

| Variable | Meaning |
| --- | --- |
| `HUBSPOT_PORTAL_ID` | Number of the test account |
| `HUBSPOT_SANDBOX_TOKEN` | Key that can write notes, but cannot answer customers |
| `HUBSPOT_REPLY_TOKEN` | Key that can answer customers. The test shows that it is refused |
| `HUBSPOT_TICKET_READ_TOKEN` | Key that can only read. The test shows that a right is missing |
