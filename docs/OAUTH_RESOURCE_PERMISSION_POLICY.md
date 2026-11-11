# Interior MCP OAuth Permission Contract (Neon Managed Auth, 2026-11-11)

The single protected resource is `https://interior.world2.co/mcp`. This resource accepts only a cryptographically verified OAuth access JWT from the configured Neon Managed Auth issuer. JWT verification checks Ed25519/EdDSA (or supported preexisting RS256/ES256), public JWKS, exact issuer, exact audience, `exp`, `iat`, `sub`. An opaque user ID is never accepted from a tool argument or user prompt.

## Consent and scopes

Neon Managed Better Auth's currently advertised scopes are standard OIDC: `openid`, `profile`, `email`, `offline_access`. Its management integration does not currently expose a way to add `interior:design:read/write/delete` to the issuer's `scopes` configuration. Standard OAuth tokens **must not** be treated as powerful Interior tokens by default.

The operator may set `INTERIOR_OAUTH_RESOURCE_PERMISSION_POLICY=all_design_actions` on the **isolated Interior deployment**. Only when configured with a verified `*.neon.tech` issuer, verified audience matching this exact MCP URL, valid user subject and `openid`, the resource verifier gives the Interior internal authorization checks all three action permissions. This models a single full-resource consent grant, not separately selectable read/write/delete scopes.

The first-party Interior consent UI must explicitly disclose: the Agent can read saved designs; create new designs; add/refine/remove furniture; undo; and permanently delete an owner's design **when requested**. The OAuth token is only valid for the exact `/mcp` audience, not arbitrary other apps. The entire release must be tested for cross-account denial, missing audience, token expiry, forged EdDSA signatures, client credential token without `openid`, and revoked client authorization.

If fine-grained permissions are required later, configure and issue genuine custom scopes at the OAuth provider. Do **not** silently claim the existing default OIDC scopes provide selective permissions, nor add a parallel unsecured API.

The policy flag does not disable the Owner check in Postgres, expected revision checks, or request resource caps. `delete_design` remains marked destructive in the nine-tool contract; clients should ask the user for confirmation.

## Release readiness

- Local algorithm/policy tests do not prove actual OAuth success.
- Real user OAuth flow must complete sign-in → explicit consent → code/PKCE → JWT → authenticated `tools/call`; verify denial for missing/malformed Token.
- No claimed product completion until QA-approved/publicly readable GLBs and actual ChatGPT inline `ui://` are tested.
