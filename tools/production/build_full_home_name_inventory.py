#!/usr/bin/env python3
"""Build a non-capped, auditable household 3D item name inventory.

Enumerates distinct physical object Family names. No new Form topology is
invented. Unlike SKU catalogs, an object's brand, dimension, finish or
installation environment does not make a separate Family.
"""
from __future__ import annotations
from collections import defaultdict
from datetime import datetime, timezone
import argparse, json, re, sys, hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
CAT=ROOT/"catalog"
NEW_CATS={
"tools_diy":"工具五金与DIY","personal_care":"个人护理与家庭健康",
"clothing_footwear":"衣物鞋包与随身用品","mobility_recreation":"交通运动与露营",
"food_grocery":"食品及厨房陈设","home_infrastructure":"住宅电气及给排水基础设施"}
NEW_GROUPS={
"hand_tools":"手动工具","power_tools":"电动工具",
"fasteners_hardware":"五金紧固件","painting_decorating":"油漆与装饰工具",
"measuring_testing":"测量检测","hair_grooming":"美发美容工具",
"bathroom_personal_items":"卫浴个人用品","home_health_devices":"家庭健康设备",
"clothing":"服装","footwear_accessories":"鞋履随身配饰",
"luggage_storage":"行李箱包整理","vehicles_and_bikes":"车辆及自行车",
"vehicle_accessories":"车辆及骑行附件","sports_equipment":"体育用品",
"camping_travel":"露营旅行","fresh_produce":"生鲜果蔬",
"bakery_prepared_food":"烘焙及成品食物","pantry_packaging":"食品包装储藏",
"electrical_distribution":"家用配电电器配件","plumbing_service":"住宅给排水设备"}
# Reviewed S0 identity decisions: a known Form is not a new Family.
EXACT_FORM_FALSE_POSITIVE={"bed_canopy"}  # fabric bed drape != structural canopy bed
SEMANTIC_ALIAS={
    "tile_spacers":"tile_spacer",
    "bathrobe_clothing":"bathrobe",
    "hamper_bag":"laundry_bag",
    "seed_starting_pot":"seed_pot",
    "salad_bowl_prepared":"salad_bowl",  # prepared contents belong to instance composition
    "soup_bowl_prepared":"soup_bowl",    # soup is contents of an existing bowl
    "bike_shed":"bicycle_shelter",
    "cat_litter_tray":"pet_litter_box",
    "garage_wall_charger":"charging_wallbox",
    "boxing_heavy_bag":"boxing_bag",
    "file_tray":"document_tray",
}
SOURCES=[
{"title":"IKEA Switzerland all product departments","url":"https://www.ikea.com/ch/en/cat/products-products/",
"coverage":"furniture, smallwares, outdoor, textiles, kitchen, bath, home office"},
{"title":"The Home Depot departments","url":"https://www.homedepot.com/",
"coverage":"building, electrical, tools, lighting, plumbing, lawn and garden, garage"},
{"title":"GS1 GPC standards hierarchy","url":"https://www.gs1ie.org/standards/data-exchange/global-product-classification-gpc/",
"coverage":"segment/family/class/brick classification principles, not class-by-class imported records"},
{"title":"ETIM international technical product categories","url":"https://www.etim-international.com/classification/model-information/",
"coverage":"technical classes, features, units, synonyms; no ETIM class codes claimed"}]
def load(path):return json.loads(Path(path).read_text(encoding="utf-8-sig"))
def save(path,doc):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(doc,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
    tmp.replace(path)
def json_sha(path):
    data=load(path)
    raw=json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(raw.encode("utf8")).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def build():
    baseline=load(CAT/"home_parameter_profiles.v1.json")
    oldcat=load(CAT/"home_categories.v1.json")["categories"]
    inv=load(CAT/"home_object_inventory.v1.json")["clusters"]
    original={x["family"]:x for x in baseline["families"]}
    global_semantics=load(CAT/"home_parameter_ontology.v1.json")["parameters"]
    contract=load(CAT/"coverage_expansion"/"new_group_parameter_contracts.v1.json")
    extended_semantics=contract["added_semantics"]
    need(not (set(global_semantics)&set(extended_semantics)),
         "v4 semantic proposal duplicates a canonical global name")
    all_semantics={**global_semantics,**extended_semantics}
    group_params={}
    for group in baseline["groups"]:
        names=[x["name"] for x in group["required_params"]]
        need(names and len(set(names))==len(names),
             "base group has missing/duplicate semantic names: "+group["id"])
        group_params[group["id"]]=names
    for group,names in contract["group_parameter_keys"].items():
        need(group not in group_params and bool(names) and len(set(names))==len(names),
             "new group semantic names invalid "+group)
        group_params[group]=names
    need(set(group_params)==set(x["cluster"] for x in inv)|set(NEW_GROUPS),
         "not all group domains have parameter profiles")
    for group,names in group_params.items():
        need(set(names)<=set(all_semantics),
             "group contains unknown semantic keys: "+group)
    group_parent={x["cluster"]:x["primary_category"] for x in inv}
    need(len(original)==len(baseline["families"]) and
         len(group_parent)==len(inv),"duplicate source baseline family or group")
    legacy=load(CAT/"coverage_expansion"/"legacy_names_zh.v1.json")["groups"]
    by_original_group=defaultdict(list)
    for f in baseline["families"]:by_original_group[f["group"]].append(f["family"])
    need(set(legacy)==set(by_original_group),"all legacy Family groups must have translated names")
    old_zh={}
    for group,ids in by_original_group.items():
        labels=legacy[group]
        need(len(ids)==len(labels),"legacy Family labels not aligned for "+group)
        for fid,zh in zip(ids,labels):
            need(zh.strip(),"missing Chinese Family label "+fid)
            old_zh[fid]=zh
    original_count=len(original)
    original_cat_count=len(oldcat)
    original_group_count=len(group_parent)
    original_form_count=sum(len(f["forms"]) for f in baseline["families"])
    cats=[{"id":x["id"],"label_zh":x["label_zh"],"source":"prior_S0"} for x in oldcat]
    for id,zh in NEW_CATS.items():cats.append({"id":id,"label_zh":zh,"source":"coverage_gap"})
    families=[]
    for f in baseline["families"]:
        key=f["family"]
        group=f["group"]
        cat=group_parent[group]
        families.append({
          "family_id":key,"name_zh":old_zh[key],"name_en":key.replace("_"," "),
          "category":cat,"subcategory":group if group!=cat else None,
          "source_group":group,"origin":"original_500",
          "design_parameter_keys":group_params[group],
          "forms":[x["id"] for x in f["forms"]],
          "form_status":"enumerated_candidate_forms",
          "not_a_built_asset":True})
    parts=sorted((CAT/"coverage_expansion").glob("part??.json"))
    need(len(parts)>0,"no authored category coverage input found")
    collisions=[]
    first={}
    family_form_alias={}
    for f in baseline["families"]:
        for frm in f["forms"]:
            canonical=f["family"]+"/"+frm["id"]
            for candidate in (f["family"]+"_"+frm["id"],frm["id"]+"_"+f["family"]):
                if candidate not in EXACT_FORM_FALSE_POSITIVE:
                    family_form_alias.setdefault(candidate,set()).add(canonical)
    form_synonyms=[]
    near_synonyms=[]
    group_ownership={}
    for part in parts:
        source=load(part)
        need(source["schema_version"]==1,"bad part schema")
        for index,x in enumerate(source["rows"],1):
            id=x["family_id"];name=x["name_zh"].strip()
            group=x["group"];cat=x.get("category",group_parent.get(group))
            need(re.fullmatch(r"[a-z][a-z0-9_]*",id) and len(name)>0,"invalid family "+str(x))
            need(cat in {c["id"] for c in cats},"unknown category "+str(x))
            if group in group_parent:
                need(cat==group_parent[group],"legacy group rehomed "+group)
            else:
                need(group in NEW_GROUPS and cat in NEW_CATS,"unknown new subgroup "+group)
                if group in group_ownership:
                    need(group_ownership[group]==cat,"new group parent conflict "+group)
                group_ownership[group]=cat
            provenance={"part":part.name,"line":index,"category":cat,"group":group,"zh":name}
            if id in family_form_alias:
                matches=family_form_alias[id]
                need(len(matches)==1,"exact Form alias has ambiguous canonical target "+id)
                canonical=next(iter(matches))
                target_family=canonical.split("/")[0]
                target_group=original[target_family]["group"]
                form_synonyms.append({"candidate":provenance,
                    "canonical_family_form":canonical,
                    "target_group":target_group,
                    "reason":"existing_S0_form_name_not_new_family"})
                continue
            if id in SEMANTIC_ALIAS:
                near_synonyms.append({"candidate":provenance,
                    "canonical_family":SEMANTIC_ALIAS[id],
                    "reason":"reviewed_semantic_duplicate_or_composed_scene_not_new_family"})
                continue
            if id in original:
                collisions.append({"family_id":id,"reason":"already_in_original_500",
                  "canonical_original_group":original[id]["group"],"candidate":provenance,
                  "action":"quarantine_not_counted"})
                continue
            if id in first:
                collisions.append({"family_id":id,"reason":"duplicated_across_new_parts",
                  "first":first[id],"candidate":provenance,"action":"quarantine_not_counted"})
                continue
            first[id]=provenance
            families.append({
              "family_id":id,"name_zh":name,"name_en":id.replace("_"," "),
              "category":cat,"subcategory":group if group!=cat else None,
              "source_group":group,"origin":"expanded_name_candidate",
              "design_parameter_keys":group_params[group],
              "forms":[],"form_status":"form_topologies_not_yet_enumerated",
              "origin_file":part.name,"not_a_built_asset":True})
    need(set(group_ownership)==set(NEW_GROUPS),"some proposed new groups have no names")
    canonical_ids={f["family_id"] for f in families}
    for d in near_synonyms:
        need(d["canonical_family"] in canonical_ids,
             "semantic alias target does not exist "+d["canonical_family"])
    need(len({f["family_id"] for f in families})==len(families),"duplicate survived")
    need(sum(len(f["forms"]) for f in families)==original_form_count,
         "the old Form inventory was modified instead of extending names")
    cnt={"original_Family":original_count, "new_family_unique":len(families)-original_count,"total_named_Family":len(families),
         "raw_new_candidate_names":sum(len(load(p)["rows"]) for p in parts),
         "quarantined_exact_id_collisions":len(collisions),
         "existing_Form_aliases_excluded_as_new_Family":len(form_synonyms),
         "reviewed_semantic_and_scene_aliases_excluded":len(near_synonyms),
         "original_categories":original_cat_count,"new_categories":len(NEW_CATS),
         "total_categories":len(cats),"original_source_groups":original_group_count,
         "new_source_groups":len(NEW_GROUPS),"total_source_groups":original_group_count+len(NEW_GROUPS),
         "Form_ids_enumerated_from_original_catalog":original_form_count,
          "new_Family_without_Form_topology_list":len(families)-original_count,
         "Form_total_exactly_known":False,
          "conditional_model_count_if_all_new_Family_IDs_remain_distinct_and_each_gets_one_Form":original_form_count+len(families)-original_count}
    bycat=defaultdict(lambda:{"prior":0,"new":0,"groups":set()})
    for f in families:
        d=bycat[f["category"]]
        d["prior" if f["origin"]=="original_500" else "new"]+=1
        d["groups"].add(f["source_group"])
    doc={"schema_version":4,"stage":"S0",
         "status":"open_world_full_name_sweep_not_proven_globally_closed",
         "source_snapshot_version":"2026-11-12-v4",
         "scope":"visible residential physical objects, interior and exterior, fixtures, household possessions, gardening and garage, personal goods, pantry shapes and technical installations",
         "not_in_scope":"brand SKU variations, all biological cultivars, industrial-only items, intangible services, every possible dimension/material combination",
         "no_fixed_family_target":True,"no_fixed_category_target":True,
         "why_Family_can_grow":"market and use cases evolve; additions are evidence-driven and de-duplicated, never rejected to preserve a round count",
         "counts":cnt,"categories":cats,
         "new_subcategories":[{"id":g,"label_zh":NEW_GROUPS[g],"category":cat}
                              for g,cat in sorted(group_ownership.items())],
         "category_coverage":[{"id":cat["id"],"label_zh":cat["label_zh"],
           "original":bycat[cat["id"]]["prior"],"new":bycat[cat["id"]]["new"],
           "total":bycat[cat["id"]]["prior"]+bycat[cat["id"]]["new"],
           "groups":sorted(bycat[cat["id"]]["groups"])} for cat in cats],
         "families":sorted(families,key=lambda f:(f["category"],f["source_group"],f["family_id"])),
         "category_crosswalk_sources":SOURCES,
         "source_input_json_sha256":{p.relative_to(ROOT).as_posix():json_sha(p)
              for p in [CAT/"home_categories.v1.json",
                        CAT/"home_object_inventory.v1.json",
                        CAT/"home_parameter_profiles.v1.json",
                        CAT/"home_parameter_ontology.v1.json",
                        CAT/"coverage_expansion"/"legacy_names_zh.v1.json",
                        CAT/"coverage_expansion"/"new_group_parameter_contracts.v1.json",
                        *parts]},
         "semantic_domains_file":"catalog/home_parameter_domains_open_world.v4.json",
         "limitations":[
          "Open world: no finite list proves every historical and future household object",
          "External taxonomy sources used as domain crosschecks; individual rows are curated proposals, not licensed full-source imports",
          "New names still require semantic near-duplicate review; exact-ID collisions isolated and counted",
          "Only 1208 older Form variants enumerated; new Family structures not fabricated",
          "Existing S1 plan and S2 queue do not cover expanded name universe and must not be used to claim full-scope production"]}
    doc_new_groups=[{"id":g,"category":cat} for g,cat in group_ownership.items()]
    parameters_doc={
        "schema_version":4,"stage":"S0",
        "status":"all_group_parameter_domains_named_and_typed_not_all_Form_numeric_bounds",
        "global_ontology_existing":len(global_semantics),
        "new_semantic_proposals":len(extended_semantics),
        "total_design_parameter_vocabulary":len(all_semantics),
        "runtime_parameter_implementation_certified":False,
        "new_groups_select_applicable_form_subset":True,
        "numeric_bounds_defaulted_or_fabricated":False,
        "group_domains":[{"group":g,
          "category":next((x["primary_category"] for x in inv if x["cluster"]==g),
                           next((x["category"] for x in doc_new_groups
                                 if x["id"]==g),None)),
          "semantic_keys":names}
          for g,names in sorted(group_params.items())],
        "added_semantics":extended_semantics,
        "original_semantic_key_count":len(global_semantics)}
    # Flag probable Family/Form relationships without asserting a resolution.
    # A common token is not proof of the same physical model.
    overlap=[]
    baseline_keys=[k for k in original if len(k)>=5]
    for f in families:
        if f["origin"]!="expanded_name_candidate":
            continue
        id=f["family_id"]
        matches=[k for k in baseline_keys
                 if id.startswith(k+"_") or id.endswith("_"+k)]
        if matches:
            longest=max(matches,key=len)
            overlap.append({"candidate_family":id,"candidate_category":f["category"],
              "related_legacy_family":longest,
              "related_legacy_category":group_parent[original[longest]["group"]],
              "status":"needs_semantic_form_vs_family_review_not_auto_deduped"})
    cnt["potential_near_name_family_form_relationships_pending_review"]=len(overlap)
    issues={"schema_version":3,
            "status":"exact_aliases_removed_near_semantic_overlap_not_claimed_resolved",
            "total_exact_id_collisions":len(collisions),"rows":collisions,
            "existing_form_aliases":form_synonyms,
            "reviewed_semantic_scene_aliases":near_synonyms,
            "remaining_generic_token_overlap_needs_review":bool(overlap),
            "potential_family_vs_form_relationships":overlap}
    return doc,issues,parameters_doc

def make_markdown(doc,issues):
    c=doc["counts"]
    lines=["# 全家居可见物品 Family 全量名称摸排 v4","",
      "本清单是**当前版本的完整逐名枚举结果**，不设 500 个上限，也不把尚未列举的物品假称不存在。",
      "统计范围：住宅室内、阳台、露台、花园、车库、衣物食品、工具、运动及安装配套等可见实物种类。品牌 SKU、尺寸颜色材质变体不按 Family 重计。",
      "",
      f"**Family 合计 {c['total_named_Family']} = 旧 {c['original_Family']} + 新去重 {c['new_family_unique']}。原始追加候选 {c['raw_new_candidate_names']} 条，精确 ID 重复 {c['quarantined_exact_id_collisions']} 条隔离。**",
      f"**Category {c['total_categories']}（旧 24 + 新 {c['new_categories']}），物品覆盖组 {c['total_source_groups']}（旧 44 + 新 {c['new_source_groups']}）。**",
      f"旧清单已明确 Form {c['Form_ids_enumerated_from_original_catalog']} 个；新 {c['new_Family_without_Form_topology_list']} 个候选 Family 尚未逐族枚举 Form，因此独立模型总数**无法精确计算**。只有在它们全部通过语义复核、且每族至少 1 Form 时，条件性最小制作量才是 {c['conditional_model_count_if_all_new_Family_IDs_remain_distinct_and_each_gets_one_Form']}。",
      "",
      "权威机器清单见 catalog/home_inventory_open_world.v4.json；重复名字见 catalog/home_inventory_name_collisions.v4.json。",
      "## 分类规模",""]
    lines.extend(["| Category | 既有 Family | 新增候选 | 合计 |",
                  "|---|---:|---:|---:|"])
    for cat in doc["category_coverage"]:
        lines.append("| "+cat["label_zh"]+" ("+cat["id"]+") | "
                     +str(cat["original"])+" | "+str(cat["new"])+" | "
                     +str(cat["total"])+" |")
    lines.extend(["","## 每个 Category 的全部 Family 名称（共 "+str(c["total_named_Family"])+" 项）",""])
    categories={x["id"]:x for x in doc["categories"]}
    for cat in doc["category_coverage"]:
        id=cat["id"]
        lines.append("### "+cat["label_zh"]+" ("+id+") — "+str(cat["total"])+" Family")
        lines.append("")
        bygroup=defaultdict(list)
        for f in doc["families"]:
            if f["category"]==id:bygroup[f["source_group"]].append(f)
        for group,rows in sorted(bygroup.items()):
            lines.append("**"+group+" ("+str(len(rows))+")**")
            for f in rows:
                desc=(f["name_zh"]+" / " if f["name_zh"] else "")
                tail=" | Form "+str(len(f["forms"])) if f["forms"] else " | Form 待枚举"
                lines.append("- "+desc+f["family_id"]+tail)
            lines.append("")
    lines.extend([
      "## 去重审计和参数语义范围","",
      "已清除 "+str(len(issues["existing_form_aliases"]))+" 个与旧 Form 完全对应的候选名称、"
        +str(len(issues["reviewed_semantic_scene_aliases"]))+" 个明确同义/场景组合名称，"
        +str(issues["total_exact_id_collisions"])+" 个重复 ID，全部留存来源记录。",
      "另有 "+str(len(issues["potential_family_vs_form_relationships"]))+" 个词形相关的潜在 Family/Form 重叠，需要逐个复核；当前数字**不是独立语义审查后的世界总量**。",
      "全局设计语义 173 个，新增 33 个候选语义，合计 206 个；64 个物品组均已列参数域，**未伪造新 Form 的数值限制或几何实现**。",
      "语义详情在 catalog/home_parameter_domains_open_world.v4.json。",
      "",
      "## 规则与缺口","",

      "- 完整的名字列表不是完整的几何变体列表；Form 只有结构/运动机制改变才新建。",
      "- 新分类不能依照 24 和 500 的历史数值拒绝入库；需要唯一主 Category、可选专业细分类、明确的英文 ID 和中文名称。",
      "- 名字/同义词的近重复仍需逐项审核，不能因为精确 ID 不同就保证是不同 Family。",
      "- 不会把 500 个旧族或本轮最终数声称为全世界家居物品总量。",
      "",
      "参考的分类目录（用于查漏，而不是逐条 SKU 证明）：",
      "- https://www.ikea.com/ch/en/cat/products-products/",
      "- https://www.homedepot.com/",
      "- https://www.etim-international.com/classification/model-information/",
      "- https://www.gs1ie.org/standards/data-exchange/global-product-classification-gpc/",
      "",
      "## 精确 ID 重复项","",
      "检出 "+str(issues["total_exact_id_collisions"])+" 条潜在重复候选，已隔离不计入新增 Family。逐项来源和冲突理由见 JSON。"])
    return "\n".join(lines)+"\n"

def main(argv=None):
    a=argparse.ArgumentParser()
    a.add_argument("--out",type=Path,default=CAT)
    opts=a.parse_args(argv)
    try:
        doc,issues,parameters=build()
        save(opts.out/"home_inventory_open_world.v4.json",doc)
        save(opts.out/"home_inventory_name_collisions.v4.json",issues)
        save(opts.out/"home_parameter_domains_open_world.v4.json",parameters)
        (ROOT/"docs"/"HOME_INVENTORY_FULL_NAMES_V4.md").write_text(make_markdown(doc,issues),encoding="utf8")
        print(json.dumps({"ok":True,"counts":doc["counts"],
                          "collisions_sample":issues["rows"][:10]},ensure_ascii=False))
        return 0
    except (ValueError,KeyError,OSError) as e:
        print(json.dumps({"ok":False,"error":str(e)},ensure_ascii=False),file=sys.stderr)
        return 2
if __name__=="__main__":sys.exit(main())