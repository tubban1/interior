# Interior no-auth MCP, separate website accounts

Public MCP: https://interior.world2.co/mcp

Nine public MCP tools; all tools announce noauth. No OAuth or legacy
anonymous route. An anonymous 256-bit design key allows exactly one
private design to be read, modified or deleted. The key is returned once
in model-visible tool output, so it remains an explicit OpenAI review risk.
The database stores only a digest-derived owner; design ID alone is not
authority. Exports and private Blender source downloads are not offered.
Room Viewer links are reusable read-only bearer capabilities, valid up to 30 days or until the underlying draft expires/deletes. They never grant editing rights.

Optional MCP design prompts are exposed through `prompts/list` and `prompts/get`
on the same `/mcp` endpoint. These are **not** additional tools:

- `design_room_concepts(room_type, requirements, dimensions_cm="unknown")`:
  compares two functional/visual directions using approved catalog capabilities,
  known room dimensions, actual openings and verified placement. Recipes include
  `children_bedroom`, `tea_room`, `living`, `bedroom`, `study`.
- `review_design_quality(room_type, requirements)`: evaluates functional coverage,
  clearances, storage, visual balance and style, beyond geometry pass/fail.

Optional prompts only guide hosts that implement MCP prompts. They are not
required for automatic layout: when `create_design` receives measured space
and omits `items`, the Python server now generates and validates multiple
candidate arrangements from approved GLBs, using room-specific roles for
children's bedrooms, adult bedrooms, living rooms, dining rooms, tea rooms and
studies and generic multi-use rooms. Up to 85 placement trials per spatial strategy (three strategies) are
bounded by strict production collision/clearance checks. Candidate scores weigh
functional completeness, approved model preferences, furniture usefulness,
central room openness and validation warnings. Required roles and explicitly
requested dining seats cannot be silently dropped. Auto-layout evidence is
stored internally; existing MCP tools/return DTOs are unchanged. Passing the
`items` list explicitly opts out and preserves agent-chosen placements.

This heuristic is not a continuous egress/accessibility certification, does not
infer missing doors/windows, and may truthfully request a larger room or other
approved furniture. The local `prompts/` development archive is not a public
MCP prompt registry. `get_capabilities` lists both public prompts.

Floor-plan overlay convention: room envelope numbers use metres (two decimal
places); furniture footprint pairs use centimetres (up to one decimal place).
Visible labels are numeric only to reduce clutter. Source units remain in the
scene metadata and accessibility description.

The optional Interior Account website uses Neon Managed Auth behind its
own first-party sign-in UI. The site validates a managed session server
side before listing, claiming or deleting account-owned designs.
A claim requires both an authenticated website session and the original
design key, under a row lock. Once claimed, anonymous key access is
revoked: the Agent cannot continue modifying the claimed design through
the no-auth MCP. This is a limitation of this release and requires a
separate delegation design if cross-Agent account editing is required.

Public legal and support: /privacy, /terms, /support.
Optional account: /account.
Domain verification: /.well-known/openai-apps-challenge. It returns 404
until the actual portal-issued token is configured. Never invent a token.

Review package: review_package/plugin.json, review_package/mcp.json,
review_package/review_test_cases.json (exactly 5 positive and 3 negative).
Provisional brand icon must be replaced by the approved logo.
No demo recording or verified operator identity has been supplied.
Published QA-reviewed cloud furniture GLB counts are read live from the
manifest through `get_capabilities` and `/health`; do not rely on old report counts.

Tool schema: docs/contracts/openai_mcp_v3_noauth_candidate.json.
Release blockers: docs/INTERIOR_NOAUTH_SUBMISSION_GATE_V1.md.
The site account is NOT an OAuth substitute for an authenticated
MCP design-account API. Existing OAuth and historic documents do not
authorize a public noauth account data surface.

### Refine room finishes and procedural accent walls (existing tool)

`refine_design` now supports natural-language room styling, including
“把儿童房改成深色组合，墙面增加儿童感，用山丘星空背景墙”.
It modifies the current saved scene rather than rebuilding or moving the
furniture, with normal `expected_revision` optimistic locking and
`undo_design` support. No tenth tool, input-schema or tool-description
change is required.

