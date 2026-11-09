# Space MCP Component Contract — v1 (frozen)

This is the only supported extension seam. A future material/model refinement must register a compatible component rather than alter space, zones or the default arrangement policy.

## 1. Registration and input contract

Place a trusted, locally written Python file in engine/plugins/*.py. The engine invokes register_components(register, param) at startup; registrations are sorted by filename. No remote code, pip installation, arbitrary agent Python or external downloads are permitted. Every family/form pair must be unique; errors are fail-closed.

Each registration supplies all of:

- family: a stable lower_snake_case semantic family (e.g. sofa, table, new cupboard).
- form: a stable shape-family label within that family (e.g. two_seat, L_corner, new tall_narrow).
- generate: a callable with signature def generate(*, name: str, host=None, **validated_params) -> bpy.types.Object.
- parameters: map of keys to {type, description, default, minimum, maximum, enum}; numeric dimensions are in centimetres, angular parameters explicitly document degrees. Do not silently reinterpret units. Frozen family/form + parameter defaults cannot change without version bump.
- metadata: mount enum floor / wall / ceiling / tabletop / host; role; clearance_cm; optional description.
- layout_rules: nonempty list of machine/actionable anchoring, headroom, approach and host rules. Include compatible anchor relation and room functions.
- preview_thumbnail: existing engine-relative PNG, e.g. thumbnails/new_cupboard_tall.png, ideally 512x512 Workbench using the final geometry. New plugins must provide it. Frozen legacy built-ins have null until refinement; this is tracked technical debt.

Engine input validator rejects undeclared parameters, type mismatches, out-of-range numbers and undeclared family/forms. Only local installed plugin registrations can add family/forms. Schema describes the request envelope; catalog.json enumerates currently available components and parameter ranges.

## 2. Blender mesh and metadata rules

Generator must return a single Blender EMPTY root with physically attached child meshes, deterministic hierarchy and no generated IDs/random seeds dependent on time. User-facing inputs are cm; Blender mesh coordinates are metres. The root must have the following versioned custom properties so that bounds, validation and the dimensions list can inspect it:

    v3_family           family string
    v3_form             form string
    v3_params_json      serialized validated/actual parameters
    input_params_json   same parameter payload
    v3_mount            mounting class string
    v3_rule             short layout statement
    v3_clearance_json   serialized explicit clearance values
    round2_type         family string

Call components_v3.stamp(root, family, form, parameters, mount, rule, clearances) to populate metadata and recalculate bounds. Do not mutate global scene transforms or unrelated objects. The solver owns position and final orientation. Model geometry must reflect declared sizes, including drawers, cushions, handles, legs and openings; the dimensions list uses evaluated world bounds.

## 3. Minimal local plugin example (illustrative; no external assets)

    from items import root, cube, wood
    from components_v3 import stamp

    def make_stool(*, name, host=None, width=44, height=45):
        obj = root(name)
        timber = wood("oak")
        cube(obj, "seat", (width, width, 5), (0, 0, height), timber)
        for x in (-width/2 + 5, width/2 - 5):
            for y in (-width/2 + 5, width/2 - 5):
                cube(obj, "leg", (5, 5, height - 4), (x, y, (height - 4)/2), timber)
        return stamp(obj, "stool", "square", {"width":width, "height":height},
                     "floor", "Place near a table without blocking doors",
                     {"aisle_cm":60})

    def register_components(register, param):
        register("stool", "square", make_stool, {
            "width": param("number", "Seat width cm", 44, 35, 60),
            "height": param("number", "Seat height cm", 45, 38, 55)
        }, {"mount":"floor","role":"seating","clearance_cm":60,
            "description":"Solid timber square stool"},
        ["Floor anchored","Use host_side near a table","Door approach >=60cm"],
        "thumbnails/stool_square.png")

The thumbnail file must be supplied before registration. For a v1 design request the component can use zone_center, zone_offset, wall_offset, host_top or host_side. The anchor target must exist at placement time. Host dependency cycles and missing hosts are rejected.

## 4. Acceptance gates for every new or refined form

1. Schema and registry introspection contain correct defaults, explicit range/type descriptions, named family/form and metadata; expected thumbnail exists and matches the form.
2. At minimum one form-limit test at minimum/default/maximum dimensions, plus invalid type and out-of-range rejection without silent clamping.
3. Three identical Blender -b runs yield identical family/form, actual parameters, world position, anchor, dimensional bounds and validation codes. Do not compare PNG file hashes as layout determinism.
4. Independent collision, door 60cm approach, wall/ceiling clearance, floor boundary and host-attachment tests; errors carry machine-readable code/path/message and repair suggestion.
5. Workbench preview 960x540 is measured under 10 seconds excluding process startup; EEVEE hero quality/timeout is separately checked.
6. GLB opens and includes visible geometry/materials; dimension schedule matches cm bounds. No Cycles batch QA, no external resources.
7. Visual QA uses benchmark's brand/style rubric, but benchmark and assets directories are maintained by a different workstream; never overwrite them from this engine.

Known v1 limitations: room-function presets and anchored candidates are deterministic but not a global optimizer; no full pathfinding, door-swing, chair pull-out, occupant ergonomics, load bearing or building-code validation. These must not be presented as checked.
