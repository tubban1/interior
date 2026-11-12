"""Declare OAuth/no-auth alternatives on exact MCP tool descriptors.

ChatGPT checks both the top-level securitySchemes and _meta securitySchemes
for mixed-auth plugin linking. The server still enforces authorization.
"""
from __future__ import annotations

from mcp.types import ListToolsRequest, ListToolsResult

ANONYMOUS_OR_OAUTH = [{"type": "noauth"}, {"type": "oauth2", "scopes": ["openid"]}]
OAUTH_ONLY = [{"type": "oauth2", "scopes": ["openid"]}]


def annotate_tool_list(server, schemes):
    original = server._mcp_server.request_handlers[ListToolsRequest]

    async def declared(request):
        response = await original(request)
        listing = getattr(response, "root", response)
        if isinstance(listing, ListToolsResult):
            for item in listing.tools:
                # MCP SDK currently retains forward-compatible unknown fields.
                if item.__pydantic_extra__ is None:
                    item.__pydantic_extra__ = {}
                item.__pydantic_extra__["securitySchemes"] = [dict(x) for x in schemes]
                item.meta = {**(item.meta or {}),
                             "securitySchemes": [dict(x) for x in schemes]}
        return response

    server._mcp_server.request_handlers[ListToolsRequest] = declared