For agents seeking explicit control, supply **one** existing
`refine_design` call with `operations` (not `item_id`):

```json
{
  "instruction": "深色儿童房、山丘星空背景墙",
  "operations": [
    {"type": "set_finishes", "changes": {
      "floor": {"material": "walnut", "color": "#795640"},
      "wall": {"material": "paint", "color": "#647184"},
      "ceiling": {"material": "plaster", "color": "#F1E9DD"}
    }},
    {"type": "set_wall_theme", "changes": {
      "theme": "hills_stars", "wall_id": "wall_A",
      "base_color": "#273E58",
      "accent_color": "#9EB5A3",
      "highlight_color": "#E9C97A"
    }}
  ]
}
```

`wall_id` may be omitted for automatic selection of a wall at least
140 cm wide **without doors or windows**. Supported themes are
`hills_stars`, `night_sky`, `forest`, `clouds`; removal is
`{"type":"set_wall_theme","changes":{"theme":"none"}}`.
Only valid 6-digit RGB colours and schema-listed room-surface materials
are accepted. The `changes` shortcut also supports
`{"finishes": {...}, "accent_wall": {...}}` when `item_id` is omitted.

A decorative wall is geometrically anchored to the existing wall ID, stored
under the scene's *visual* intent, projected into the signed read-only Viewer
and rendered there as procedural vector meshes. Floor plan marks the themed
wall without adding text labels. It does **not** change the physical wall,
opening, room measurements, window positions or load new remote media.

Limitations: geometry and base GLB materials are fixed to published reviewed
models, but verified upholstery material slots now support reversible
scene-local \`appearance.upholstery_color\` changes without a new Blender tier.
The renderer neutralizes the original baked fabric pigment while preserving
woven contrast, PBR roughness/normal maps and separate wood/metal materials.
Other furniture/material channels remain unavailable until their real
GLB material names and immutable hashes have been audited.
Room-surface material *names* are retained in the scene schema, while the
open-top Viewer currently shades the floor and walls with colour-based PBR;
it does not yet show wood-grain/paint textures or a visible ceiling plane.
This is decorative geometry, not a photo-accurate mural or a verified
construction design.

### Icon-first MCP App controls

The embedded `ui://interior/scene-card-v1.html` scene card and the separate
signed 3D Viewer use inline, self-hosted SVG icons for **floor plan**, **3D
view**, **open interactive Viewer** and **About** controls. Furniture chips
have a category icon and a short visible name; the full form and item ID stay
available through `title` and `aria-label`. Every icon-only action includes
a tooltip, accessible name, visible keyboard focus and native button semantics.
Icons require no external CDN, JavaScript icon runtime, or changes to the 9
frozen MCP tool contracts.

Regression: `python -m unittest tests.test_mcp_app_icon_controls`, with a
separate optional Chromium/Playwright iframe/mobile-desktop interaction probe
(`node tests/browser_icon_ui_qa.js` on developer machines).

### Reference image → factual brief → functional room (November 2026)

