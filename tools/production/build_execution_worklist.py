"""Produce the ONE five-stage execution list from the open-world Family universe.

No legacy 1208-Form S1 tasks, no IR-xxx queue, no API/Agent/Blender dispatch.
Each planned first model is a unique Family target, with proposed Form when
explicitly available, known dependencies and manual stage-to-stage admission.
"""
from __future__ import annotations

from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
INVENTORY=ROOT/"catalog"/"home_inventory_open_world.v4.json"
RANKING=ROOT/"catalog"/"model_500_priority_plan.v1.json"
DEFAULT_OUTPUT=ROOT/"catalog"/"execution_worklist.v1.json"

STATES={
    "authoring_candidate",
    "blocked_form_definition",
    "blocked_geometry_foundation",
    "blocked_space_contract",
}
SCHEMA="interior.execution_worklist.v1"


def canonical(data):
    return json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False)


def sha(data):
    return hashlib.sha256(canonical(data).encode("utf-8")).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def ensure(ok,msg):
    if not ok:
        raise ValueError("Stage-1 worklist invalid: "+msg)


def make(inventory,ranking):
    families=inventory.get("families")
    chosen=ranking.get("selection")
    ensure(isinstance(families,list) and len(families)==inventory["counts"]["total_named_Family"],
           "Family universe count changed")
    by_id={x["family_id"]:x for x in families}
    ensure(len(by_id)==len(families),"duplicate Family ID in universe")
    ensure(sha(inventory)==ranking.get("S0_inventory_semantic_sha256"),
           "ranking does not match the canonical Family inventory SHA")
    ensure(isinstance(chosen,list) and len(chosen)==ranking.get("first500_new_model_targets"),
           "selection count mismatch")
    ensure(len(chosen)==len({x["family_id"] for x in chosen}),
           "duplicate selected Family")
    ensure(len(chosen)==500,"expected exactly 500 explicitly selected targets")
    schedule={}
    for day_index,batch in enumerate(ranking.get("nightly_batches",[]),1):
        for slot in batch.get("items",[]):
            fid=slot["family"]
            ensure(fid not in schedule,"duplicate scheduled family")
            schedule[fid]={"batch":day_index,"slot":slot["slot"]}
    ensure(set(schedule)=={x["family_id"] for x in chosen},
           "schedule and selected families are not identical")
    tasks=[]
    for item in chosen:
        fid=item["family_id"]
        ensure(fid in by_id,"selected Family not in current universe: "+fid)
        row=by_id[fid]
        ensure(row["category"]==item["category"],"Family category drift: "+fid)
        ensure(not item.get("already_registered_family"),
               "existing registered Family must not be added as a new model target")
        status=item["readiness"] if item["readiness"] in STATES else None
        ensure(status is not None,"unsupported readiness state for "+fid)
        form=item.get("first_form_proposal")
        if status=="blocked_form_definition":
            ensure(form is None,"Form blocker should not invent proposal")
        else:
            ensure(isinstance(form,str) and form,"existing Form identity required for "+fid)
            ensure(form in row.get("forms",[]),"Form proposal absent from current Family: "+fid)
        deps=item.get("unimplemented_geometry_prerequisites") or []
        ensure(isinstance(deps,list),"geometry prereqs must be list")
        tasks.append({
            "task_id":"family:"+fid,
            "family_id":fid,
            "first_form":form,
            "category":item["category"],
            "source_group":item["source_group"],
            "rank":item["rank"],
            "night_target":schedule[fid]["batch"],
            "slot":schedule[fid]["slot"],
            "kind":"new_family_first_form",
            "state":status,
            "needs_preflight":True,
            "dispatch_started":False,
            "dependencies":(
                ["form_definition"] if status=="blocked_form_definition" else
                deps if status=="blocked_geometry_foundation" else
                ["space_contract"] if status=="blocked_space_contract" else
                ["form_identity_and_authoring_acceptance"]
            ),
            "contract_sha256":ranking["S0_inventory_semantic_sha256"],
            "source_selection_rank":item["all_family_priority_rank"],
        })
    ensure({x["rank"] for x in tasks}==set(range(1,501)),
           "selection rank must be contiguous")
    counts=dict(Counter(x["state"] for x in tasks))
    ensure(counts.get("authoring_candidate",0)==ranking["selected_readiness"].get("authoring_candidate",0),
           "state totals no longer match source ranking")
    return {
        "schema_version":SCHEMA,
        "stage":1,
        "status":"planned_not_dispatched",
        "authority":"2973-family-open-world-inventory-and-first500-selection",
        "inventory_path":"catalog/home_inventory_open_world.v4.json",
        "inventory_sha256":sha(inventory),
        "ranking_path":"catalog/model_500_priority_plan.v1.json",
        "ranking_sha256":sha(ranking),
        "family_universe_count":len(families),
        "target_count":len(tasks),
        "target_per_night":ranking.get("models_target_per_night"),
        "planned_nights":ranking.get("production_nights"),
        "counts_by_state":counts,
        "tasks":tasks,
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=DEFAULT_OUTPUT)
    p.add_argument("--verify",action="store_true",
                   help="reject if committed worklist differs from current source")
    ns=p.parse_args()
    record=make(load(INVENTORY),load(RANKING))
    new=json.dumps(record,ensure_ascii=False,sort_keys=True,indent=2)+"\n"
    if ns.verify:
        ensure(ns.out.exists() and ns.out.read_text(encoding="utf-8-sig")==new,
               "execution worklist is stale; regenerate and review")
    else:
        ns.out.parent.mkdir(parents=True,exist_ok=True)
        ns.out.write_text(new,encoding="utf8")
    print(json.dumps({k:record[k] for k in ("schema_version","status","family_universe_count",
                  "target_count","target_per_night","planned_nights","counts_by_state")},
                     indent=2,sort_keys=True))


if __name__=="__main__":
    main()
