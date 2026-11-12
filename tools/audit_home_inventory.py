#!/usr/bin/env python3
"""Read-only audit of Interior physical object archetypes and parameter gaps."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
C=ROOT/"catalog"
Q=chr(96)

def load(name):return json.loads((C/name).read_text(encoding="utf-8"))

def audit():
    inv=load("home_object_inventory.v1.json")
    tax=load("home_categories.v1.json")
    rules=load("parametric_rules.v1.json")
    src=load("form_parameters_windows.v1.json")
    roadmap=load("model_roadmap.v1.json")
    roots={c["id"] for c in tax["categories"]}
    policies={p["id"]:p for p in rules["category_policies"]}
    if len(roots)!=24 or roots != set(policies):raise ValueError("Baseline roots/policies mismatch")
    cl=inv["clusters"]
    if len({x["cluster"] for x in cl})!=len(cl):raise ValueError("Duplicate cluster")
    owner={f:c["id"] for c in tax["categories"] for f in c["existing_families"]}
    if len(owner)!=31:raise ValueError("Expected 31 existing family owners")
    families={};forms=set();gaps=[];group_counts=defaultdict(lambda:{"families":0,"forms":0,"clusters":0})
    for c in cl:
        name=c["cluster"]
        if not re.fullmatch("[a-z][a-z0-9_]*",name) or c["primary_category"] not in roots:
            raise ValueError("Invalid subcategory "+name)
        if not c["candidate_families"]:raise ValueError("Empty subcategory "+name)
        for k in ("required_operations","required_material_families","required_parameter_semantics","environment_profiles"):
            if not c.get(k) or len(c[k])!=len(set(c[k])):raise ValueError("Duplicate/empty "+k+" at "+name)
        pol=policies[c["primary_category"]]
        g0=sorted(set(c["required_operations"])-set(rules["geometry_operations"]))
        g1=sorted(set(c["required_operations"])-set(pol["allowed_operations"]))
        m0=sorted(set(c["required_material_families"])-set(rules["material_system"]["material_families"]))
        m1=sorted(set(c["required_material_families"])-set(pol["allowed_material_families"]))
        group_counts[c["primary_category"]]["clusters"]+=1
        for f in c["candidate_families"]:
            id=f["id"]
            if not re.fullmatch("[a-z][a-z0-9_]*",id) or id in families:
                raise ValueError("Duplicate family "+id)
            if not f["forms"] or len(f["forms"])!=len(set(f["forms"])):
                raise ValueError("Duplicate or missing form in "+id)
            if any(not re.fullmatch("[A-Za-z][A-Za-z0-9_]*",v) for v in f["forms"]):
                raise ValueError("Bad form in "+id)
            families[id]={"forms":set(f["forms"]),"category":c["primary_category"]}
            forms.update({(id,x) for x in f["forms"]})
            group_counts[c["primary_category"]]["families"]+=1
            group_counts[c["primary_category"]]["forms"]+=len(f["forms"])
        gaps.append({"cluster":name,"category":c["primary_category"],
              "families":len(c["candidate_families"]),
              "forms":sum(len(f["forms"]) for f in c["candidate_families"]),
              "missing_global_geometry":g0,"missing_category_geometry":g1,
              "missing_global_materials":m0,"missing_category_materials":m1,
              "geometry_runtime_verified":False})
    family_matrix=[]
    for c in cl:
        row=next(x for x in gaps if x["cluster"]==c["cluster"])
        for f in c["candidate_families"]:
            family_matrix.append({
               "family":f["id"],"category":c["primary_category"],"subcategory":c["cluster"],
               "environments":c["environment_profiles"],
               "forms":f["forms"],"required_dimensions_and_functions":c["required_parameter_semantics"],
               "required_geometry":c["required_operations"],"required_materials":c["required_material_families"],
               "missing_geometry_primitives":row["missing_global_geometry"],
               "missing_category_geometry_admission":row["missing_category_geometry"],
               "missing_category_material_admission":row["missing_category_materials"],
               "production_readiness":"source_registered_needs_browser_qa" if f["id"] in owner else "candidate_needs_geometry_and_schema_review",
               "browser_parameterized":False,
               "form_identity_review_required":True
            })
    source_forms={(f["family"],f["form"]) for f in src["forms"]}
    source_families={f["family"] for f in src["forms"]}
    if len(source_forms)!=72 or len(source_families)!=31:raise ValueError("Bad Windows source snapshot")
    if source_forms-forms:raise ValueError("Canonical current forms absent "+str(sorted(source_forms-forms)))
    if any(families[f]["category"]!=owner[f] for f in source_families):
        raise ValueError("Canonical family primary-category drift")
    roadmap_missing=[{"id":j["id"],"family":j["family"],"form":j["form"],
                       "reason":"family_missing" if j["family"] not in families else "form_name_mismatch"}
                     for j in roadmap["jobs"] if (j["family"],j["form"]) not in forms]
    sizecoded=[{"id":j["id"],"family":j["family"],"form":j["form"]}
               for j in roadmap["jobs"] if re.search(r"_\d+(?:cm)?$",j["form"])]
    gmiss=Counter(x for c in gaps for x in c["missing_global_geometry"])
    mgap=Counter(x for c in gaps for x in c["missing_category_materials"])
    counts={
       "top_level_categories":len(roots),"subcategories":len(cl),
       "archetype_families":len(families),"archetype_forms":len(forms),
       "existing_windows_families":len(source_families),"existing_windows_forms":len(source_forms),
       "not_in_blender_families":len(families)-len(source_families),
       "not_in_blender_forms":len(forms)-len(source_forms),
       "clusters_needing_new_geometry_primitives":sum(bool(c["missing_global_geometry"]) for c in gaps),
       "clusters_needing_category_geometry_admission":sum(bool(c["missing_category_geometry"]) for c in gaps),
       "clusters_needing_category_material_admission":sum(bool(c["missing_category_materials"]) for c in gaps),
       "roadmap_jobs":len(roadmap["jobs"]),"roadmap_names_to_reconcile":len(roadmap_missing),
       "roadmap_sizecoded_forms_to_review":len(sizecoded),
       "threejs_parametric_forms_verified":0
    }
    return {"ok":True,"schema_version":1,"not_exhaustive":True,"counts":counts,
       "new_geometry_capabilities_required":dict(gmiss.most_common()),
       "category_material_admission_gaps":dict(mgap.most_common()),
       "proposed_physical_material_families":list(inv["proposed_material_family_extensions"]),
       "proposed_parameter_extensions":inv["proposed_parameter_extensions"],
       "recommended_new_top_level_domains":inv["recommended_new_top_level_domains_for_v2_review"],
       "roadmap_unmatched":roadmap_missing,"roadmap_sizecoded":sizecoded,
       "by_category":dict(sorted(group_counts.items())),"cluster_gaps":gaps,
       "family_adaptation_matrix":family_matrix,
       "limits":["Curated archetype enumeration only, not a complete SKU or worldwide object list",
                 "Geometric operation declaration does not prove an implemented Blender or Three.js operation",
                 "Material-family compatibility is not validated browser PBR quality or weather rating",
                 "A single missing family can be added through the reviewed taxonomy gate",
                 "Named family/form cannot be claimed built until registry source, Blender QA and Browser QA prove it"]}

def report_md(a,inv):
    cnt=a["counts"]
    lines=["# Interior 全家居物品枚举与参数覆盖审计","",
       "状态：人工整理的家居和庭院空间可见物品类型清单，不是已建成模型、商品 SKU 全库或全球穷尽证明。","",
       "## 关键统计","",
       "| 统计项 | 数量 |","|---|---:|"]
    names=[
     ("top_level_categories","现有顶层类别"),
     ("subcategories","细分类别组"),
     ("archetype_families","枚举物品家族"),
     ("archetype_forms","候选几何形态"),
     ("existing_windows_families","已有 Blender 家族"),
     ("existing_windows_forms","已有 Blender 形态"),
     ("not_in_blender_families","未有 Blender 生成器的家族"),
     ("not_in_blender_forms","未有 Blender 生成器的形态"),
     ("clusters_needing_new_geometry_primitives","需要扩展底层几何操作的细分类"),
     ("clusters_needing_category_material_admission","需要扩展类别材料准入的细分类"),
     ("roadmap_names_to_reconcile","旧 37 任务中需统一命名的项"),
     ("roadmap_sizecoded_forms_to_review","旧 Roadmap 中尺寸被写进形态名的项"),
     ("threejs_parametric_forms_verified","本次审计证实可在 Three.js 连续调参的形态")]
    for k,label in names:lines.append("| "+label+" | "+str(cnt[k])+" |")
    lines += ["","## 不能直接宣布 24 类全覆盖的原因","",
      "第一，旧 outdoor_garden 把活动家居、围栏、地形、种植、灌溉、遮阳、水景混在一起；各类需要不同的几何和安装规则。",
      "第二，室内外是另一条独立的适用环境轴；同一个家具家族不应仅因搬到阳台就复制一个型号，而要有耐候、湿区、防紫外、荷载与安装属性。",
      "第三，原来的九种几何操作并不能直接覆盖复杂地形、硬质铺装、弯曲管线、水面与风张力的参数化。",
      "第四，传统家居参数中 cm/颜色/材质不足以描述户外排水、面积、流量、承重、坡度和维修净空。",
      "",
      "## 新增几何操作缺口（拟议，当前尚未实现）","",
      "| 操作 | 涉及细分类数 |","|---|---:|"]
    for k,n in a["new_geometry_capabilities_required"].items():lines.append("| "+Q+k+Q+" | "+str(n)+" |")
    lines += ["","## 必须扩展的物理材料族（拟议）","",
        ", ".join(Q+x+Q for x in a["proposed_physical_material_families"]),"",
        "新增建议单位： "+", ".join(Q+x+Q for x in a["proposed_parameter_extensions"]["units"]), "",
        "建议优先独立审查的八个顶层领域（先不改变已上线分类）",""]
    for x in a["recommended_new_top_level_domains"]:
        lines.append("- "+Q+x["id"]+Q+": "+x["reason"])
    lines += ["","## 完整细分类与候选家族/形态","",
      "每一行是规划目录中的候选，不等同于 Windows 已实现，也不等同于机器已通过几何操作能力适配。",""]
    for c in inv["clusters"]:
        gap=next(x for x in a["cluster_gaps"] if x["cluster"]==c["cluster"])
        lines += ["### "+c["cluster"]+" → "+c["primary_category"],"",
           "适用空间："+", ".join(c["environment_profiles"])+"。"+
           " 家族 "+str(gap["families"])+"；形态 "+str(gap["forms"])+"。",
           "",
           "基本几何："+", ".join(c["required_operations"])+"。",
           " 主要材料："+", ".join(c["required_material_families"])+"。",
           " 尺寸/功能参数："+", ".join(c["required_parameter_semantics"])+"。","",
           "| 物品家族 | 候选几何形态 |","|---|---|"]
        for item in c["candidate_families"]:
            lines.append("| "+Q+item["id"]+Q+" | "+", ".join(Q+f+Q for f in item["forms"])+" |")
        if gap["missing_global_geometry"]:
            lines += ["","尚缺几何操作："+", ".join(Q+x+Q for x in gap["missing_global_geometry"])]
        lines.append("")
    lines += [
      "## 夜间 Roadmap 的核对事项","",
      "37 项现有 Roadmap 不等于这版 1,206 种形态的全量工作清单。",
      str(cnt["roadmap_names_to_reconcile"])+" 项名称未精确对上，"+str(cnt["roadmap_sizecoded_forms_to_review"])+" 项把数字尺寸编码到 Form 名。",
      "这类 width/length/depth 变体必须先被规范化为参数，避免重复算作新模型。",
      "本次不直接改动夜间任务工作区或执行队列；参数化能力尚未实现的 Form，不能靠生成多尺寸 GLB 冒充解决。",
      "",
      "### 逐项需核对的旧任务（保留原任务 ID）","",
      "| ID | Family / Form | 原因 |","|---|---|---|"]
    for mismatch in a["roadmap_unmatched"]:
        lines.append("| "+mismatch["id"]+" | "+Q+mismatch["family"]+"/"+mismatch["form"]+Q+
                     " | "+mismatch["reason"]+" |")
    lines += ["","### Form 名含数值尺寸的任务","",
              "| ID | Family / Form |","|---|---|"]
    for target in a["roadmap_sizecoded"]:
        lines.append("| "+target["id"]+" | "+Q+target["family"]+"/"+target["form"]+Q+" |")
    lines += ["","## 何时能声称参数适配？","",
      "枚举只能证明哪些对象已经纳入设计范围，以及哪些能力缺失。",
      "逐种物品还需要 Category/Family/Form + 尺寸范围 + 几何操作 + 材质槽 + 环境性能 + 安装锚点 + 净空约束。",
      "未来 Windows 组件资产真实导出且 Mac Viewer 精确验证后，才可以将 Form 标为参数化已实现。",
      "不能对所有现实世界家居物品作最终穷尽声明；保留分类新增提案与审查门槛。",
      "",
      "## 参考","",
      "- IKEA Switzerland products: https://www.ikea.com/ch/en/cat/products-products/",
      "- IKEA Switzerland outdoor: https://www.ikea.com/ch/en/cat/outdoor-products-od001/",
      "- GS1 GPC: https://www.gs1ie.org/standards/data-exchange/global-product-classification-gpc/",
      ""]
    return "\n".join(lines)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["validate","json","render"])
    args=parser.parse_args()
    a=audit()
    if args.action=="validate":
        print(json.dumps({"integrity_pass":True,**a["counts"],
               "unimplemented_geometry":list(a["new_geometry_capabilities_required"])},ensure_ascii=False))
    elif args.action=="json":
        print(json.dumps(a,ensure_ascii=False,indent=2))
    else:
        (ROOT/"docs"/"HOME_OBJECT_INVENTORY_AUDIT.md").write_text(
              report_md(a,load("home_object_inventory.v1.json")),encoding="utf-8")
        matrix={"schema_version":1,
                "scope":"Proposed requirements per physical archetype, not actual geometry/runtime implementation",
                "family_count":len(a["family_adaptation_matrix"]),
                "families":a["family_adaptation_matrix"]}
        (C/"home_family_coverage.v1.json").write_text(
             json.dumps(matrix,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        out=ROOT/"output"/"home_inventory_audit.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(a,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({"generated":"docs/HOME_OBJECT_INVENTORY_AUDIT.md",
               "audit":"output/home_inventory_audit.json",
               "family_matrix":"catalog/home_family_coverage.v1.json",
               "counts":a["counts"]},ensure_ascii=False))
    return 0

if __name__=="__main__":raise SystemExit(main())
