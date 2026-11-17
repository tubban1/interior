#!/usr/bin/env python3
"""Build an additive S0 indoor scene and semantic plan without mutating legacy identities.

Runtime Form parameter descriptors and immutable published asset manifests are READ ONLY.
A design-level S0 contract is never silently treated as a native generator or QA approval.
"""
from __future__ import annotations
import argparse, hashlib, json, re
from collections import Counter, defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAT = ROOT / "catalog"
OUTPUT = CAT / "s0_indoor_priority_worklist.v1.json"
PARAM_OUTPUT = CAT / "s0_indoor_semantics.v1.json"
NO_INDOOR_CATEGORIES = {
    "outdoor_garden", "mobility_recreation", "tools_diy",
    "clothing_footwear", "personal_care", "food_grocery",
    "home_infrastructure",
}
NO_INDOOR_TOKENS = (
    "outdoor", "garden", "balcony", "patio", "picnic", "lawn",
    "pool_", "greenhouse", "camping", "carport", "parking_",
    "bicycle", "bike_", "ski_", "roof_terrace", "solar_path",
)
HOME_CATEGORY_PRIORITY = (
    "seating", "storage", "workstations", "dining_tables",
    "occasional_tables", "sleeping", "lighting", "architectural_shell",
    "kitchen_systems", "bath_plumbing", "soft_furnishings",
    "media_smart_home", "climate_air", "circulation_accessibility",
    "laundry_utility", "appliances", "mirrors_art", "accessories",
    "children_pets", "tabletop", "plants_floral", "celebrations",
    "safety_security",
)
HIGH_VALUE_FIRST = (
    "conference_table", "reception_desk", "training_fliptop_table",
    "mobile_whiteboard_stand", "focus_phone_pod", "meeting_room_credenza",
    "collaboration_screen_cart", "office_supply_island", "office_video_bar",
    "freestanding_acoustic_divider", "wall_acoustic_baffle",
    "office_cable_spine", "desk_popup_power_module",
    "checkout_counter", "retail_gondola_unit", "retail_slatwall_bay",
    "retail_jewelry_vitrine", "retail_bakery_case", "retail_cold_display",
    "self_checkout_kiosk", "retail_gondola_endcap", "retail_apparel_fourway",
    "retail_product_podium", "retail_shoe_display",
    "customer_pickup_counter", "returns_service_desk",
    "cafe_order_counter", "cafe_coffee_backbar",
    "pastry_ambient_case", "pastry_chilled_vitrine", "restaurant_host_podium",
    "cafeteria_tray_return",
)
SCHEDULE = ("office", "retail", "office", "retail", "home",
            "office", "retail", "hospitality", "office", "retail")


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def canonical_sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                      separators=(",", ":")).encode()).hexdigest()


def checked(condition, message):
    if not condition:
        raise ValueError(message)


