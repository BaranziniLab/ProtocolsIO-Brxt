"""ProtocolsIOAgent MCP server."""

from __future__ import annotations

import base64
import json
import logging
import os
from typing import Any, Literal

import httpx
from fastmcp.exceptions import ToolError
from fastmcp.server import FastMCP
from fastmcp.tools.tool import TextContent, ToolResult
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

logger = logging.getLogger("ProtocolsIOAgent")

READ_METHODS = {"GET", "HEAD", "OPTIONS"}
WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


class ProtocolsioagentConfig(BaseModel):
    """Runtime configuration for ProtocolsIOAgent."""

    base_url: str = Field(default_factory=lambda: os.getenv("PROTOCOLS_IO_BASE_URL", "https://www.protocols.io/api/v3"))
    log_level: str = Field(default_factory=lambda: os.getenv("PROTOCOLS_IO_LOG_LEVEL", "INFO"))


def _configured_env(keys: list[str]) -> dict[str, bool]:
    return {key: bool(os.getenv(key)) for key in keys}


def _headers() -> dict[str, str]:
    headers = {"Accept": "application/json", "User-Agent": "BioRouter-protocolsioagent/0.1"}
    token = os.getenv("PROTOCOLS_IO_TOKEN")
    if not token:
        return headers
    auth_header = "BearerOptional"
    if auth_header == "Basic":
        encoded = base64.b64encode((token + ":").encode()).decode()
        headers["Authorization"] = f"Basic {encoded}"
    elif auth_header in {"Bearer", "BearerOptional"}:
        headers["Authorization"] = f"Bearer {token}"
    elif auth_header == "Modal":
        token_id = os.getenv("MODAL_TOKEN_ID", "")
        headers["Authorization"] = f"Token {token_id}:{token}"
    return headers


def _join_url(base_url: str, path: str) -> str:
    if path.startswith("http://") or path.startswith("https://"):
        return path
    return base_url.rstrip("/") + "/" + path.lstrip("/")


def _result(payload: Any) -> ToolResult:
    return ToolResult(content=[TextContent(type="text", text=json.dumps(payload, indent=2, sort_keys=True))])


def create_server(config: ProtocolsioagentConfig) -> FastMCP:
    logging.basicConfig(level=getattr(logging, config.log_level.upper(), logging.INFO))
    mcp = FastMCP("ProtocolsIOAgent")

    @mcp.tool(
        name="get_protocolsioagent_status",
        annotations=ToolAnnotations(
            title="Get ProtocolsIOAgent configuration status",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=True,
        ),
    )
    def get_status() -> ToolResult:
        """Report which required credentials are configured without revealing secrets."""
        return _result({
            "service": "Protocols.io",
            "base_url": config.base_url,
            "documentation": "https://www.protocols.io/developers",
            "configured_env": _configured_env(["PROTOCOLS_IO_TOKEN", "PROTOCOLS_IO_BASE_URL", "PROTOCOLS_IO_LOG_LEVEL"]),
            "read_methods": sorted(READ_METHODS),
            "write_methods_blocked_by_default": sorted(WRITE_METHODS),
        })

    @mcp.tool(
        name="get_protocolsioagent_request_plan",
        annotations=ToolAnnotations(
            title="Plan a Protocols.io API request safely",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=True,
        ),
    )
    def request_plan(
        path: str = Field(description="API path or full URL to inspect."),
        method: str = Field(default="GET", description="HTTP method to evaluate."),
    ) -> ToolResult:
        """Return a safety plan before calling a platform API endpoint."""
        method_upper = method.upper()
        return _result({
            "url": _join_url(config.base_url, path),
            "method": method_upper,
            "is_read_method": method_upper in READ_METHODS,
            "requires_allow_mutation": method_upper in WRITE_METHODS,
            "credential_present": bool(os.getenv("PROTOCOLS_IO_TOKEN")),
            "examples": ["/protocols", "/protocols/{id}", "/search"],
            "guidance": "Use read-only calls first. For write, launch, delete, upload, or notebook-edit operations, ask the user for explicit confirmation and pass allow_mutation=true.",
        })

    @mcp.tool(
        name="call_protocolsioagent_api",
        annotations=ToolAnnotations(
            title="Call a guarded Protocols.io API endpoint",
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=False,
            openWorldHint=True,
        ),
    )
    def call_api(
        path: str = Field(description="API path or full URL."),
        method: Literal["GET", "HEAD", "OPTIONS", "POST", "PUT", "PATCH", "DELETE"] = Field(default="GET"),
        query: dict[str, Any] | None = Field(default=None, description="Query parameters."),
        json_body: dict[str, Any] | None = Field(default=None, description="JSON body for non-GET calls."),
        allow_mutation: bool = Field(default=False, description="Must be true for POST/PUT/PATCH/DELETE requests."),
        timeout_s: float = Field(default=30.0, ge=1.0, le=120.0, description="HTTP timeout in seconds."),
    ) -> ToolResult:
        """Call the configured platform API with write operations blocked by default."""
        method_upper = method.upper()
        if method_upper in WRITE_METHODS and not allow_mutation:
            raise ToolError(f"{method_upper} requests can mutate Protocols.io. Re-run only after explicit user confirmation with allow_mutation=true.")
        url = _join_url(config.base_url, path)
        try:
            with httpx.Client(timeout=timeout_s, follow_redirects=True) as client:
                response = client.request(method_upper, url, params=query, json=json_body, headers=_headers())
            content_type = response.headers.get("content-type", "")
            if "application/json" in content_type.lower():
                body: Any = response.json()
            else:
                text = response.text
                body = text[:20000] + ("...(truncated)" if len(text) > 20000 else "")
            return _result({
                "url": str(response.url),
                "status_code": response.status_code,
                "ok": response.is_success,
                "content_type": content_type,
                "body": body,
            })
        except httpx.HTTPError as exc:
            raise ToolError(f"Protocols.io API request failed: {exc}") from exc

    @mcp.tool(
        name="summarize_protocolsioagent_resource",
        annotations=ToolAnnotations(
            title="Summarize a Protocols.io resource payload",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=True,
        ),
    )
    def summarize_resource(
        payload: dict[str, Any] = Field(description="A JSON object returned by Protocols.io or pasted from an export."),
    ) -> ToolResult:
        """Summarize common resource fields without making a network call."""
        keys = list(payload.keys())
        preview = {key: payload[key] for key in keys[:20]}
        return _result({
            "service": "Protocols.io",
            "top_level_keys": keys,
            "preview": preview,
            "provenance_fields_present": [k for k in keys if k.lower() in {"id", "name", "created_at", "updated_at", "owner", "author", "version", "doi", "url"}],
        })

    return mcp


def main(transport: Literal["stdio", "sse", "http"] = "stdio", log_level: str | None = None) -> None:
    config = ProtocolsioagentConfig(log_level=log_level or os.getenv("PROTOCOLS_IO_LOG_LEVEL", "INFO"))
    logger.info("Starting ProtocolsIOAgent")
    create_server(config).run()


if __name__ == "__main__":
    main()
