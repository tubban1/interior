# Claude Connectors Directory — Interior listing draft (NOT SUBMITTED)

Use this as a **draft** in https://claude.ai/directory/manage. It does not grant legal or security approval.

## Connection

- Connector type: remote MCP server (with MCP App response for `get_scene`)
- Name: Interior
- Endpoint: `https://interior.world2.co/mcp`
- Authentication: currently **No sign in**, anonymous per-draft capability only. Verify this model is acceptable for private write actions with Anthropic before making a public listing.
- Do not advertise access to separate Interior Account data through MCP.

## Listing fields

- **One-liner:** Design and refine measured rooms in interactive 3D with an AI agent.
- **Description:** Interior helps you create measured living, dining and bedroom layouts, arrange approved 3D furniture, and iterate on a private room draft with an AI agent. You can add one furniture item at a time, edit existing objects and room finishes, remove or undo changes, and inspect a browser-based read-only 3D Viewer. The service reports unmet furniture requirements instead of pretending a room is complete. Room dimensions must be supplied by the user for scale-based scenes. Photo uploads are not ingested directly, and results are not construction or building-code certifications. Draft access uses a private per-design key delivered to the Agent.
- **Suggested categories:** Productivity; Design and creativity (use only the portal's real available labels)
- **Product URL:** https://interior.world2.co
- **Documentation URL:** https://interior.world2.co/support (verify this is sufficient as documentation; use real product docs page if requested)
- **Privacy policy:** https://interior.world2.co/privacy
- **Terms:** https://interior.world2.co/terms
- **Support:** agent@world2.co
- **Icon:** existing `review_package/assets/logo.png`, 1024x1024 PNG; confirm brand-owner approval
- **Company:** **PENDING VERIFIED OWNER INPUT** — do not invent a legal entity name or signatory
- **Primary review contact:** **PENDING VERIFIED OWNER INPUT**

## Test & launch

- Test all nine tool names in a **real Claude custom connector** as well as independent ChatGPT MCP.
- Preserve user-specific keys outside public listing and logs. Verify cross-design access denial; verify wrong revision and insufficient dimensions.
- Test one 400x350cm Song-style tea room, add wooden chair, change wall finish, remove and undo, show get_scene and delete the test room.
- Test required unavailable rug -> needs_input, unmeasured-photo cannot become verified real-scale 3D.
- Test display of the MCP App `get_scene` response. Per Anthropic's current MCP App submission requirements, capture **3–5 real, cropped-to-response PNG images with width >=1000px**, with separate paired prompts. Do not use fake, stock or reconstructed UI screenshots.
- Ensure owner has a paid Claude plan with portal submission permission, and agree only to policies the owner has actually read and approved.

Official submission documentation, verified 2026-11-15:
https://claude.com/docs/connectors/building/submission

This draft does not supply proof of Claude client compatibility or a directory receipt; those must be collected after authorized deployment.
