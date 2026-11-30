# Unified release gate — 2026-11-30

Status: development branch, **not ready for production cutover or final independent acceptance**.

Verified at 14aaf31: 88 geometry tests, 23 furniture/store/MCP tests (6 overlap), desktop and narrow-screen Chrome native WebGL tests with actual published GLB downloads, and Node House/navigation checks. Facade openings are geometric voids, not installed door/window products. Furniture uses explicit floor positions and published immutable tiers. No automatic complete House furnishing, non-floor placement, full egress, or curved Room/Home persistence is certified. No production data changes.

A transport regression was fixed: the unified registry must establish attested quota context without enabling the old V2 registry. A real ASGI middleware test covers this condition. This quota identity is not OAuth authentication.

## OAuth cutover prerequisite

Read-only inspection: an existing Neon Auth branch already has OAuth 2.1 enabled, client-ID metadata discovery, PKCE S256, and MCP resource configuration. Its public issuer discovery endpoints return 200; the configured Interior production login and consent routes return 404. The default database branch has no Neon Auth integration. Do not create another service or expose provider credentials. Verify issuer/resource binding and use the existing configured provider only after a secure login/consent implementation is tested.

The current candidate still has noauth tools and model-visible project capabilities. To complete authentication: add protected resource metadata and per-tool security declarations/challenges; validate signature, issuer, audience, expiry, subject and required scopes; use server-derived owner identity for private project operations; keep tokens out of tool args, outputs and URLs; update the native editor and verify real ChatGPT OAuth round-trip and cross-owner denial. Do not silently treat network quota metadata as identity or enable the unified flag before these gates. References: https://developers.openai.com/apps-sdk/build/auth/ and https://neon.com/docs/auth/guides/plugins/oauth-provider .

Independent full CI, ARE review, legacy-data migration or expiry decision, and actual production validation remain required. No production deployment was performed.
