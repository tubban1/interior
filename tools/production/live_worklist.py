"""Read-only live Family/Form worklist, independent of optional Blender imports.

A Family is a category, Form is the independently generated model shape, and
parameter configurations are not additional Forms. The canonical first-500
Family priority is preserved while priority existing Families get all listed
Forms. Separate source, binary, technical QA, visual and published evidence.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
PRIORITY_FAMILIES = (
    "table", "chair", "sofa", "coffee_table", "cabinet", "bed", "lamp",
    "plant", "rug", "tableware", "shelf", "armchair", "curtain", "vase", "tray"
)


def data(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1048576), b""):
            h.update(part)
    return h.hexdigest()


def source_forms(root):
    """Conservative static source declaration inspection. No bpy dependency.

    This proves a constant family/form registration call appears in source,
    not that Blender runtime import or generation succeeds. Ignore private
    helpers because registry.load_builtin skips private module names.
    """
    found = {}
    for file in sorted((root / "interior_engine/catalog/items").glob("*.py")):
        if file.stem.startswith("_"):
            continue
        try:
            tree = ast.parse(file.read_text(encoding="utf-8-sig"), filename=str(file))
        except (SyntaxError, OSError, UnicodeError):
            continue
        for n in ast.walk(tree):
            if not isinstance(n, ast.Call) or len(n.args) < 2:
                continue
            fn = n.func
            if not ((isinstance(fn, ast.Name) and fn.id == "register") or
                    (isinstance(fn, ast.Attribute) and fn.attr == "register")):
                continue
            a, b = n.args[:2]
            if all(isinstance(c, ast.Constant) and isinstance(c.value, str) for c in (a,b)):
                key = (a.value, b.value)
                if key in found:
                    raise ValueError("Duplicate constant Family/Form registration: %s" % (key,))
                found[key] = str(file.relative_to(root)).replace("\\", "/")
    return found


def _candidate_index(root, run_roots=None):
    """Inspect actual candidate bytes from this checkout and explicit host mounts.

    Never infer a build from source presence, a log filename, or a success
    flag in JSON alone. A GLB must parse and preserve actual PBR materials.
    """
    import sys
    sys.path.insert(0, str(ROOT / "tools/component_factory"))
    from workflow import FactoryError, inspect_glb

    rows = {}
    roots = [root / "output/component_factory/runs"]
    for other in run_roots or []:
        candidate = Path(other).resolve()
        if not candidate.is_dir():
            raise ValueError("Explicit external Blender run directory missing: " + str(candidate))
        if candidate not in roots:
            roots.append(candidate)
    for runroot in roots:
        if not runroot.is_dir():
            continue
        for runfolder in sorted(runroot.iterdir()):
            if not runfolder.is_dir() or not (runfolder / "build.json").is_file():
                continue
            try:
                b = data(runfolder / "build.json")
                if b.get("status") != "built":
                    continue
                request = b.get("request")
                if not isinstance(request, dict):
                    continue
                source_commit = b.get("source_commit")
                if not isinstance(source_commit,str) or len(source_commit)!=40 or (
                        any(ch not in "0123456789abcdef" for ch in source_commit)):
                    continue
                imp = data(runfolder / "import_check.json")
                if (imp.get("ok") is not True or
                        imp.get("material_fidelity",{}).get("ok") is not True or
                        not isinstance(imp.get("mesh_objects"),int) or imp["mesh_objects"]<1):
                    continue
                for item in (runfolder / "items").glob("*/item.json"):
                    doc = data(item)
                    key = (doc.get("family"), doc.get("form"))
                    if key!=(request.get("family"),request.get("form")):
                        continue
                    glb = item.with_name("item.glb")
                    if not glb.is_file() or sha(glb)!=imp.get("sha256"):
                        continue
                    glb_inspect = inspect_glb(glb)
                    if glb_inspect["sha256"]!=imp["sha256"]:
                        continue
                    proof = {
                        "run": runfolder.name,
                        "glb_sha256":imp["sha256"],
                        "source_commit":source_commit,
                        "path":str(glb),
                        "technical_pass":True,
                        "render_qa_pass":False,
                        "completed_at":b.get("completed_at"),
                    }
                    qa = runfolder / "qa/reimport_report.json"
                    if qa.is_file():
                        q = data(qa)
                        proof["render_qa_pass"]=(
                            q.get("sha256")==imp["sha256"] and q.get("ok") is not False)
                    rows.setdefault(key,[]).append(proof)
            except (OSError,KeyError,ValueError,TypeError,FactoryError):
                # Corrupted candidate never silently counts as technically passed.
                continue
    for records in rows.values():
        records.sort(key=lambda r:(r.get("completed_at") or "",r["run"]))
    return rows

def build(root=ROOT, inventory=None, ranking=None, declared=None, run_roots=None):
    root = Path(root)
    inventory = inventory or data(root / "catalog/home_inventory_open_world.v4.json")
    ranking = ranking or data(root / "catalog/model_500_priority_plan.v1.json")
    family_rows = inventory.get("families", [])
    if len(family_rows) != inventory["counts"]["total_named_Family"]:
        raise ValueError("Family universe integrity changed")
    if len({x["family_id"] for x in family_rows}) != len(family_rows):
        raise ValueError("Duplicate Family ID")
    if len(ranking.get("selection", [])) != 500:
        raise ValueError("First-500 priority selection unavailable")
    by_family = {x["family_id"]: x for x in family_rows}
    declared = declared if declared is not None else source_forms(root)
    if isinstance(declared, set):
        declared = {k: "fixture.py" for k in declared}
    selected = {x["family_id"]: x for x in ranking["selection"]}
    target_families = set(selected) | (set(PRIORITY_FAMILIES) & set(by_family))
    run_evidence = _candidate_index(root, run_roots=run_roots)
    manifest = data(root / "cloud/manifest.json") if (root/"cloud/manifest.json").is_file() else {"assets":[]}
    official = {(a["family"],a["form"]): a for a in manifest.get("assets",[]) if "family" in a and "form" in a}
    tasks = []
    for family_id in sorted(target_families, key=lambda f: (selected.get(f,{}).get("rank",999999),f)):
        source_row = by_family[family_id]
        forms = set(source_row.get("forms") or [])
        forms.update(form for f,form in declared if f == family_id)
        if not forms:
            forms = {None}
        for form in sorted(forms, key=lambda f:f or ""):
            key = (family_id,form)
            form_source = declared.get(key)
            candidates = run_evidence.get(key,[])
            asset = official.get(key)
            entry = {
                "task_id":"family:%s/form:%s" % (family_id,form or "undefined"),
                "family_id":family_id, "form":form,
                "category":source_row.get("category"),
                "priority_rank":selected.get(family_id,{}).get("rank"),
                "priority_existing_family":family_id in PRIORITY_FAMILIES,
                "form_declared_in_catalog":form in (source_row.get("forms") or []),
                "source_declared": bool(form_source),
                "source_file": form_source,
                "runtime_registration_verified":None,
                "build_status":"technical_verified" if candidates else "not_evidenced",
                "technical_candidate_count":len(candidates),
                "latest_technical_candidate":candidates[-1] if candidates else None,
                "visual_ready":"unknown",
                "published":bool(asset and asset.get("reviewed") is True and asset.get("public_url")),
                "publication_has_receipt":bool(asset and asset.get("admission_receipt")),
            }
            tasks.append(entry)
    if len({x["task_id"] for x in tasks}) != len(tasks):
        raise ValueError("Duplicate target Family/Form task ID")
    return {
        "schema_version":"interior.live_form_worklist.v2",
        "family_universe_count":len(family_rows),
        "first500_selected_families":500,
        "priority_existing_family_count":len(set(PRIORITY_FAMILIES)&set(by_family)),
        "form_tasks":len(tasks),
        "source_declarations":sum(t["source_declared"] for t in tasks),
        "technically_verified_form_tasks":sum(t["build_status"]=="technical_verified" for t in tasks),
        "published_form_tasks":sum(t["published"] for t in tasks),
        "source_not_runtime_verified":True,
        "tasks":tasks,
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--out",type=Path)
    p.add_argument("--runs",action="append",type=Path,default=[],
                   help="Additional explicitly mounted Mac/Windows Blender run directory")
    args=p.parse_args()
    out=build(args.root,run_roots=args.runs)
    if args.out:
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in out.items() if k!="tasks"},ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
