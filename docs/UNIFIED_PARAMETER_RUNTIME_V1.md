# Interior — unified native model parameters and published runtime

Status: Native parametric authoring fully indexed; published runtime still
requires approved GLB geometry for physically changed variants. **Never
misrepresent a static GLB as an arbitrarily deformable object.**

## Verified layers (2026-11-14)

| Layer | Evidence | Available capability |
|---|---|---|
| S0 design taxonomy | 1,208 candidate forms, 500 families, 173 semantic types | Design-only; not an implemented Blender/Three.js promise |
| Live Blender 5.2.1 LTS source registry | 223 registered forms, 1,237 native source parameter definitions | Authoritative form-specific types, defaults, min/max, enum and units; can generate offline |
| Older cloud catalog index | 132 registered forms, 772 parameter descriptions | Previously collapsed 571 parameter ranges/choices to a single published GLB tier |
| Published GLB manifest | 112 reviewed and published immutable GLBs | 112 exact baked parameter tuples; no arbitrary geometry at runtime |
| Audited published material channels | 112/112 real GLB JSON chunks checked; 371 occupied material slots; 57 material names | Per-item visual color on verified opaque material slots, preserving PBR normal/roughness and unrelated materials |
| New Blender geometry candidate | 260-cm sofa exported and reimported locally, exactly 260.0 cm wide | Real candidate, NOT approved/published yet |

Of the 223 native source forms, 105 currently have one published tier each;
118 have none. Many S0 design-only forms have no genuine generator source.
This distinction is deliberate.

## One parameter system for Agents and MCP App

- get_capabilities.parameter_system.catalog_forms lists all actually
  source-registered family/form pairs, native parameter names and runtime state.
- get_scene.objects[].parameter_contract returns the current exact approved
  parameters, source-defined bounds/enum/type/unit, values backed by published
  tiers and current audited material slots. It contains no GLB URL or secret.
- refine_design: operations type=edit, item_id=table_main,
  changes.appearance.material_colors = {"oak":"#F6F3EC"} updates
  a specific, verified surface color. All approved GLBs are eligible when
  the precise material slot is verified; not limited to sofas.
- refine_design: operations type=edit, item_id=table_main,
  changes.params = {"diameter":132} validates against true Blender
  native bounds. It only updates the design if an exact approved GLB
  matching the complete parameter tuple is available.
- A source-valid but not-published parameter combination returns
  status=needs_generation, saved=false, queued=false,
  requested_parameters, source bounds, and a deterministic SHA-256
  generation_request handoff with family/form/params/source commit.
  This is a request specification for OWL/Blender, not a queued task.
  The response also includes required_workflow. This is NOT a queued or finished build,
  and DOES NOT mutate the design or pretend an old GLB changed shape.
- Invalid values (type, enum, bounds) fail explicitly. Physical material
  family replacement is different from a colorway and requires Blender.
- The embedded ChatGPT MCP App offers per-selected-item controls for all
  source-native parameters plus editable material colors. Save uses the
  existing revision-locked MCP refine_design; it says needs Blender when
  a geometry tuple is not published. Signed standalone 3D Viewer stays
  read-only. Private owner design keys stay out of DOM and share URLs.
- The optional MCP prompt edit_model_parameters explains the three
  statuses, and the 9 frozen MCP tool schemas are unchanged.

## Demonstrated real geometry, not an invented resize

Mac Blender 5.2.1 LTS factory QA created:
- family/form: sofa/three_seat
- requested width: 260 cm (real source accepts 211–290 cm)
- measured GLB width: 260.0 cm; depth: 86.0 cm; height: 77.112 cm
- GLB bytes: 1,959,608
- SHA256: 928f93083d6509f014a35e99ac956fa31089e2f3f6ad25c1ac2499f5e40e509b
- evidence: output/component_factory/runs/qa-unified-params-sofa260-20261114/
- status: candidate_verified, with Blender reimport success; NOT
  independently approved, staged, or published.

Existing published three-seat sofa width is 235 cm, so a live request
for width 260 must return needs_generation until that exact new variant
completes the actual release gates.

## Production model pipeline still needed for arbitrary geometry

The next phase is an authorized durable offline Blender parameter-build
queue: request fingerprint, idempotency, host and Blender locks, source
generated GLB, real measured bounds, collision checks, material reimport,
desktop/mobile visual QA, independent review, signed admission, publish
immutable blob, promote manifest, and only then retry refine_design.
The existing tools/component_factory/workflow.py and
tools/production/publish_ready.py implement local candidate build and
strict publication gates; they are NOT a continuously connected
on-demand geometry worker. No approval or production release is bypassed.

## Provenance

cloud/source_form_parameters.v1.json: Blender registry.list_items()
export from this Mac checkout, with exact current source ranges.

cloud/material_inventory.v1.json: inspected JSON chunks from 105 published
GLB files using HTTP Range, retaining asset id and GLB SHA for each slot.

Tests: tests/test_unified_parameter_system.py,
tests/test_anonymous_mcp_protocol.py,
tests/browser_parameter_panel_qa.js,
tests/browser_unified_material_qa.js,
tests/browser_upholstery_qa.js and tests/browser_icon_ui_qa.js.
