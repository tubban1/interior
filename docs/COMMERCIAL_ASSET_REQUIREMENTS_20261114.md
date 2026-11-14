# Interior commercial room model gaps — 2026-11-14

Status: **NOT PUBLISHED — cannot claim image-based convenience+café is complete**.

## User scenario (reference screenshot)

Image-based convenience store + light-food café with merchandise shelving,
double-door beverage chiller, service/checkout zone, glass bakery display,
coffee area, customer circulation, some green banquette seating, and warm lighting.
The image and text establish functions and style but **do not establish actual
room dimensions, door/window location or electrical/ventilation requirements**.
Do not reproduce or guess measurements from the screenshot.

## Approved asset coverage at this baseline

| Function | Existing usable approved GLB | What is still missing |
|---|---|---|
| Retail display shelving | \`utility_shelf/heavy_duty\` (industrial approximation) | Dedicated \`retail_shelf\` would improve fidelity |
| Service bar/café counter | \`bar_table/rect\` (table, not cashier) | Functional coffee/service countertop is not modeled |
| Upright glass-door drink chiller | None | **\`beverage_cooler/upright\`** or **\`display_fridge/glass_door\`** |
| Checkout/POS and cash-wrap | None | **\`checkout_counter/pos\`** |
| Enclosed bakery pastry glass display | None | **\`bakery_display/glass_case\`** |
| Light café seating | \`chair/dining_wood\`, \`table/square\`, \`banquette/straight\` | Green finish/actual banquette variant is not guaranteed |
| Warm light | \`lamp/pendant_dome\`, \`wall_washer/linear\` | Location/power unknown |

## Publishing acceptance

For each missing role, model with the existing Blender parametric item
framework, provide true centimetre bounds and support/mount metadata,
render review images in the project style, pass the established 5-stage
QA/review/optimize/publish pipeline and publish a verified GLB URL. Do
**not** add handwritten placeholders to \`cloud/manifest.json\` and never
mark an unreviewed object \`reviewed: true\`.

Proposed target footprints for *design reference only* (not observed from
the picture): cooler approx 80×65cm, checkout approx 150×65cm, pastry case
approx 120×55cm. Actual variants must have measured Blender-derived
bounds, realistic materials/transparency and non-degenerate geometry.
Test standalone item rotation, glass artifacts, bounding box, opening
clearance, stable hashes and cached Viewer rendering. Catalogue approval
and GLB URL publication are separate gates.

Server rollout: \`layout_planner.RECIPES["convenience_cafe"]\` will
automatically reconsider these families when the manifest actually
contains corresponding *reviewed* and *public_url* assets; until then
\`create_design\` intentionally returns a precise block rather than the
misleading residential \`multi_use\` layout in the user's screenshots.
