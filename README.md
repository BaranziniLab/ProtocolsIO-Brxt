# ProtocolsIOAgent

MCP access to Protocols.io public and authenticated protocol metadata for method discovery, citation, and reproducible protocol review.

This repository follows the BioRouter `.brxt` extension convention used by `SPOKEAgent` and `UCSFOMOPAgent`: a root `manifest.json`, Python package under `src/`, and optional bundled skills under `skills/`.

## Tools

- `get_protocolsioagent_status`: report configured environment variables without revealing secrets.
- `get_protocolsioagent_request_plan`: explain whether an API request is read-only or requires explicit mutation approval.
- `call_protocolsioagent_api`: call a platform API endpoint with write methods blocked unless `allow_mutation=true`.
- `summarize_protocolsioagent_resource`: summarize a JSON export or API payload without making a network call.

## Configuration

| Variable | Required | Secret | Purpose |
|---|---:|---:|---|
| `PROTOCOLS_IO_TOKEN` | false | true | Protocols.io API token for private workspace access |
| `PROTOCOLS_IO_BASE_URL` | false | false | Protocols.io API base URL |
| `PROTOCOLS_IO_LOG_LEVEL` | false | false | Logging level |


## Build

```bash
uv sync
scripts/build_brxt.sh
```

The bundle is written to `dist/protocolsioagent.brxt`.

## Install in BioRouter

```bash
biorouter extension install dist/protocolsioagent.brxt
```

Add the required secrets with `--secret KEY=value` or configure them in the BioRouter UI.

## License

Apache-2.0. See `LICENSE`.
