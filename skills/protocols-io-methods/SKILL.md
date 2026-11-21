---
name: protocols-io-methods
description: "How to call ProtocolsIOAgent's tools to search and read protocols."
---

# Calling ProtocolsIOAgent

This skill says how to call the ProtocolsIOAgent extension's tools. For the method itself, use the BAAM skill `experimental-design`.

## Tools

- `protocolsio_status`: shows which targets are configured, their routes and which settings are present. It never shows a value and makes no network call.
- `protocolsio_get`: reads from a target. It sends `GET`, or `POST` on routes declared as reads, and is marked read only, so Biorouter's Smart approval runs it without asking.

## Targets

| Target | Base URL | Credential | Reads | Writes |
| --- | --- | --- | --- | --- |
| `protocolsio` | `https://www.protocols.io/api/v3` | `PROTOCOLS_IO_TOKEN` (bearer, optional) | GET `/**` | none |

## Rules

- Call `protocolsio_status` first. It shows which targets are configured and which
  settings are missing, without showing any value.
- Pass `path` relative to the target's base URL, for example `/protocols`. Put
  query values in `query`, not in the path.
- A full URL is accepted only on the target's own host. The extension refuses any
  other host, so do not try to reach other services through it.
- Never put a credential in a tool argument. The extension attaches it.
- This extension is read only: it has no write tool.
