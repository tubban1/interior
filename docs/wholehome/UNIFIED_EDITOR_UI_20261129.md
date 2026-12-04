# Interior unified viewer and brand — 2026-11-29

**Status:** Development branch; not deployed. No assertion of finished
multi-storey House or real production first-person validation.

## Product interaction contract

One Interior project stores real spatial geometry, furniture, and revision
history. Room/Home/House indicate *focus* (one room / one dwelling level /
one complete multi-level building), not separately marketed product versions.
A project can only show a level/floor selector after it supplies genuine
inter-level geometry, floors, stairs and verified connections; do not fabricate
an entire House by merely enlarging the residential plan.

Frontend surfaces:
- Read-only room viewer: `cloud/ui/viewer.html` +
  `cloud/public/viewer.js`;
- Read-only whole-home viewer: `cloud/ui/wholehome.html` +
  `cloud/public/wholehome-viewer.js`;
- Native ChatGPT MCP App editor: one
  `cloud/wholehome/ui/wholehome-card-v1.html` template exposed by
  `wholehome.mcp_tools` (V2) or `unified_mcp` (room/home/project);
  all mutations still go through the server's authorized edit tools.

Shared behavior lives in two audited browser runtimes:
`public/interior-ui-core.js` and `public/interior-navigation.js`.
Read-only viewers import them directly. The MCP editor injects the
**identical checked source bytes** from `wholehome/ui_runtime.py` because
the isolated ChatGPT MCP UI sandbox cannot resolve ordinary relative
`/public/*` imports. This is not a separate rendering engine.

## View modes and click policy

2D: render a real orthographic floor plan. Show external WallGraph
dimensions and envelope measurements by default; never use interior
partition lengths as an exterior boundary. For curved geometry, preserve
analytic length/radius when the source contains it. Labels hide when they
would overlap at mobile scale; the source geometry is never simplified
or replaced and zoom reveals the dimensions.

Furniture: all footprints remain visible, **no dimension labels at rest**.
Click a furniture item once to show only its size; click the same item
again or empty plan space to hide. Clicking another item switches labels.
For a vetted measured bounding box use actual width/depth; otherwise
label `extent_xy_cm` expressly as `占用` (placed occupied footprint), never
pretend it is a precisely measured finished furniture dimension.
Selecting in the native editor is read-only; a drag only *prepares* a
change and explicit Save invokes the existing edit/revision validation.

3D bird's-eye: orbit, pan and zoom around real loaded GLBs, physical
walls and openings. Unavailable GLBs are marked missing; no substitute
mesh is fabricated.

First person: enter inside a genuine floor polygon (even concave), at
1.62m eye height, WASD / arrow keys, Shift to move faster, drag-to-look
and a four-button touch d-pad. Cast 3D rays against loaded wall meshes,
door leaves and published furniture to block intersections. Esc and the
camera controls return to bird's eye. Navigable multi-floor stair
walkthrough is NOT claimed by this UI update; it requires real linked
level geometry and vertical clearance checks in the engine.

## Brand

`cloud/ui/logo.png` (256×256) remains the authoritative Interior brand
source; the site header in both read-only viewers and the native MCP App
uses the same image. `favicon.png` (64×64) and the existing registered
Claude directory icon (460×460) are **derived by resizing that exact
logo**, not independently generated signs. Every UI uses the same
favicon route. No separately named World2 mark is introduced.

## Acceptance boundary

- Node behavioral tests cover the shared dimension model, perimeter
  classification, item size source, toggling and first-person collision.
- Python static tests cover the same source injection into the actual
  native MCP editor, brand dimensions and UI contracts.
- Real Chrome browser regression uses a local, explicitly synthetic
  scene fixture: desktop/mobile 2D selection and first-person controls.
  Its UI fixture is **not** evidence of real paid GLB loads or actual
  production MCP persistence.
- Mandatory before merge/release: restore GitHub Actions billing so the
  independent Ubuntu/Windows matrix actually starts, test native
  ChatGPT iframe with an actual **authorized** scene and real published
  GLBs, verify mobile/touch, and inspect House floor-navigation across
  physically real stairs. All older V1/V2 gate tests remain authoritative.
- This UI change deliberately makes **no new Vercel project or Neon branch**
  and does not change production billing or deployment.
