# Unified MCP release gate — 2026-11-30

One Interior product, shared Room/Home/House/general spatial project UI, project store and revision protocol. No new deployment project, asset store or backwards-compatibility surface.

## This change

- Add explicit `search_assets` read-only MCP tool (query, family page, exact form parameter contract) over the existing bounded catalog. No public internet search, no geometry invention, no writes. Distinguish published, native-source and design-only availability. Nine explicitly named tools instead of eight; resource-only discovery is not an adequate agent workflow.
- Mark `edit_design` destructive because operations can remove/overwrite existing user design data; undo and delete already destructive. All tools explicitly declare read-only, destructive and open-world hints. These hints are not server authorization.
- Improve scope descriptions and capability guidance. One existing MCP Apps UI resource remains shared.

## Evidence

Mac local actual ASGI MCP HTTP, fake database, and focused geometry/core suites: 79/79 passed (`tests.test_unified_mcp_protocol tests.test_unified_design_core tests.test_unified_house_scene tests.test_house_floor_room_topology tests.test_curved_wallgraph_tjunction tests.test_wholehome_curved_wallgraph tests.test_wholehome_curved_geometry tests.test_wholehome_realworld_profile`). Not full CI or live ChatGPT acceptance.

## Release blockers

- Finish floor-aware physical partitions/openings, furniture, full editing and egress validation; arbitrary curved Room/Home must reach validated furnished scene, not geometry-only success. No claim of construction code certification.
- Model-facing anonymous project capability keys are currently returned by create and required by subsequent calls. Before public cutover, establish secure authorization and private UI state/credential handling; do not merely redact a key needed to continue the workflow. Review OAuth 2.1 and server-owned user scoping against current OpenAI guidance.
- Verify MCP Apps UI visibility, CSP, standard bridge, actual ChatGPT host behavior; inspect metadata and result schemas; validate all authorization/invalid requests, and complete ARE reassessment.
- Run existing live cutover inventory read-only; preserve active projects before retiring the legacy tool registry. Current production remains on 16 tools; do not enable unified flag before release gates pass.
- Full Windows/Ubuntu CI at prior head 357fa35 failed without recorded job steps (run 46287325421); exact cause not proven by jobs endpoint. Local tests are not green CI. Production cutover and native plugin rescan/review are separate from source code changes.

References: https://developers.openai.com/plugins/plugin-guidelines ; https://developers.openai.com/plugins/reference ; https://developers.openai.com/plugins/build/mcp-server ; https://developers.openai.com/plugins/deploy/app-review
