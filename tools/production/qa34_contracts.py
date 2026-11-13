#!/usr/bin/env python3
"""Audit 34 signed GLB candidates against the Interior S0 full-home contract.

This file owns only *source-grounded contract sidecars* and reviewer tasks.
It NEVER mutates GLB, Blender source, material data, browser runtime or approval.
No native param is guessed to be a globally accepted semantic mapping.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs" / "evidence"
DEFAULT_OUTPUT = ROOT / "catalog" / "qa34_parametric_contract_audit.v1.json"
DEFAULT_FORMS = ROOT / "catalog" / "qa34_form_parametric_sidecars.v1.json"


class AuditError(ValueError):
    pass


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def evidence() -> tuple[list[dict], dict, dict, dict, dict]:
    x = read(EVIDENCE / "qa34_windows_source_snapshot.v1.json")["forms"]
    candle = read(EVIDENCE / "qa34_mac_candle_source_snapshot.v1.json")
    receipts = read(EVIDENCE / "qa34_browser_receipts.v1.json")["receipts"]
    source = read(ROOT / "catalog" / "s0_runtime_source_parameter_snapshot.v1.json")["forms"]
    inventory = read(ROOT / "catalog" / "s0_item_model_inventory.v1.json")["items"]
    form_set = {(row["family"], row["form"]): row for row in source}
    catalog_set = {(row["family"], row["form"]): row for row in inventory}
    browser_set = {row["id"]: row for row in receipts}
    if len(x) != 33 or len(receipts) != 34:
        raise AuditError("Expected 33 Windows candidates + 1 Mac candle")
    forms = x + [candle]
    unique = {r["family"] + "/" + r["form"] for r in forms}
    if len(unique) != 34 or set(browser_set) != unique:
        raise AuditError("34 form identities / browser receipts mismatch")
    if len(form_set) != 88 or len(catalog_set) != 1208:
        raise AuditError("S0 source catalogue changed; re-audit rather than accepting stale evidence")
    if any(r["technical_gate"] != "technical_machine_pass" for r in forms):
        raise AuditError("At least one source model does not have a technical gate")
    return forms, browser_set, form_set, catalog_set, read(ROOT / "catalog" / "s0_acceptance_receipt.v1.json")


def source_value_check(spec: dict, value: object, ident: str) -> None:
    t = spec["type"]
    if t == "number" and (type(value) not in (int, float) or not math.isfinite(value)):
        raise AuditError(ident + ": invalid number")
    if t == "integer" and type(value) is not int:
        raise AuditError(ident + ": invalid integer")
    if t == "string" and type(value) is not str:
        raise AuditError(ident + ": invalid string")
    if t == "boolean" and type(value) is not bool:
        raise AuditError(ident + ": invalid boolean")
    if t not in {"number", "integer", "string", "boolean"}:
        raise AuditError(ident + ": unknown type")
    if type(value) in (int, float):
        if value < spec.get("minimum", float("-inf")) or value > spec.get("maximum", float("inf")):
            raise AuditError(ident + ": outside original source parameter bounds")
    if "enum" in spec and value not in spec["enum"]:
        raise AuditError(ident + ": invalid native enum")


def match_part(label: str, all_meshes: set[str]) -> bool:
    # The Blender exporter may prepend the family/form prefix with "__".
    # Never infer a match based only on a short substring.
    return any(label == name or name.endswith("__" + label) or name.endswith("_" + label)
               for name in all_meshes)


def generate() -> dict:
    forms, receipts, source, catalog, s0_receipt = evidence()
    node_snapshot = read(EVIDENCE / "qa34_glb_node_snapshot.v1.json")["forms"]
    nodes = {x["id"]: x for x in node_snapshot}
    if len(nodes) != 33:
        raise AuditError("Missing cross-host GLB node evidence")
    if s0_receipt["stage"] != "S0" or s0_receipt.get("status") != "signed_design_inventory":
        raise AuditError("S0 source inventory is not signed")
    output = []
    for f in forms:
        key = (f["family"], f["form"])
        ident = "/".join(key)
        native = source[key]["params"]
        source_fields = f["native_specs"]
        if native != source_fields:
            # QA34's 34-GLB snapshot is an immutable HISTORICAL audit, not a gate
            # approving these files against today's Blender registry. QA35 changed
            # only the textile door-mat binding enum. Validate the old GLB against
            # the original QA34 source contract and keep all release flags false.
            old_other = {k: v for k, v in source_fields.items() if k != "edge"}
            new_other = {k: v for k, v in native.items() if k != "edge"}
            old_edge = source_fields.get("edge", {})
            new_edge = native.get("edge", {})
            if not (ident == "floor_mat/door" and old_other == new_other
                    and old_edge.get("enum") == ["dark_wood", "metal_dark", "walnut"]
                    and new_edge.get("enum") == ["rubber_black", "vinyl_charcoal", "woven_binding_ink"]
                    and old_edge.get("default") == "dark_wood"
                    and new_edge.get("default") == "rubber_black"):
                raise AuditError(ident + ": native parameter specs changed since QA; stale GLB")
            native = source_fields
        actual = f["params"]
        if set(actual) - set(native):
            raise AuditError(ident + ": unexpected native parameters")
        if len(actual) == 0:
            raise AuditError(ident + ": no actual parameter values")
        for name, value in actual.items():
            source_value_check(native[name], value, ident + "." + name)
        s0 = catalog[key]
        if s0["source_registry_ref"] != ident:
            raise AuditError(ident + ": S0 source ref mismatch")
        if f["s0_surface_slots"] != s0["material_slots"]:
            raise AuditError(ident + ": S0 material role drift")
        if f["s0_generic_semantics"] != s0["generic_semantic_keys"]:
            raise AuditError(ident + ": S0 generic semantic drift")
        if f["s0_geometry_ops"] != s0["geometry_operations_required"]:
            raise AuditError(ident + ": S0 geometry contract drift")
        receipt = receipts[ident]
        if (receipt["run_id"] != f["run_id"] or
            receipt["glb_sha256"] != f["glb_sha256"] or
            not receipt["browser_pass"]):
            raise AuditError(ident + ": browser receipt does not match actual GLB SHA")
        if receipt["human_approved"] or receipt["visual_approved"] or receipt["published"]:
            raise AuditError(ident + ": source snapshots unexpectedly contain approval; refresh review")

        # Proven native -> semantic mapping: only a *lexically identical and unit-
        # matching* CM source key can be proposed as a deterministic alias. This
        # is not a signed semantic/geometry QA; the consumer must not treat it as such.
        aliases = []
        form_local = []
        for name, p in native.items():
            candidate = name if name.endswith("_cm") else name + "_cm"
            if p.get("unit") == "cm" and candidate in s0["generic_semantic_keys"]:
                aliases.append({"native_name": name, "semantic_key": candidate,
                                "evidence": "name_matches_and_units_cm",
                                "source_bounds": {k: p[k] for k in ("minimum", "maximum", "default")
                                                  if k in p},
                                "approval": "needs_semantic_owner_review"})
            else:
                form_local.append({"native_name": name,
                                   "native_type": p["type"], "native_unit": p.get("unit"),
                                   "status": "form_local_or_semantic_mapping_needs_review"})

        mesh_names = {m["id"] for m in f["glb_parts"]}
        if ident in nodes:
            if nodes[ident]["glb_sha256"] != f["glb_sha256"]:
                raise AuditError(ident + ": GLB node snapshot does not match exact SHA")
            mesh_names.update(nodes[ident]["node_names"])
        component_rules = f["component_rules"]
        claimed_parts = [
            {"operation": operation, "part_id": part_id, "found_in_glb": match_part(part_id, mesh_names)}
            for operation, names in component_rules.items()
            if isinstance(names, list)
            for part_id in names
        ]
        missing_parts = [x for x in claimed_parts if not x["found_in_glb"]]
        # S0 slot names describe intentions, not real bound PBR material indices.
        # Keep all actual mesh/material assignments for a future intentional mapping.
        output.append({
            "id": ident, "source": {"run_id": f["run_id"], "glb_sha256": f["glb_sha256"],
                "source_commit": f["source_commit"], "verified_browser_sha": receipt["glb_sha256"]},
            "category": s0["category"],
            "s0_form_identity_status": s0["source_status"],
            "native_params": {"source_field_count": len(native), "qa_instance_field_count": len(actual),
                              "validation": "pass_exact_source_type_range_enum",
                              "same_parameter_valid_for_all_sizes": False},
            "semantic_aliases": aliases,
            "unreviewed_form_local_native_params": form_local,
            "geometry": {
                "s0_required_ops": s0["geometry_operations_required"],
                "actual_bbox_cm": f["actual_bbox_cm"],
                "glb_mesh_parts": f["glb_parts"],
                "node_name_evidence_count": len(mesh_names),
                "source_component_rules_present": bool(component_rules),
                "claimed_part_bindings": claimed_parts,
                "unresolved_declared_parts": missing_parts,
                "status": "component_declared_needs_runtime_qa" if component_rules
                          else "source_component_mapping_missing",
                "full_threejs_parameterization_verified": False
            },
            "materials": {
                "s0_semantic_surface_slots": s0["material_slots"],
                "actual_glb_materials": f["glb_materials"],
                "source_declared_slots": component_rules.get("material_slots", {}),
                "slot_to_glb_mesh_approval": "not_verified",
                "pbr_pattern_and_metric_texture_resize_qa": "not_verified",
                "requires_named_mesh_slot_crosswalk": True
            },
            "browser": {"static_glb_sha_checked": True,
                        "glb_loader_browser_pass": True,
                        "live_component_resize_pass": False,
                        "interactive_material_slot_pass": False},
            "qa": {"source_param_instance_pass": True,
                   "human_approved": False, "visual_approved": False,
                   "publish_approved": False,
                   "release_eligible": False},
            "owners": {"semantic_contract": "ChatGPT_Mac",
                       "source_mesh_geometry_and_blender_materials": "Claude_Windows",
                       "live_browser_assembly": "Mac_ThreeJS_after_contract_review"}
        })
    counts = Counter()
    for row in output:
        counts["source_params_pass"] += 1
        counts["source_component_rules_present"] += bool(row["geometry"]["source_component_rules_present"])
        counts["missing_source_component_rules"] += not row["geometry"]["source_component_rules_present"]
        counts["part_refs_declared"] += len(row["geometry"]["claimed_part_bindings"])
        counts["part_refs_found"] += sum(x["found_in_glb"] for x in row["geometry"]["claimed_part_bindings"])
        counts["missing_part_refs"] += len(row["geometry"]["unresolved_declared_parts"])
        counts["proposed_semantic_aliases"] += len(row["semantic_aliases"])
        counts["form_native_fields_to_review"] += len(row["unreviewed_form_local_native_params"])
    if (counts["source_component_rules_present"] != 15 or
        counts["missing_source_component_rules"] != 19 or
        counts["part_refs_declared"] != 217 or
        counts["part_refs_found"] != 216 or counts["missing_part_refs"] != 1):
        raise AuditError("Component evidence count changed; perform source re-audit first: " + str(counts))
    return {
        "schema_version": 1,
        "scope": "34 real, SHA-matched static-browser-technical-passed GLBs",
        "sources": ["docs/evidence/qa34_windows_source_snapshot.v1.json",
                    "docs/evidence/qa34_mac_candle_source_snapshot.v1.json",
                    "docs/evidence/qa34_glb_node_snapshot.v1.json",
                    "docs/evidence/qa34_browser_receipts.v1.json",
                    "catalog/s0_runtime_source_parameter_snapshot.v1.json",
                    "catalog/s0_item_model_inventory.v1.json"],
        "caveat": "Proposed semantic aliases are NOT a signed S0 mapping. No GLB is modified, no live Three.js parameterization tested, no human approval or publication claimed.",
        "counts": {"models": len(output), **dict(counts),
                   "fully_live_parametric_models_verified": 0,
                   "release_eligible": 0},
        "forms": output
    }


def build_form_sidecars(audit: dict) -> dict:
    """Machine-readable *proposed* component and material interface for each of 34 forms.

    All source geometry/material names come from real GLB and native registry
    evidence. Nothing here claims an interactive material-slot, stretch/deform
    implementation or user approval.
    """
    windows = read(EVIDENCE / "qa34_windows_source_snapshot.v1.json")["forms"]
    candle = read(EVIDENCE / "qa34_mac_candle_source_snapshot.v1.json")
    by_id = {f["family"] + "/" + f["form"]: f for f in windows + [candle]}
    mat_evidence = read(EVIDENCE / "qa34_material_source_snapshot.v1.json")["forms"]
    by_mat = {m["id"]: m for m in mat_evidence}
    if len(by_mat) != 33:
        raise AuditError("Missing actual Windows PBR material evidence")
    source = []
    for row in audit["forms"]:
        ident = row["id"]
        data = by_id[ident]
        source_specs = data["native_specs"]
        alias_index = {a["native_name"]: a for a in row["semantic_aliases"]}
        parameter_contracts = {}
        for name, spec in source_specs.items():
            typ = spec["type"]
            unit = spec.get("unit", "unitless")
            if name == "seed":
                role = "procedural_seed"
            elif typ == "boolean":
                role = "state_toggle"
            elif typ in ("integer", "number") and unit == "cm":
                role = "physical_geometry_dimension"
            elif typ in ("integer", "number") and unit == "degrees":
                role = "physical_articulation_angle"
            elif typ in ("integer", "number"):
                role = "form_specific_number_or_structure"
            elif typ == "string" and "enum" in spec:
                role = "form_specific_select_enum"
            else:
                role = "form_specific_native_value"
            parameter_contracts[name] = {
                "native_spec": spec,
                "source_qa_instance": data["params"].get(name),
                "role_type_derived_from_native": role,
                "canonical_semantic_proposal": alias_index.get(name, {}).get("semantic_key"),
                "canonical_mapping_approval": "needs_owner_review" if name in alias_index
                                              else "form_local_pending_review",
                "bounds_authority": "Windows_S0_native_source_registry",
                "runtime_effect_qa": "not_verified"
            }
        actual = by_mat.get(ident)
        if actual:
            if actual["glb_sha256"] != row["source"]["glb_sha256"]:
                raise AuditError(ident + ": material bake revision does not match actual GLB")
            mats = actual["materials"]
        else:
            # Mac candle was built separately; material names still come from
            # its SHA-verified GLB, but no bake metric assertion is made.
            mats = [{"material": name, "tile_m": None, "source": "glb_pbr_only"} for name in data["glb_materials"]]
        parts = [
            {
                "mesh_index": i,
                "mesh_name_in_glb": part["id"],
                "glb_material_refs": part["materials"],
                "proposed_semantic_slot": None,
                "mesh_material_binding_proven": True,
                "surface_role_mapping_verified": False,
                "component_geometry_operation_verified": False
            }
            for i, part in enumerate(row["geometry"]["glb_mesh_parts"])
        ]
        source.append({
            "id": ident,
            "glb_sha256": row["source"]["glb_sha256"],
            "reference_native_parameters": parameter_contracts,
            "component_mesh_catalog": parts,
            "component_operation_claims": row["geometry"]["claimed_part_bindings"],
            "s0_generic_operations": row["geometry"]["s0_required_ops"],
            "surface_roles_proposed": row["materials"]["s0_semantic_surface_slots"],
            "source_material_slot_claims": row["materials"]["source_declared_slots"],
            "actual_material_bake_evidence": mats,
            "material_role_bindings_status": "needs_glb_mesh_role_review",
            "physical_texture_repeat_semantics": "tile_m_only_where_reported; live_resize_uv_not_verified",
            "status": "proposed_form_specific_contract_not_browser_ready",
            "release_eligible": False
        })
    return {
        "schema_version": 1,
        "purpose": "Complete per-form native parameter types/ranges + literal GLB parts/material evidence for 34 static QA candidates",
        "warning": "All geometry deform, semantic material slot selection and real-world UV scaling need individual Form author/Browser QA; NOT a deployable runtime schema.",
        "counts": {"forms": len(source), "native_parameter_fields": sum(len(f["reference_native_parameters"]) for f in source),
                   "glb_mesh_records": sum(len(f["component_mesh_catalog"]) for f in source),
                   "browser_live_form_verified": 0, "release_eligible": 0},
        "forms": source
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["validate", "write", "status"])
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--form-out", type=Path, default=DEFAULT_FORMS)
    args = parser.parse_args()
    data = generate()
    form_data = build_form_sidecars(data)
    if args.action == "validate":
        stored = read(args.out)
        if stored != data:
            raise AuditError("Audit sidecar is stale; use write only after reviewing changed evidence")
        if read(args.form_out) != form_data:
            raise AuditError("Per-form parameter/material sidecars stale; re-audit before publishing")
    if args.action == "write":
        args.out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        args.form_out.write_text(json.dumps(form_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.action in ("status", "write", "validate"):
        print(json.dumps({"ok": True, "counts": data["counts"],
                          "form_contract_counts": form_data["counts"],
                          "missing_parts": [(f["id"], p) for f in data["forms"]
                          for p in f["geometry"]["unresolved_declared_parts"]]},
                         indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
