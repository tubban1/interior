# Parametric Space MCP — Blender validation

Generated on Windows with Blender 5.2.3 LTS; public input units: cm.

## Environment and method

- Folder: C:\Users\i95i\mcp-workspace\space-mcp-prototype
- Room: {'width': 620, 'depth': 500, 'height': 290, 'window_pos': 133, 'window_width': 150, 'window_height': 118, 'window_sill': 108, 'orientation': 'north'} (constant dimensions across all cases).
- Renderer: Cycles CPU, 1280×720, 32 samples, denoising; Workbench 1280×720 orthographic top.
- Same physical Cycles camera location, aim and lens for all three cases.
- Blender built-ins only; no external models or textures.
- 3-D evaluated mesh AABBs (conservative), >=60cm all-wall perimeter clearance for floor furniture.
- Chair-to-table 14cm is a functional seating gap, not an aisle.
- The desired 60cm table wall-B anchor is relaxed inward where needed for seating clearance.
- Window is on wall B, left wall is wall A; front/right walls omitted for cutaway but boundaries enforced.

## Case results

### case01_round_evening

- Table: {"width": 92, "depth": 92, "height": 73, "top_shape": "round", "leg_style": "pedestal", "material": "oak"}
- Chairs: [{"seat_height": 44, "style": "upholstered", "color": "sage"}, {"seat_height": 44, "style": "upholstered", "color": "rust"}]
- Lights: {"length": 300, "bulb_count": 9, "sag": 15, "warm_temp": 2400}
- Atmosphere: evening; wall warm_white; floor oak.
- Layout: **PASS**; wall B table gap 60.0 cm; minimum furniture-wall clearance 60.0 cm.
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\renders\case01_round_evening_cycles.png; render 175.02 s; status OK
- Workbench plan: C:\Users\i95i\mcp-workspace\space-mcp-prototype\renders\case01_round_evening_plan.png; render 8.77 s; status OK
- Blender scene: C:\Users\i95i\mcp-workspace\space-mcp-prototype\renders\case01_round_evening.blend


### case02_rect_daylight

- Table: {"width": 154, "depth": 82, "height": 74, "top_shape": "rect", "leg_style": "four", "material": "oak"}
- Chairs: [{"seat_height": 45, "style": "wood", "color": "oak"}, {"seat_height": 45, "style": "wood", "color": "oak"}, {"seat_height": 45, "style": "wood", "color": "oak"}, {"seat_height": 45, "style": "wood", "color": "oak"}]
- Lights: {"length": 330, "bulb_count": 10, "sag": 12, "warm_temp": 2850}
- Atmosphere: daylight; wall sage; floor oak.
- Layout: **PASS**; wall B table gap 121.0 cm; minimum furniture-wall clearance 60.0 cm.
- Solver note: Wall B 60-cm table target shifted inward by 61.0 cm to leave 60 cm behind all chairs.
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\renders\case02_rect_daylight_cycles.png; render 414.66 s; status OK
- Workbench plan: C:\Users\i95i\mcp-workspace\space-mcp-prototype\renders\case02_rect_daylight_plan.png; render 1.06 s; status OK
- Blender scene: C:\Users\i95i\mcp-workspace\space-mcp-prototype\renders\case02_rect_daylight.blend


### case03_walnut_six

- Table: {"width": 196, "depth": 96, "height": 75, "top_shape": "rect", "leg_style": "four", "material": "walnut"}
- Chairs: [{"seat_height": 46, "style": "upholstered", "color": "cream"}, {"seat_height": 46, "style": "upholstered", "color": "cream"}, {"seat_height": 46, "style": "upholstered", "color": "navy"}, {"seat_height": 46, "style": "upholstered", "color": "navy"}, {"seat_height": 46, "style": "upholstered", "color": "cream"}, {"seat_height": 46, "style": "upholstered", "color": "cream"}]
- Lights: {"length": 440, "bulb_count": 16, "sag": 22, "warm_temp": 2550}
- Atmosphere: evening; wall warm_white; floor walnut.
- Layout: **PASS**; wall B table gap 126.05 cm; minimum furniture-wall clearance 60.0 cm.
- Solver note: Wall B 60-cm table target shifted inward by 66.1 cm to leave 60 cm behind all chairs.
- Cycles: C:\Users\i95i\mcp-workspace\space-mcp-prototype\renders\case03_walnut_six_cycles.png; render 454.79 s; status OK
- Workbench plan: C:\Users\i95i\mcp-workspace\space-mcp-prototype\renders\case03_walnut_six_plan.png; render 0.91 s; status OK
- Blender scene: C:\Users\i95i\mcp-workspace\space-mcp-prototype\renders\case03_walnut_six.blend


## Visual QA

Automatic geometry PASS does not imply an aesthetic PASS. Actual image inspection notes to be appended.

## Known prototype limits

- Conservative evaluated-mesh AABBs, not triangle-level collision narrow phase.
- 60cm exterior-wall ring only; no connected walking-path planning among chairs.
- Chair pull-out space (65cm) is metadata, not movement-tested.
- Emissive bulb shader plus actual point lights every third bulb; not photometric certification.
- Procedural visualization models rather than certified manufacturing joinery.

## Re-run

Run from this folder in PowerShell:
  & "C:\Users\i95i\AppData\Local\Programs\Blender\blender-5.2.3-windows-x64\blender.exe" -b -t 8 --python run_all.py

## Visual inspection — observed, not auto-scored

- Case 1: The oak round pedestal table and two different-color padded chairs are legible and do not intersect, but the small set is stranded against the rear wall in a 620 × 500 cm room. The large rug lies mostly in empty foreground and does not actually support the dining group. Composition is sparse rather than cozy.
- Case 2: Four wooden chairs face the rectangular table and the positions read coherently. However the near-white oak, wall, table and daylight wash into each other; the small chair rails lack contrast and appear flimsy at this framing.
- Case 3: Six upholstered chairs surround the big table cleanly, with a visually balanced 2+2+1+1 seating plan. The walnut tabletop reads too peach/light under the strong evening key and the large rug still dominates the foreground. Good placement does not mean good material fidelity.
- Across cases: Native 2400–2850K bulbs visibly emit; their spill appears subtle because diffuse room lighting is too strong. The evening rooms look nearly like daytime, despite warm bulbs. Lighting and wood material response should be iterated.
- The first plan-camera attempt used 5.6 m as if orthographic scale were image HEIGHT; Blender treats it as WIDTH. It cropped the room. All three final Workbench plans have been regenerated at 10.4 m scale with flat shading, higher-contrast footprint boundaries and the complete room in view.
- Image inspection was performed on local scaled JPEG previews of the real 1280 × 720 render outputs; previews were made solely for manual review. Original Cycles PNGs were not altered.
- Aesthetic judgment: geometry/layout PASS for all three, aesthetic/readability NEEDS IMPROVEMENT (particularly day/evening contrast, rug alignment, oak/walnut material separation, and scene 1 empty-space handling).
