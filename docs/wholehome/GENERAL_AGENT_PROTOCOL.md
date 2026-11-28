# Interior — General Spatial Design (Agent ↔ Deterministic Engine)

**One product, one project, one editor; no V1/V2 choice for the end user.**

The user supplies *intent*. **The Agent is the language/research/design
planner. Interior is the deterministic, versioned spatial verifier and 3D
project engine.** No fixed dwelling type, industry, room-function, geographical
rule or area-based template determines what a general `project` may be.

This is an OPEN semantic design protocol, **not** proof that any imaginable
physical object is buildable. Existing WallGraph and the real published asset
catalog are still subject to their actual limitations.

## Automatic agent routing

1. Interpret the user's free-form goal, building use, boundaries, relationships,
   desired objects, aesthetics and non-negotiable constraints. Do not ask users
   to select a V1/V2 mode or to name `plan_design`.
2. Use `scope=project` with `project.schema=interior.general.program.v1` for
   open-ended residential, commercial or other interior spatial programs.
   The dedicated `room` and `home` branches are conveniences, **not** the
   limits of the Interior product.
3. Produce explicit centimeter spatial polygons and semantic connections
   **as an Agent proposal**. If the user did not measure them, set
   `coordinate_basis="concept"` and label every resulting design conceptual.
   Even where the user measured walls, opening locations synthesized by the
   Agent are called out under `agent_proposed_opening_positions`.
4. The Agent may propose 2–3 independently different spatial compositions
   (changed graph, zones, proportions, function arrangement), calling the
   **same** read-only `plan_design` for each. Interior independently validates
   every proposal. A mere mirror image does not automatically count as a
   topologically different design.
5. Use catalog discovery and `furnish_request` or published, relationship-
   anchored `published_items`. The room purpose is arbitrary user language;
   the V1 compiler may use `multi_use` internally for unfamiliar functions,
   **but the public project and scene retain the exact intended function**.
6. The verifier checks WallGraph geometry, overlapping/adjacent space
   boundaries, area constraints, real walls/openings, published GLB assets,
   passage and full G8 circulation for multi-space projects. When the program
   supplies `site_outline_cm`, it additionally checks G9: the wall-centreline
   union exactly equals that outline, including L/U courtyards and voids.
   The same G9 applies to every edit/undo.
7. Iterate on returned failures; **never delete unsupported mandatory
   requirements merely to make a test pass**. Put unknown hard constraints in
   `mandatory_unverified`. A non-empty list prevents creation.
8. Create only after read-only planning succeeds and the user chooses one
   verified option. `create_design -> get_scene -> get_design -> edit_design`
   uses existing private keys, revisions and native 2D/3D. Never expose
   `project_key` or embed it in a URL.

## Shape and material boundaries

* Supported: exact orthogonal rectilinear spaces and their unions, including
  irregular and U-shaped outlines; any semantic room purpose and an arbitrary
  connected set of up to 20 enclosed spaces; approved furniture/materials.
* NOT yet supported: curved/non-orthogonal wall geometry; immutable structure
  such as load-bearing columns without a verified structural geometry model;
  multi-level connections; building-code/fire-egress certifications; arbitrary
  unpublished GLBs. Report these limits, do not quietly approximate.
* For a clear/empty conceptual floor, `allow_empty_project=true` must be
  explicit. A furniture request may not be silently omitted to claim success.
* This core **does not infer exact geometry from natural language**. The
  Agent proposes conceptual polygons using its own reasoning, optional
  research and context. The core rejects unverifiable or inconsistent plans.

## Example — an unusual purpose with no hard-coded industry category

```json
{
  "schema": "interior.design.brief.v1",
  "scope": "project",
  "design_domain": "artist-run ceramics studio",
  "project": {
    "schema": "interior.general.program.v1",
    "intent": "Gallery and pottery workshop, with a proper separate kiln workzone",
    "coordinate_basis": "concept",
    "allow_empty_project": true,
    "spaces": [
      {
        "id": "gallery",
        "purpose": "customer-facing ceramics exhibition",
        "boundary_cm": [[0,0],[500,0],[500,450],[0,450]]
      },
      {
        "id": "kiln_zone",
        "purpose": "glazing and kiln workshop",
        "boundary_cm": [[500,0],[800,0],[800,450],[500,450]]
      }
    ],
    "connections": [
      {"id":"main_entry","from_space":"gallery","to_space":"exterior","entrance":true},
      {"id":"inner_door","from_space":"gallery","to_space":"kiln_zone","type":"door"}
    ]
  }
}
```

The example is a **conceptual** layout for protocol verification, not a
certified pottery-studio fire or ventilation design. A real kiln installation
has external mandatory engineering constraints requiring separate review.

## Status and release gate

This implementation lives on **draft PR #203** and is not the currently
published World2 Interior plugin. All examples above are developmental and
not measured as a statistical global coverage percentage. Before release:

- Verify production plugin can discover `scope=project` from ordinary
  natural-language user input without the user knowing tool names
- Test visual GLB and room outline consistency in native ChatGPT editor,
  including project revision, drag, reopen and material edits
- Verify real Neon auth, per-user quotas, idempotency, source provenance and
  safe treatment of legacy active V1 drafts
- Pass full cross-platform CI and integrate the approved work in #199 without
  silently restoring house-type presets as the only design route
- Review error handling, security and performance under real tool invocation
