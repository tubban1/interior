"""Only verified MCP OAuth context can identify a user.

No model-supplied owner IDs, creator secrets, request headers, or URL params
are accepted as user identity. Actual OAuth 2.1 token validation/metadata must
be configured on the MCP resource server before enabling production writes.
"""
from __future__ import annotations

from mcp.server.auth.middleware.auth_context import get_access_token

from engine import CloudError

READ = "interior:design:read"
WRITE = "interior:design:write"
DELETE = "interior:design:delete"


def actor(scope: str) -> str:
    """Return a stable authenticated subject for a verified scoped MCP token."""
    token = get_access_token()
    if token is None:
        raise CloudError("AUTH_REQUIRED",
                         "Connect Interior using OAuth before accessing private designs")
    if scope not in token.scopes:
        raise CloudError("INSUFFICIENT_SCOPE",
                         "This connection does not have permission for that design action")
    subject = token.subject
    if not isinstance(subject, str) or not 1 <= len(subject) <= 180:
        raise CloudError("AUTH_IDENTITY_MISSING",
                         "OAuth connection must identify a user account")
    return subject
