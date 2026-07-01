---
name: protocols-io-methods
description: Use ProtocolsIOAgent when working with Protocols.io platform data, API resources, provenance, or reproducibility checks from inside BioRouter.
license: Apache-2.0
user-invocable: false
---

# ProtocolsIOAgent Skill

Use this extension to find, inspect, and cite protocols. Prefer public protocol reads unless the user explicitly provides a token for private workspaces.

## Operating rules

- Start with `get_protocolsioagent_status` to confirm whether credentials and base URLs are configured.
- Use `get_protocolsioagent_request_plan` before any endpoint that may create, update, launch, upload, or delete a resource.
- Prefer read-only `GET` requests through `call_protocolsioagent_api` while exploring.
- Do not pass `allow_mutation=true` unless the user has explicitly approved the exact operation, target resource, and expected side effect.
- Preserve platform IDs, versions, owners/authors, timestamps, and URLs in any report.
- Never print API tokens, passwords, bearer headers, or session cookies.

## Useful starting endpoints

- `/protocols`
- `/protocols/{id}`
- `/search`
