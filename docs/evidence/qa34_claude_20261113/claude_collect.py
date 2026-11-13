"""QA34 Claude: collect final evidence into qa_results.json, material_audit.json and extend
component_audit.json / parameter_tests.json (Codex entries kept). Reads only GLB/run files."""
import glob
import hashlib
import json
import os
import struct

O = os.path.dirname(os.path.abspath(__file__)) + "/"
ROOT = os.path.abspath(O + "../..")
R = ROOT + "/output/component_factory/runs/"


def find_rules(o):
    if isinstance(o, dict):
        if "component_rules" in o:
            return o["component_rules"]
        for v in o.values():
            r = find_rules(v)
            if r:
                return r
    return None


def glbinfo(run):
    p = glob.glob(R + run + "/items/*/item.glb")[0]
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    g = json.loads(b[20:20 + n])
    it = json.load(open(os.path.dirname(p) + "/item.json", encoding="utf-8"))
    ic = json.load(open(R + run + "/import_check.json"))
    bj = json.load(open(R + run + "/build.json"))
    names = {nd["name"].split("__")[-1] for nd in g["nodes"] if "mesh" in nd}
    cr = find_rules(it) or {}
    refs = {x for v in cr.values() if isinstance(v, list) for x in v if isinstance(x, str)}
    rep = glob.glob(O + "before_after/*/after_" + run.split("20261113-")[1] + "/reimport_report.json") if "claude" in run else \
        [R + run + "/qa/reimport_report.json"]
    tot = json.load(open(rep[0]))["totals"] if rep and os.path.exists(rep[0]) else None
    return dict(run_id=run, glb=p, sha256=hashlib.sha256(b).hexdigest(), source_commit=bj["source_commit"],
                params=bj["request"]["params"], bbox_cm=(it.get("bbox_cm") or {}).get("size"),
                nodes=sorted(names), component_refs_missing=sorted(refs - names),
                material_fidelity_ok=ic["material_fidelity"]["ok"], material_fidelity=ic["material_fidelity"],
                topology=tot,
                sheen={m["name"]: m["extensions"]["KHR_materials_sheen"] for m in g["materials"]
                       if "KHR_materials_sheen" in m.get("extensions", {})})


def slim(v):
    return {k: v[k] for k in ("run_id", "sha256", "source_commit", "params", "bbox_cm", "component_refs_missing",
                              "material_fidelity_ok", "topology", "sheen")}


base = {x["family"]: x for x in json.load(open(O + "baseline.json", encoding="utf-8"))}
claude = {os.path.basename(x): glbinfo(os.path.basename(x)) for x in sorted(glob.glob(R + "qa34-claude-20261113-*"))}
codex = {k: glbinfo(k) for k in ("qa34-codex-20261113-bench-wood-01", "qa34-codex-20261113-bench-fabric-01")}

