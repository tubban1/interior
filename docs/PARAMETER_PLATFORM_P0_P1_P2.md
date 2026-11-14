# Interior Parameter Platform — P0, P1 and P2

## Provenance and status

Inventory v4: 30 categories, 2,973 candidate families (2,473 still unenumerated). Actual Blender 5.2.1 source snapshot: 176 registered families, 223 registered forms, 1,237 native parameter field occurrences. Published immutable GLB tiers: 112, each independently admitted. An ontology identity or proposed Form is NOT automatically a verified geometry generator.

Existing nine OpenAI-reviewed MCP tool schemas remain frozen and unchanged. P3 / Code Mode is explicitly out of scope.

## P0 — low-Token progressive discovery

Public get_capabilities returns a fixed-size ~1.2 KB compact JSON envelope rather than the old ~53.5 KB full catalog. The response does not enumerate Forms and remains <1.5 KB when 100,000 Form identifiers are injected into the startup-size test.

MCP read-only resource templates (NOT tools):
- interior://catalog/search/{query} — at most eight ranked Family candidates and honest runtime state
- interior://catalog/family/{family}/{offset} — at most twelve Form records per page
- interior://catalog/form/{family}/{form} — actual native Form parameter contract, material slots and published-tier support, only on demand

Equivalent public GET endpoints support hosts without resource template support:
- /api/catalog/search?q=sofa
- /api/catalog/family/sofa?offset=0
- /api/catalog/form/sofa/three_seat

The service loads a compact 2,973-family discovery index and ranks Family identity and native Form names. Form results distinguish published, native_source, and design_only without inventing assets. No key or user design data appears in public discovery. Ordinary scene creation uses create_design without first downloading any Form schemas; get_scene still supplies contracts for placed objects to support the MCP App editor.

Regenerate index: python tools/build_family_discovery_index.py
Verify index: python tools/build_family_discovery_index.py --verify

## P1 — global semantic definitions, Traits, Family and Form recipes

The compiler in cloud/parameter_compiler.py turns a verified Blender snapshot into:
- 278 compatible (name/type/unit) global parameter base definitions
- 10 reusable semantic Trait groups (dimensions, mechanisms, upholstery, lighting, finish etc)
- 176 Family profiles that inherit shared descriptors and Traits
- 223 Form recipes, declaring generators, keys, structural deltas and SHA fingerprints
- only 283 Form-level delta fields, instead of repeating 1,237 complete parameter descriptions

Exact migration rule: compiled resolution MUST reproduce all original 223 Form descriptors byte-for-byte semantically, including default, enum, min/max, type, unit and description. Hash mismatches or changed original schemas fail checks. New source values do not silently change old signed GLB geometry.

Regenerate: python tools/compile_parameter_registry.py
Verify: python tools/compile_parameter_registry.py --verify

Vercel production/preview uses cloud/parameter_registry/index.v1.json (~193 KB) plus on-demand Family recipe shards under cloud/parameter_registry/families. The full source and full compiled registry are NOT loaded in production startup. LRU caches bound active Family shards. Regenerate and verify shards with:
- python tools/build_parameter_shards.py
- python tools/build_parameter_shards.py --verify

This is a **real inheritance compiler**, not a new set of per-sofa exceptions. Cross-parameter constraints must still be checked by the actual Blender generator and space solver. A shared spelling/type/unit is not proof of identical physical semantics; domain collisions require reviewed namespacing.

## P2 — repeatable onboarding of new models

New Form entry point: tools/onboard_model.py

### Proposal

Create candidate.json, example:

    {
      "family": "sofa",
      "form": "modular_corner",
      "inherit_from": "three_seat",
      "overrides": {"width": {"maximum": 350}},
      "generator": "interior_engine.catalog.items.sofa:actual_existing_callable"
    }

Run:

    python tools/onboard_model.py propose --spec candidate.json --out output/onboarding/sofa/modular_corner/proposal.json

Checks Family identity against the current ontology, unique Form identity, typed source parameter defaults/bounds/enum, inherited deltas, Trait compatibility, actual local generator source, and identical deterministic proposal fingerprints. Existing Form schema mutation is blocked until a distinct versioned migration is reviewed. Output status is needs_generator, generator_source_found_needs_blender_registration or already_registered. NO model is approved or published.

### Real Blender registry sync

Implement and actually register the generator in interior_engine/catalog/items, then run:

    python tools/onboard_model.py sync-source --blender /path/to/blender
    python tools/onboard_model.py sync-source --blender /path/to/blender --apply

This invokes the real Blender process in background (-b -t 1), exports its installed registry, verifies no previous Form disappeared or changed, checks new local generator source, then compiles native descriptors and automatically updates all Family shards. The first call is a dry-run; --apply changes only source metadata in a local Git checkout. It does NOT launch mass production, change GLB URLs, mark reviewed or publish to Vercel.

### Model generation, QA, release and material audits

The existing five-stage factory and independent QA admission must produce and verify a real GLB. The release helper tools/production/publish_ready.py creates both a reviewed manifest proposal and a matching catalog index proposal. A new Form must have a Blender-registered parameter contract, published first/default param tuple, real measured bbox, metadata and layout rules. For a previously indexed Form, manifest.catalog_forms must preserve catalog_index.count and NOT increment just because a new GLB was admitted.

After independent admission and an actual published asset already exist, verify its exact local GLB via:

    python tools/onboard_model.py audit-asset --asset-id ID --glb /path/to/exact-item.glb
    python tools/onboard_model.py audit-asset --asset-id ID --glb /path/to/exact-item.glb --apply

The audit compares exact GLB bytes SHA to the immutable reviewed manifest and all referenced independent admission proofs; extracts only existing embedded GLB material slots and usage. --apply updates the material audit ONLY, never manifest, admissions, release URLs or source GLB. Unapproved assets are refused.

## Required gates

- Original 223 Form descriptors and 112 approved GLB identities must continue working with zero drift.
- get_capabilities payload remains bounded; search ≤8 and Form pages ≤12 even in future large catalogs.
- Vercel must use lazy Family shards; selected Form parameter resolver is exact.
- Proposal rejects non-ontology families, wrong enum/bounds/type, unknown source, duplicate or mutated Form.
- First new Form release proposal includes correct manifest/catalog count parity, actual geometry and independent admissions.
- The existing nine tools, user key privacy, read-only signed Viewer and the real Blender/QA approval workflow remain unchanged.
- Source-valid new geometry without a released GLB continues to respond needs_generation, saved=false, queued=false, not a fake completed scene.

**Not implemented here:** P3 Cloudflare-style code execution, automatic on-demand Blender job queue, auto-approval, and arbitrary live GLB deformation. Do not claim those features are ready.
