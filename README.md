# ProtocolsIOAgent

Search and read protocols.io protocols for method discovery, citation and reproducible protocol review. Your access token goes only to www.protocols.io.

Current version: **0.2.0**

This is a Biorouter extension (a `.brxt` bundle) built on the BRXT adapter kit
1.0.0. Install it from BAAM in Biorouter, or from a file:

```bash
biorouter extension install dist/protocolsioagent.brxt
```

## Tools

- `protocolsio_status`: shows which targets are configured, their routes and which settings are present. It never shows a value and makes no network call.
- `protocolsio_get`: reads from a target. It sends `GET`, or `POST` on routes declared as reads, and is marked read only, so Biorouter's Smart approval runs it without asking.

## Targets

| Target | Base URL | Credential | Reads | Writes |
| --- | --- | --- | --- | --- |
| `protocolsio` | `https://www.protocols.io/api/v3` | `PROTOCOLS_IO_TOKEN` (bearer, optional) | GET `/**` | none |

## Settings

| Variable | Required | Secret | Purpose |
| --- | --- | --- | --- |
| `PROTOCOLS_IO_TOKEN` | no | yes | protocols.io client access token. The v3 API answers 'Authorization token is not correct' without one. |
| `PROTOCOLS_IO_LOG_LEVEL` | no | no | Logging level |

## How it protects your credentials

- Each credential is attached only to requests for its own target's host. A full URL
  that names another host, a path starting with `//`, plain `http` and a redirect to
  another host are all refused, so a prompt that names a URL cannot move a key off
  the service it belongs to.
- Reads use `GET`, or `POST` on the routes declared as reads. Writes go through a
  separate tool that Biorouter asks you to approve every time, and only to declared
  routes.
- The extension never runs a local command. Use Biorouter's Developer shell for that.
- Credential values never appear in tool results, error messages or logs.

## Develop and release

```bash
uv sync
uv run python -m unittest discover -s tests -v   # contract tests and leak suite
uv run python scripts/build_brxt.py               # writes dist/protocolsioagent.brxt and SHA256SUMS
uv run python scripts/version.py X.Y.Z            # moves every version string together
```

Push a tag `vX.Y.Z` equal to the manifest version to publish a release. The release
workflow refuses any other tag. Do not edit `src/protocolsioagent/_kit/` or `tests/kit_testing/`:
they are vendored from the kit in the Biorouter repository
(`scripts/brxt-adapter-kit/`, documented in `docs/extensions/brxt-adapter-kit.md`).

## License

Apache-2.0. See `LICENSE` and `NOTICE`.