results = [
    dict(family_form="bench/entry", status="FIXED", source_changed=True,
         files=["interior_engine/catalog/items/bench.py"],
         finding="component_rules.stretch_zone listed both seat_panel and seat_cushion, but a build creates only one "
                 "(wood -> seat_panel, fabric -> seat_cushion). Codex's fix independently re-verified: committed "
                 "bench.py sha256 2f09bbb1 equals the source recorded for both Codex runs.",
         original_sha256=base["bench"]["sha256"],
         new=[slim(codex["qa34-codex-20261113-bench-wood-01"]), slim(claude["qa34-claude-20261113-bench-fabric-01"])],
         superseded=[dict(run_id="qa34-codex-20261113-bench-fabric-01",
                          sha256=codex["qa34-codex-20261113-bench-fabric-01"]["sha256"],
                          reason="component fix valid, but GLB carries white full-strength sheen (exporter defect, "
                                 "fixed in 3067400); rebuilt as qa34-claude-20261113-bench-fabric-01. File kept.")],
         pending=["Mac Chrome Studio QA with the new SHAs", "named human visual review"]),
    dict(family_form="candle/tealight", status="FIXED", source_changed=True,
         files=["interior_engine/catalog/items/_decor.py"],
         finding="The 192 opposed corner normals are a real 0.29 mm fold: vessel_profile's inner wall ran down to "
                 "z=0.971 cm then stepped back up to the floor-fillet start at 1.000 cm (r=2.666 cm; matches "
                 "glb_normal_locations.json). Visible as a dark band at the inner glass floor; gone after the fix. "
                 "Opposed corners 192 -> 0.",
         original_sha256=base["candle"]["sha256"], new=[slim(claude["qa34-claude-20261113-candle-tealight-01"])],
         pending=["Mac Chrome Studio QA with the new SHA",
                  "other vessel_profile users (vase, plant, tableware, flowers) change only for profiles with an inner "
                  "point in (floor_t+0.2, floor_t+0.3] cm, and only when rebuilt"]),
    dict(family_form="curtain/straight", status="FIXED", source_changed=True,
         files=["interior_engine/catalog/items/curtain.py", "interior_engine/export/gltf_materials.py"],
         finding="Pleat geometry is physically consistent (fabric length conserved; fullness 2 at 40% open gives deep, "
                 "steep-flanked folds). The 4 normal advisories sit on the 3 mm solidified hem edge (dot -0.003..-0.034), "
                 "not visible: no change. Confirmed defect: box-projection UVs switched axis on every pleat flank, a "
                 "texture seam per fold. Fixed with generator-authored flat-fabric UVs (arc length x height).",
         original_sha256=base["curtain"]["sha256"],
         new=[slim(claude[k]) for k in ("qa34-claude-20261113-curtain-straight-01",
                                        "qa34-claude-20261113-curtain-straight-min-01",
                                        "qa34-claude-20261113-curtain-straight-max-01")],
         pending=["fabric weave reads as a regular dot grid at close range (bake texel density; shared fabric "
                  "material issue, not curtain-specific)", "Mac Chrome Studio QA"]),
    dict(family_form="floor_mat/door", status="BLOCKED", source_changed=False, files=[],
         finding="Product = textile entrance mat with woven scraper ribs (pile enum is fabrics only; ribs use the pile "
                 "material; 1.655 cm thick). Not a hard scraper grate. The grate look came from (1) the exporter's white "
                 "sheen bleaching the fabric_ink pile (fixed globally: pile mean RGB 182,188,193 -> 149,161,173 in the same "
                 "render) and (2) the edge enum dark_wood/metal_dark/walnut (a wood/metal frame proxy), which is a "
                 "contract decision.",
         original_sha256=base["floor_mat"]["sha256"], new=[slim(claude["qa34-claude-20261113-floor-mat-door-01"])],
         blocked_on="ChatGPT contract decision: textile binding material (rubber / vinyl / woven) for edge, or a "
                    "separate hard-grate Form. See handoff_to_chatgpt.md.",
         pending=["geometry deliberately unchanged until product semantics are decided"]),
]
json.dump(dict(batch="qa34-20261113", agent="Claude (takeover of Codex work)", branch="win/qa34-codex-model-fixes",
               base_commit="0bd551b", approved=False, published=False, results=results),
          open(O + "qa_results.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

json.dump(dict(
    root_cause="Blender's glTF exporter writes KHR_materials_sheen.sheenColorFactor from Sheen Tint and drops Sheen "
               "Weight, so fabrics with weight 0.12-0.2 were exported with white full-strength sheen.",
    fix="interior_engine/export/gltf_materials.py _fold_sheen_weight(): tint * weight, weight = 1 (commit 3067400)",
    runs={k: dict(sha256=v["sha256"], sheen=v["sheen"], fidelity_ok=v["material_fidelity_ok"],
                  materials={m: {kk: mm.get(kk) for kk in ("base_color", "mean_srgb", "expected_mean_srgb",
                                                           "max_channel_error", "normal_map", "transmission")}
                             for m, mm in v["material_fidelity"]["materials"].items()})
          for k, v in list(codex.items()) + list(claude.items())},
    floor_mat_pile_render_mean_rgb=dict(before=[182, 188, 193], after=[149, 161, 173],
                                        crop="reimport_cycles.png box (430,250)-(520,290), same camera/lighting"),
    curtain_uv="panels use generator-authored 'authored_m' layer (m); box projection only for other parts",
    remaining=["fabric weave baked at ~0.6 mm/px reads as a regular dot grid at close range (all fabrics)"],
), open(O + "material_audit.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

ca = [r for r in json.load(open(O + "component_audit.json", encoding="utf-8")) if r.get("phase") != "claude_after"]
for k, v in list(codex.items()) + list(claude.items()):
    ca.append(dict(phase="claude_after", run=k, sha256=v["sha256"], missing=v["component_refs_missing"],
                   mesh_nodes=len(v["nodes"]), bbox_cm=v["bbox_cm"]))
json.dump(ca, open(O + "component_audit.json", "w", encoding="utf-8"), indent=1)

pt = json.load(open(O + "parameter_tests.json", encoding="utf-8"))
cp = json.load(open(O + "claude_parameter_tests.json"))
pt["claude_probe"] = dict(file="claude_parameter_tests.json", passed=cp["passed"], blender=cp["blender"],
                          cases="default, each numeric min/mid/max, all_min, all_max, every enum value; "
                                "invalid: unknown key, NaN, +/-inf, bool, string-for-number, bad enum, int-for-enum",
                          summary={f["family"] + "/" + f["form"]: dict(valid="%d/%d" % (f["valid_ok"], f["valid_total"]),
                                   invalid_rejected="%d/%d" % (f["invalid_rejected"], f["invalid_total"]))
                                   for f in cp["forms"]})
json.dump(pt, open(O + "parameter_tests.json", "w", encoding="utf-8"), indent=1)

for k, v in list(codex.items()) + list(claude.items()):
    print(k, v["sha256"], "missing", v["component_refs_missing"], "fid", v["material_fidelity_ok"])
print(json.dumps(pt["claude_probe"]["summary"]))
