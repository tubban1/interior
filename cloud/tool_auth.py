"""One no-auth MCP tool surface. Website sessions are never MCP credentials."""
from __future__ import annotations

from mcp.types import ListToolsRequest, ListToolsResult

NOAUTH_ONLY = [{"type": "noauth"}]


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
