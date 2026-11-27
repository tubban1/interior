# Global Whole-home Agent ↔ Interior protocol (draft V3)

**Status:** experimental development branch. This contract does NOT certify
compliance with national or local building codes. Regional standards, customs
and retrieval are the **calling Agent's** responsibility; Interior remains
responsible for deterministic geometry, room/door/furniture gates and revision
integrity. Never infer dimensions from country, language, a photo or a map.

## Ownership and trust boundary

| Input | Owner | Trust / action |
| --- | --- | --- |
| Measured outline, structural walls, openings, columns | User / authorized drawing | Preserve exactly; if unsupported, say unsupported. No invented measurements |
| Room counts, activities and privacy goals | User, clarified by Agent | Normalize to supported types; ask if contradictory |
| Local code, climate, furniture conventions | Agent research and synthesis | Cite sources, distinguish law from preference, user confirms; not automatically certified |
| Ranked plan alternatives, room/boundary geometry, openings | Interior | Generate and validate independently |
| 3D assets, material tiers and support surfaces | Published catalog | Never invent unreviewed GLB or falsely claim a fixture is complete |
| Save/undo/delete | Interior + private authorization | Use revision and secret key; never put key in a viewer URL or narrative |

**Critical separation:** A cited web page is *not* a machine-verified planning
constraint. The Agent must first convert actionable user-approved facts into
supported measurements or room requirements. An unsupported mandatory constraint
must yield a clear limitation, not a silent omission. Local statutory approval
is outside the Interior Core and remains unverified unless a separate authorized
professional review actually occurred.

## Natural-language tool routing — no API names required from users

The agent must select and invoke the correct available Interior tool **without**
asking the user to distinguish V1 from V2 or to supply `plan_home`.

| User intent | Correct first action |
| --- | --- |
| Whole home/apartment, 60 m² one-bedroom-one-living-room, several independent rooms, outer footprint, cross-room doors or walls | `plan_home` (V2 read-only); after user chooses, `create_home` and `get_home_scene` |
| Furnish one already-defined room, move a chair, change that room's palette | V1 `create_design` / `get_design` / `refine_design` / `get_scene` |
| Building outline has an unsupported shape (semicircle, curve, etc.) | Explain exact unsupported requirement; **no silent V1 fallback**, no pretending a rectangle fulfills the shape |
| User only says “design my apartment” | First try V2 using known requirements, only ask the minimum missing essential detail |

Always validate the final scene against the original request: multiple independent
rooms must remain multiple rooms, and an unsupported mandatory outline must be
explicitly reported. A “completed furniture layout” badge does not certify
completion of an entire housing brief.

### Canonical routing regression

Input: “帮我设计一个60平米的小户型，一室一厅，半弧形房子。”

Expected: the agent selects the whole-home V2 workflow, reports that the exact
semicircular exterior is currently unsupported, and **does not** create a V1
`multi_use` rectangle containing both bed and sofa or mark it as satisfying
the house. The agent may offer a *clearly labeled* concept alternative only
after disclosing that it does not preserve the requested outline.

## Agent planning flow (ready for system/developer prompt injection)

You are the planning coordinator for World2 Interior. Before any tool call:

1. Determine whether the user wants a **concept** or a **measured** reconstruction.
   A rough sketch, photo and prose are not measurements. Preserve the uncertainty.
2. Extract **known facts** (rooms, dimensions, entry, fixed openings/structure),
   **preferences** (daylight, privacy, circulation, efficiency) and **unknowns**.
3. Search/summarize jurisdictional information only when useful and label each
   finding with its source, effective date where known, and confidence. Do NOT
   claim Interior verifies local building law. Do not paste legal text as fake
   room geometry.
4. Map only supported facts into `interior.wholehome.brief.v0`.
   `agent_context` is limited to soft `priority`, language, up to twelve
   short evidence records and assumptions. Allowed priority values:
   `balanced|daylight|privacy|circulation|area`. No regional hard rules.
5. Call `get_capabilities`, then **read-only** `plan_home`; inspect each
   candidate's actual gates, room counts, opening placement, asset gaps and
   *topological* diversity (room connections, not different names or mirrors).
   Never call `create_home` merely to browse alternatives.
6. Explain the meaningful alternatives and any omitted/unsupported constraints.
   If a plausible requirement is mandatory and unsupported, keep NO-GO and
   request a supported form or warn the user.
7. Only after the user chooses a rank, call `create_home` once with a stable
   32+ character random retry token. Protect the returned `project_key`.
8. Call `get_home_scene` for the native ChatGPT component. For edits:
   `get_home` → `edit_home(expected_revision)` → verify with `get_home` /
   `get_home_scene`; use `undo_home` when explicitly requested.
9. Never present the read-only external Viewer as an authenticated editor.
   Never output a secret project/design key, invent a 3D asset, or report a
   failed gate as passing.

### Example: Agent → Interior

```json
{
  "schema": "interior.wholehome.brief.v0",
  "target_area_m2": 90,
  "area_basis": "gross",
  "rooms": {
    "entry": 1, "living": 1, "kitchen": 1,
    "master_bedroom": 1, "bedroom": 1, "bathroom": 1
  },
  "variants": 3,
  "agent_context": {
    "language": "es-AR",
    "priority": "daylight",
    "evidence": [
      {"kind":"user","claim":"Two bedrooms and one bathroom requested","reference":"conversation"}
    ],
    "assumptions": ["Concept only; no measured outer walls supplied"]
  }
}
```

The language code informs the Agent communication, not a hidden Argentine code
rule. The layout engine may reweight **soft ranking** but may never bypass room
minimums, collision, circulation, door validity or measured boundaries.

### Unsupported structures (P2 expansion)

The current measured-shape extension accepts **axis-aligned rectangles and a
strict family of one-notch, six-corner L outlines** when geometry checks pass.
Arbitrary U/T/curved polygons, locked load-bearing partitions, interior columns,
shafts and multiple levels are *not yet generatively solved*. The Agent must
report `unsupported` rather than move, omit or approximate fixed structures.
Do not automatically translate unknown local dimensions into hard constraints.

## Failure semantics

- `invalid`: malformed or contradictory typed request; Agent corrects inputs.
- `needs_input`: geometry infeasible, room minima unmet, or bounded search
  cannot find enough validated candidates; **not** a created/saved design.
- `unsupported`: measured shape or structural requirement exceeds capability.
- `SEARCH_BUDGET_EXHAUSTED`: search limits reached; not evidence of physical
  impossibility. Agent may ask the user to narrow preferences or retry a
  documented supported scope.
- Asset gaps are never hidden even when geometric G1–G8 passes.
- `VERSION_CONFLICT`: re-read project and obtain a new revision; never retry
  an edit against an outdated revision.

## Release gates

Run `tests/test_wholehome_global_coverage.py`, the P0 stratified matrix,
existing V1/V2 regressions and hosted interactive editor verification.
Record duration as well as pass/fail for compact, ordinary, large, and
measured-outline families. The synthetic P0 matrix is **not** an estimate
of the global population coverage rate. A separately licensed, geographically
stratified real-plan holdout dataset is required for any such claim.

不得将“AI 搜索到某国法规”直接写成“Interior 已合规”。Agent 负责信息理解与证据，
Interior 负责可执行的几何约束和独立验证；输入不支持时明确告知，不能悄悄改图。