def make_plan(inventory, original_semantics, domains, extension, registry, manifest):
    checked(inventory["schema_version"] == 4, "Expected append-only S0 v4 base")
    checked(extension["schema_version"] == "interior.s0_indoor_extension.v1", "Bad S0 overlay version")
    base = inventory["families"]
    known = {f["family_id"]: f for f in base}
    checked(len(known) == len(base), "Duplicate canonical Family")
    groups = extension["groups"]
    new_rows = extension["proposed_families"]
    new = {f["family_id"]: f for f in new_rows}
    checked(len(new) == len(new_rows), "Duplicate proposed Family")
    checked(not (new.keys() & known.keys()), "Proposed Family collides with the canonical inventory")
    checked(all(re.fullmatch(r"[a-z][a-z0-9_]*", f) for f in new),
            "Invalid Family identity")
    checked(all(x["category"] in {c["id"] for c in inventory["categories"]} for x in new_rows),
            "Extension introduced a new Category instead of using orthogonal scene tags")
    base_semantics = original_semantics["parameters"]
    added = domains["added_semantics"]
    proposal_semantics = extension["added_semantics"]
    checked(not (base_semantics.keys() & added.keys()) and
            not (set(proposal_semantics) & (set(base_semantics) | set(added))),
            "Global semantic ID collision")
    vocabulary = {**base_semantics, **added, **proposal_semantics}
    for group, definition in groups.items():
        checked(definition["category"] in {c["id"] for c in inventory["categories"]},
                "Invalid existing Category for new specialist group: " + group)
        keys = definition["semantic_keys"]
        checked(bool(keys) and len(keys) == len(set(keys)) and set(keys) <= set(vocabulary),
                "Missing/duplicated typed domain semantics: " + group)
    for f in new_rows:
        form = f["first_form"]
        checked(bool(form["topology_signature"]) and bool(form["form"]) and
                form["numeric_ranges_status"] == "requires_form_authoring_and_real_Blender_verification",
                "Proposed Form needs a distinct topology and authoring evidence")
        checked(f["source_group"] in groups and
                f["category"] == groups[f["source_group"]]["category"] and
                form["parameter_semantics"] == groups[f["source_group"]]["semantic_keys"],
                "Inherited parameter domain mismatch")
    native_forms = {(fid, form) for fid, item in registry["families"].items()
                    for form in item["forms"]}
    published = {(x["family"], x["form"]) for x in manifest["assets"]}
    checked(all(isinstance(x, tuple) and len(x) == 2 for x in published), "Invalid published identity")
    # A proposed scene item is not necessarily a new Family merely because it is
    # used in a store: these are ONLY reviewed, exact-ID-noncolliding candidates.
    pools = defaultdict(list)
    for f in new_rows:
        group = f["source_group"]
        scene = ("office" if group == "office_collaboration" else
                 "hospitality" if group == "hospitality_service" else "retail")
        form = f["first_form"]["form"]
        pools[scene].append({
            "family_id": f["family_id"], "form": form, "source": "S0_indoor_extension",
            "category": f["category"], "source_group": group,
            "scenes": f["scenes"], "form_topology": f["first_form"]["topology_signature"],
            "form_authoring_status": "requires_new_native_generator_and_exact_Form_bounds",
            "native_source": False, "published": False,
            "parameter_semantics": f["first_form"]["parameter_semantics"],
        })
    for x in base:
        if x["category"] in NO_INDOOR_CATEGORIES:
            continue
        if any(token in x["family_id"] for token in NO_INDOOR_TOKENS):
            continue
        family = x["family_id"]
        forms = x.get("forms") or []
        # Separate the accepted Family identity from the first missing Form.
        # Existing source in the compiled registry is not a new 3D model.
        form = next((frm for frm in forms if (family, frm) not in published), None)
        if forms and form is None:
            continue
        params = x.get("design_parameter_keys") or []
        checked(set(params) <= set(vocabulary), "Untyped semantic for " + family)
        has_native = bool(form and (family, form) in native_forms)
        pools["home"].append({
            "family_id": family, "form": form, "source": "S0_v4",
            "category": x["category"], "source_group": x["source_group"],
            "scenes": ["residential"], "form_topology": None,
            "form_authoring_status": ("native_source_needs_real_QA" if has_native
                else "requires_Form_topology_definition" if form is None
                else "design_Form_needs_native_generator"),
            "native_source": has_native, "published": False,
            "parameter_semantics": params,
        })
    # A coherent household interior comes before random smallware, garage,
    # jewelry/food, or exterior installations.
    category_rank = {c: i for i, c in enumerate(HOME_CATEGORY_PRIORITY)}
    pools["home"].sort(key=lambda x: (
        category_rank.get(x["category"], 100),
        x["form"] is None, x["source_group"], x["family_id"]))
    value_rank = {name: i for i, name in enumerate(HIGH_VALUE_FIRST)}
    for key in ("office", "retail", "hospitality"):
        pools[key].sort(key=lambda x: (value_rank.get(x["family_id"], 1000), x["family_id"]))
    dq = {k: deque(v) for k, v in pools.items()}
    selected = []
    seen = set()
    # Fill the first wave by scene role: 4 office + 4 retail + 1 home + 1 hospitality.
    # Once new specialty proposals run out, the same plan naturally continues
    # across all still-unbuilt indoor residential Families without making variants.
    while len(selected) < 500:
        added_any = False
        for scene in SCHEDULE:
            if len(selected) >= 500:
                break
            source_pool = dq[scene] if dq[scene] else dq["home"]
            while source_pool:
                candidate = source_pool.popleft()
                key = candidate["family_id"]
                if key in seen:
                    continue
                seen.add(key)
                record = dict(candidate)
                record["rank"] = len(selected) + 1
                record["task_id"] = "family:" + key
                record["stage"] = "S0_S1_planned_not_dispatched"
                record["ready"] = False
                record["build_count"] = 0
                selected.append(record)
                added_any = True
                break
        if not added_any:
            break
    checked(len(selected) == 500, "Fewer than 500 unique eligible indoor Family targets")
    checked(len({r["family_id"] for r in selected}) == 500,
            "Duplicate Family slipped into production plan")
    checked(not any(r["source"] == "S0_v4" and
                    (r["category"] in NO_INDOOR_CATEGORIES or
                     any(t in r["family_id"] for t in NO_INDOOR_TOKENS)) for r in selected),
            "Outdoor item entered indoor production plan")
    plan = {
        "schema_version": "interior.s0_indoor_priority.v1",
        "stage": "S0_S1_preflight",
        "status": "proposed_not_scheduled_nor_built",
        "source_sha256": {
            "canonical_inventory": canonical_sha(inventory),
            "canonical_global_semantics": canonical_sha(original_semantics),
            "design_semantics_v4": canonical_sha(domains),
            "additive_scene_extension": canonical_sha(extension),
            "actual_compiled_native_registry": canonical_sha(registry),
            "published_manifest": canonical_sha(manifest),
        },
        "candidate_universe_size": len(base) + len(new_rows),
        "canonical_universe_untouched": len(base),
        "proposed_unique_new_families": len(new_rows),
        "design_semantics_total": len(vocabulary),
        "actual_native_form_source_count_unchanged": len(native_forms),
        "published_asset_count_unchanged": len(manifest["assets"]),
        "target_count": 500,
        "target_night_burst": 10,
        "current_wave": "indoor_residential_office_retail_hospitality",
        "scenario_balance_per_10_preference": dict(Counter(SCHEDULE)),
        "real_hardware_start_requires": [
            "Author valid individual Form topology and numeric/enum descriptors",
            "Register unique source in real Blender, preserve old 524 native global parameter IDs",
            "Check original published Family/Form identity and source run archive before dispatch",
            "Run single Blender under lock, inspect actual GLB and reimport proof",
            "Independent vision score and all publishing gates remain separate",
        ],
        "tasks": selected,
    }
    definitions = {
        "schema_version": "interior.s0_indoor_typed_semantics.v1",
        "stage": "S0",
        "status": "typed_design_semantics_with_Form_specific_bounds_not_yet_authored",
        "global": vocabulary,
        "categories_inherited_from": "catalog/home_inventory_open_world.v4.json",
        "optional_specialist_domains": groups,
        "hierarchy": ["global typed meaning and unit", "Category OR specialist domain",
                      "Family component roles", "Form exact Blender native descriptors",
                      "Instance values validated by Form"],
        "runtime_registry_is_not_replaced": True,
        "actual_compiled_registry_sha256": canonical_sha(registry),
        "source_global_counts": {
            "original": len(base_semantics),
            "v4_design_extension": len(added),
            "indoor_office_retail_addendum": len(proposal_semantics),
            "total": len(vocabulary),
            "actual_runtime_native_global_descriptors_kept_separate": len(registry["global_parameters"]),
        }
    }
    return plan, definitions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    plan, params = make_plan(
        load(CAT / "home_inventory_open_world.v4.json"),
        load(CAT / "home_parameter_ontology.v1.json"),
        load(CAT / "home_parameter_domains_open_world.v4.json"),
        load(CAT / "s0_indoor_commercial_extension.v1.json"),
        load(ROOT / "cloud/parameter_registry/index.v1.json"),
        load(ROOT / "cloud/manifest.json"),
    )
    for path, item in ((OUTPUT, plan), (PARAM_OUTPUT, params)):
        rendered = json.dumps(item, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        if args.verify:
            checked(path.exists() and path.read_text(encoding="utf-8") == rendered,
                    "Stale generated S0 overlay: " + str(path))
        else:
            path.write_text(rendered, encoding="utf-8")
    print(json.dumps({
        "verified": args.verify,
        "total_candidate_universe": plan["candidate_universe_size"],
        "new_family_candidates": plan["proposed_unique_new_families"],
        "typed_semantics": plan["design_semantics_total"],
        "target": len(plan["tasks"]),
        "first10": [(t["family_id"], t["form"], t["source"])
                    for t in plan["tasks"][:10]],
        "native_form_registry_unchanged": plan["actual_native_form_source_count_unchanged"],
        "published_assets_unchanged": plan["published_asset_count_unchanged"]
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
