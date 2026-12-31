# When something goes wrong

> **Planned.** The program does not exist yet. This list is its specification: each error gets exactly one clear answer and a test that causes
> it. Lines marked with (docs) are described in HubSpot's documentation; the others have to be tried first.

## The key

| You will see | Why | What helps |
| --- | --- | --- |
| **HubSpot does not know this key** | Deleted, replaced, or a part was lost while copying | Copy it again, or make a new one. After a rotation the old key works for seven more days at most (docs) |
| **This key belongs to a real account** | It was made in the wrong account. Nothing was read | Choose the test account at the top of HubSpot and make the key there |
| **HubSpot does not name the kind of account** | It is a kind that the program does not know | Stop, and report it. The program does not guess |
| **The right "…" is missing** | A box was not ticked | Open the key in HubSpot, choose *Edit* and tick it. The key stays the same (docs) |
| **This key can write to customers** | *conversations.write* is ticked | Take the right away. The agent must not have it |
| **There is no menu "Service keys"** | Your user lacks the right *Developer tools access* (docs) | Ask a super admin |

## The account

| You will see | Why | What helps |
| --- | --- | --- |
| **The test account has expired** | Test accounts end after 90 days without a request (docs) | Renew it in HubSpot under *Development > Testing > Test accounts* |
| **There is no ticket** | A new account is empty | Make a test ticket |
| **No status is named "waiting"** | Each company names its statuses itself | Choose the right one from the list |

## The connection

| You will see | Why | What helps |
| --- | --- | --- |
| **HubSpot asks to wait** | Too many requests in ten seconds, or the limit of the day is reached (docs) | Ten seconds: the program waits by itself. The day: try tomorrow |
| **HubSpot does not answer** | A fault there, or no internet | Look at HubSpot's status page, try later. Nothing was changed |
| **The certificate is not trusted** | Your company reads HTTPS traffic | Ask your IT for its certificate. Do not switch the check off |

Everything about your computer, Claude and removing is the same as for osTicket:
[list of errors there](https://github.com/JMartynov/support-agent-osticket-installer/blob/main/docs/ERRORS.md).

## Reporting an error

Use the [form](https://github.com/JMartynov/support-agent-hubspot-installer/issues/new/choose). **Never send** a key, a password or the text of a real
ticket. Was a key sent by mistake? In HubSpot open the key and choose *Rotate and expire now*. A security problem goes into
[a private report](https://github.com/JMartynov/support-agent-hubspot-installer/security/advisories/new), never into an issue.