No extra MCP tools are required. The calling multimodal Agent sees a reference
image in ChatGPT, invokes the optional \`extract_reference_design_brief\` prompt
if available, and sends *only extracted evidence* to the existing
\`create_design(request, brief=...)\` method. The server **cannot ingest raw
image bytes or \`media_refs\`**, so never claim it performed computer vision on
its own. The accepted \`brief\` map may include:

- \`space_type\`: e.g. \`convenience_cafe\`, \`convenience_store\`, \`bakery_cafe\`;
- \`reference_kind: chat_image_observation\` and honest \`measurement_status\`;
- \`reference_observations\`, \`functional_zones\`, \`uncertainties\` (bounded
  arrays of user-visible phrases, no raw media);
- \`evidence_summary\`, \`must_have\`, \`purpose\`, \`style\`, \`palette\`.

The commercial planner runs *before* generic \`dining\` or \`multi_use\` room
recipes. It cross-checks role identity against **approved and published** GLB
forms. Existing published \`utility_shelf/heavy_duty\` and
\`bar_table/rect\` provide a limited retail shelf and service bar, but as
of this release the required commercial drink cooler, genuine checkout/POS
counter and bakery glass display case are NOT approved/published. Such a
request returns \`status=needs_input\`, \`saved=false\`,
\`missing_roles=[drink_cooler,checkout_register,bakery_display]\`, and
\`available_roles\` so agents can plan real model additions. It MUST NOT be
silently replaced by \`multi_use\` desk + chair + armchair, nor labelled
\`furnished_scene\`. Once these roles receive real reviewed GLBs, the same
commercial planner can select them without a new tool or invented URLs. See
\`docs/COMMERCIAL_ASSET_REQUIREMENTS_20261114.md\`.

If no measured room footprint was provided, only a conceptual brief is
returned. Any dimensions chosen for exploration must be explicitly marked
\`estimated\` and are not a surveyed plan.

### Direct furniture editing in the MCP App

The **embedded** \`get_scene\` card now supports select, drag (floor/axonometric
preview), quarter-turn, cancel, and explicit Save. The host provides the owner
\`design_key\` to the first-party card via standard
\`ui/notifications/tool-input\` for the get_scene invocation; it is held only
in an in-memory closure (not shown in DOM or any URL). Save calls the existing
\`refine_design\` via the MCP Apps \`tools/call\` bridge with
\`expected_revision\`, then refreshes through \`get_scene\` and shows a
successful revision only after the server acknowledges. Servers reject
out-of-bounds placements, door clearance, collisions, invalid offsets and
stale versions. \`undo_design\` retains history. Edit anchors are bounded
\`{"zone":"zone_01","at":"editor","offset_cm":[dx,dy]}\` with optional
\`rotation:{"yaw_quadrant":0..3}\`, not raw/global XYZ.

If a host withholds get_scene tool input, the card can **request** a change
using \`ui/message\`; it explicitly says the preview has *not been saved*
until an agent completes the operation. Host support for message-triggered
agent continuation varies; don't count an accepted message as a write. The
separately opened, signed **GLB 3D Viewer remains read-only** by design; the
new drag/save interactions are in the editable embedded floor and axonometric
preview, not in the full GLB Viewer. No write capability is added to the
public Viewer link or to the external signed token.

Checks: Python \`tests/test_commercial_reference_editor.py\` and in-process
MCP \`tests/test_anonymous_mcp_protocol.py\`; browser iframe interactions at
390px / 1440px: \`node tests/browser_icon_ui_qa.js\`.


### Editable upholstery material parameter (November 2026)

The published Blender GLB and its strict \`params\` and measured bounding box
stay unchanged. For the audited, approved \`sofa/two_seat\`, \`sofa/three_seat\`,
\`sofa/L_corner\` and \`armchair/wood_frame\` variants, a design item may store:

\`\`\`json
{"id":"sofa_main","family":"sofa","form":"three_seat","params":{},
 "place":{"zone":"zone_01","at":"center"},
 "appearance":{"upholstery_color":"#FFFFFF"}}
\`\`\`

The existing \`refine_design\` accepts \`changes={"appearance":
{"upholstery_color":"#FFFFFF"}}\` with an \`item_id\`, or natural-language
instructions such as “把客厅三人沙发改成白色” for a single unambiguous sofa.
For mixed edits use \`operations=[{"type":"edit","item_id":"sofa_main",
"changes":{"appearance":{"upholstery_color":"#FFFFFF"}}}]\`. Existing
\`get_scene\` and signed read-only Viewer project the appearance channel;
\`get_design\` and refine acknowledgments include a compact per-item
appearance summary. This is a genuine visual material edit, **not a new
GLB/Blender export** or an alteration of underlying geometry.

Security: The server checks every appearance override against an exact
\`glb_sha256\` and independently verified material slot name (one of
\`Interior/sofa_fabric\`, \`Interior/linen_oat\`). Only bounded #RRGGBB
upholstery colors are allowed. Browser material rendering clones and
neutralizes *only* the matching fabric albedo map; the original fabric
normal/roughness and all wood/metal materials are preserved. Fabric previews
in the MCP card use the same scene-projected color; the standalone GLB Viewer
is still view-only. Unknown/missing slots, future changed GLB hashes,
arbitrary texture URLs and unsafely broad finish modifications **fail
closed**. \`undo_design\` reverts the scene-level color. Neither any source GLB
nor the 9-tool OpenAI registration contract is modified.

Future model-publishing work: attach a trusted semantic material-channel
mapping and audit it against each published GLB hash as part of the existing
five-stage QA. Then other furniture materials can become editable without
generating a new GLB for every shade; geometry changes still require a
reviewed GLB tier. Until a channel has been explicitly audited, do not
advertise unrestricted per-material editing.

### Unified Blender parametric system (November 2026)

See docs/UNIFIED_PARAMETER_RUNTIME_V1.md. The Mac Blender registry
actually contains 223 forms and 1,237 native parameter definitions;
the older 132-form cloud-indexed view had collapsed many valid numeric
bounds to single published values. Every reviewed published GLB
represent one complete exact parameter tuple.

Agents can inspect the complete native Form registry through
get_capabilities.parameter_system, and individual item source ranges,
enums, exact published tier choices and verified material slots in
get_scene.objects[].parameter_contract. The MCP App exposes controls for
these parameters. Existing refine_design operations support exact param
tier selection and appearance.material_colors for SHA-verified opaque
material channels across all published GLBs; still no new tools.

Source-valid geometry, topology, mechanics or physical material changes
with no actual published GLB return needs_generation/saved=false and
are not shown as applied. A new variant requires the offline Blender
factory, independent QA and published admission. S0 taxonomy-only
candidate forms are NOT automatically renderable. The separate signed
viewer remains read-only; preexisting upholstery_color is compatible.

### P0–P2 unified parameter compiler and low-token catalog (Nov 2026)

See docs/PARAMETER_PLATFORM_P0_P1_P2.md. get_capabilities is now a compact fixed-size ~1.2KB startup summary. Actual 2,973 candidate Family search, paginated Form discovery and precise one-Form schema are available via read-only MCP resource templates and /api/catalog HTTP routes; no new registered MCP tool signatures. The compiler factors 223 native Form schemas into 278 global parameter profiles, 10 Traits, 176 Family profiles and Form-level deltas, verified losslessly against Blender. Vercel uses lazy per-Family recipe shards rather than loading the entire native schema on startup. Onboard new Forms with tools/onboard_model.py propose / sync-source (real Blender) and independently approved GLB material audit, with release-time matching catalog/manifest proposals. No unapproved model is silently published.

### 2026-11-14 comprehensive audit remediation (F01–F11)

See docs/audits/INTERIOR_F01_F11_REMEDIATION_20261114.md.
The seven-gate pipeline now requires independently SHA-pinned item.json
metadata before a first-time Form release. Existing models are immutable.
Tool-only Agents can invoke existing create_design(goal=catalog_search) for
bounded read-only multilingual catalog discovery. get_design returns compact
current scene facts; get_scene retains full interactive parameter contracts.
Optional brief.retry_token enables private safe creation retry, and /ready
checks Postgres separately from /health liveness. 2026-07-28 MCP is a tested
limited stateless adapter alongside existing legacy SDK, not a claim of full
official SDK 2 conformance.

### ARE user-value correction (2026-11-15)

A rectangular multi_use room with an explicit left-living/right-dining
requirement can use zone_plan=living_dining: two virtual functional zones,
not a surveyed partition or a certified accessible corridor. The planner
anchors dining chairs around the real dining table rather than the first sofa.
A bedroom_work recipe uses reviewed bed, desk, chair and lamp assets.
A scene becomes ready only if recognized required furniture and requested
functional zones exist; missing reviewed assets return needs_input, never a
fake published model. Missing measured windows prevent window-relative edits.
See docs/audits/ARE_INTERIOR_REMEDIATION_PLAN_20261115.md for limits.
