# S0 — Indoor residential / office / retail / hospitality expansion (2026-11-17)

**Scope and source of truth.** Preserve canonical `catalog/home_inventory_open_world.v4.json` (2,973 pre-existing Family identities) and every existing Blender Form descriptor and immutable GLB manifest. This additive S0 proposal does not silently replace the active stage-one queue or claim the new 73 Family candidates are approved.

## Scene-first coverage without breaking functional ontology

- **Home / residential:** study, living, dining, kitchen, bedrooms, storage and shared indoor circulation
- **Office / commercial:** reception, conference, flexible training, video meetings, shared supplies, acoustic privacy and visitor check-in
- **Retail / stores:** gondola shelves, merch fixtures, checkout, payment, returns, apparel displays, fitting rooms and wayfinding
- **Hospitality / customer service:** cafés, bar counters, pastry displays, pickup shelves and restaurant service stations

The scene is an **orthogonal usage tag**, never a new Family. Category remains functional; a specialist `source_group` adds only applicable semantic keys. Existing 2,973 identities remain unchanged. Proposed 73 new Family IDs are provisionally unique by exact ID; before promotion to the full open-world inventory, complete Family-vs-Form semantic-alias review. Outdoor Family names remain in the full universe but are **not dispatched this indoor wave**.

## Parameter inheritance and real authoring

Global typed design vocabulary = 173 original S0 + 33 previous expansion + 10 office/retail specialized semantics = **216**. This is a design vocabulary, **not** the compiled Blender parameter registry: the current `cloud/parameter_registry/index.v1.json` has 524 native semantic descriptors across 243 existing Form recipes. Their actual types, defaults, enum choices and min/max are not rewritten. Compiler and shard indexes remain unchanged until a native Form passes source registration and descriptor-migration QA.

Hierarchy: **typed global semantics → functional Category or optional specialist domain → Family assembly/material role → Form-specific, measurable constraints + geometry/anchors → editable Instance values**. Examples: `aisle_clearance_cm` belongs to retail fixture and layout planning; `customer_reach_cm` is not `staff_reach_cm`; `width_cm` has no universal hardcoded bounds. Each new Form author must explicitly map semantic keys to real native parameters and prove that changing them changes the relevant geometry. No numeric bounds, building compliance, mechanical certification, or published status can be inferred from this S0 addendum.

## Stage flow

**S0:** read `catalog/s0_indoor_commercial_extension.v1.json` and `catalog/s0_indoor_semantics.v1.json`; audit uniqueness, professional domain semantics, near-synonyms and topology before signing a new Family.

**S1:** use `catalog/s0_indoor_priority_worklist.v1.json` (500 indoor candidates, ranked, source SHA-pinned). Its 10-slot scene preference is **4 office / 4 retail / 1 home / 1 hospitality**. All initially marked **not scheduled, not built, not ready**. After a Form is authored, recheck published manifest and prior host/archived SHA evidence to avoid duplicate production.

**S2:** ChatGPT directly authors Blender generator source and runs Blender in the locally locked `-b -t 1` process; collects build/inspect/GLB re-import and real multi-angle previews. Same Family/Form+parameter profile has one mutable working candidate. Failed attempts are not models.

**S3:** independent vision reviewer checks actual image SHA and geometry/material scores. The builder cannot self-sign an independent review. Two failed repairs yield blocked state, not Ready.

**S4:** real rights, immutable Blob SHA re-download, Studio desktop and mobile, rollback and release CI required before Published; no release to production from S0 alone.

## Contract and verification

```bash
python3 tools/production/plan_indoor_s0.py --verify
python3 -m unittest discover -s tests -p test_indoor_s0.py -v
python3 tools/build_family_discovery_index.py --verify
python3 tools/compile_parameter_registry.py --verify
```

**Promotion gate:** independently review near-synonym Family/Form collisions among 73 candidate names, add accepted identities/semantics through versioned canonical inventory migration, update full-scope discovery index, sync real Blender Form descriptors with regression proof, regenerate Stage-1 source hash and audit prior signed assets. Never relabel the v4 2,973 count as 3,046 approved native models.

**First office geometry source:** `interior_engine/catalog/items/conference_table.py` registers `conference_table/cable_trough` (native Form), separate from the global semantic dictionary. Actual parameter QA, PBR, reimport and vision evidence must be attached before production admission.
