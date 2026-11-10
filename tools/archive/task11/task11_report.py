"""Generate task11/report.md from actual observed Windows files and independent image review."""
import pathlib, json, re, collections
from PIL import Image
from task11_scores import REV
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/"output"/"task11"
get=lambda f:json.loads((OUT/f).read_text(encoding="utf8"))
specs=get("specs.json");first=get("form_results.json");verified=get("form_results_verified.json")
runs=get("runs_verified.json");imports=get("glb_import_results.json")
old=get("baseline_before_export_fix.json");ev=get("eevee_results.json")
families=sorted(set(x["family"] for x in specs))
by={x["family"]+"/"+x["form"]:x for x in verified}
assert len(specs)==70 and len(verified)==70 and len(runs)==210 and len(imports)==70
assert set(REV)==set(by),(set(REV)-set(by),set(by)-set(REV))
assert all(x["generated"] and x["deterministic"] and x["glb_nodes"] for x in verified)
assert all(x["ok"] for x in imports)
part={2:"bed",3:"lamp",4:"cabinet shelf",5:"coffee_table side_table rug",6:"books plant vase",7:"cushion throw tableware",8:"cake candle gift_box string_lights flowers",9:"tablecloth balloon banner tray",10:"armchair desk wardrobe mirror curtain"}
S={}
for key,total in {"table/round":60,"table/rect":60,"table/drop_leaf":52,"chair/dining_wood":60,"chair/upholstered":59,"sofa/two_seat":62,"sofa/three_seat":62,"sofa/L_corner":61}.items():
 S[key]=(total/20,str(total)+"/100","task01")
for task in range(2,11):
 source=(ROOT/"output"/("task%02d"%task)/"report.md").read_text(encoding="utf8",errors="replace")
 fams=set(part[task].split())
 for line in source.splitlines():
  if not line.lstrip().startswith("|"):continue
  cells=[c.strip() for c in line.split("|")[1:-1]]
  if len(cells)<2:continue
  sc=re.match(r"^([1-5](?:\.\d+)?)\s*/\s*5(?=\D|$)",cells[1].replace(" ",""))
  if not sc:continue
  label=re.sub(r"[（(].*","",cells[0].replace(" ","")).strip()
  matches=[k for k in by if k.split("/")[0] in fams and (k==label or ("/" not in label and k.split("/")[1]==label))]
  if len(matches)==1:S[matches[0]]=(float(sc.group(1)),sc.group(1)+"/5","task%02d"%task)
missing=sorted(set(by)-set(S))
print("SELF_SCORES",len(S),"MISSING",missing,flush=True)
sheets=[]
for family in families:
 p=ROOT/"output"/"catalog"/(family+".png")
 try:
  with Image.open(p) as im: im.verify()
  with Image.open(p) as im: size=list(im.size)
  sheets.append({"family":family,"ok":True,"size":size,"path":str(p)})
 except Exception as ex:sheets.append({"family":family,"ok":False,"error":repr(ex)})
(OUT/"catalog_results_final.json").write_text(json.dumps(sheets,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
assert len(sheets)==30 and all(x["ok"] for x in sheets)
with Image.open(OUT/"catalog_overview.png") as im:
 im.verify()
with Image.open(OUT/"catalog_overview.png") as im:
 overview_size=im.size
diff=[]
for k,(rating,reason) in REV.items():
 if k in S and abs(S[k][0]-rating)>1:diff.append((k,S[k][0],rating,reason))
T=chr(96)
mark=lambda s:T+s+T
out=[]
A=out.append
A("# Interior Task11 — 全目录检查与独立复评")
A("")
A("2026-11-10 / Windows / Blender 5.2.3 LTS / 后台 -b；无新建品类；仅 Workbench 与 EEVEE；未使用 Cycles、外部模型/贴图或付费资源；没有对 reference/、space-mcp-prototype/ 执行修改，未运行 Git commit。")
A("")
A("## 1. 实测总结果")
A("")
A("- 30 个已注册品类，70 个默认形态；均可单独生成 GLB、item.json、Workbench 预览。")
A("- 最终默认形态 70×3=210 个独立 Blender 进程，70/70 生成通过、70/70 GLB 和 item.json 两种 SHA-256 均逐字节稳定。详见 runs_verified.json、form_results_verified.json。")
A("- 最终 70/70 GLB 已通过 bpy.ops.import_scene.gltf 重导入，并记录所有节点名（glb_import_results.json 和附录）。不是只验证 GLB 文件扩展名。")
A("- 30/30 目录 PNG 经 PIL 校验可解码；初次 cabinet 并行渲染因 Intel ig9icd64.dll 崩溃，改用 -t 1 后重渲成功。最终结果在 catalog_results_final.json。")
A("- 总览图 output/task11/catalog_overview.png；尺寸 %d×%d，包含 30 个品类各一个默认形态。"%overview_size)
A("- 七张 EEVEE 材质/结构预览都成功出图，但 glass、镜面和木纹仍有明显问题，不应将渲染成功等同于视觉标准合格。")
A("- visual_standard.md 的正式 PASS 需要八场景总分≥80/100，A/C/E/F各≥4，无语义/材质硬失败。本次只有单件审核，没有八场景，也未用 Cycles，不声称 B1/B5 或完整视觉验收通过。")
A("")
A("### 确定性问题的真实处置")
A("")
A("1. 在 tools/item_cli.py 打开 export_apply=True 后，倒角/厚度修改器被烘焙至 GLB，但首轮只有 45/70 GLB 字节确定性通过，失败结果原样保存在 form_results.json、runs.json。")
A("2. 后续测试 -t 1 仍为 49/70，通过独立串行执行为 47/70，证明单线程和串行不能彻底解决；保留原始结果在 form_results_singlethread.json、form_results_serial.json。")
A("3. 对比失败 GLB：JSON chunk 和顶点位置一致；不稳定数据是 TEXCOORD UV 浮点数，变化量为 2.98e-8 到 5.96e-8。对本地 73 个已有 item GLB 检查发现 0 张 images、0 个 textures（虽有 344 个带 UV 的图元）；这些 UV 没有可用的贴图消费者。")
A("4. 最终工具保留 export_apply=True，新增 export_texcoords=False，不导出未使用 UV；最终再运行 70×3 独立进程，70/70 双文件 SHA-256 一致，没有对几何位置进行近似舍入。")
A("5. 限制：将来若实现 glTF 纹理烘焙，应重建可复现 UV 并重新验证；现阶段 GLB 的颜色/粗糙度等基础 PBR 不代表完整 Blender 程序化纹理可跨查看器还原。")
A("")
A("## 2. 全量清单：品类 / 形态 / 参数 / 安装 / 原自评分 / 独立评分 / 生成与确定性 / GLB 节点数")
A("")
A("评分依据是实际查看 30 张 Workbench 品类对照图及总览、七张 EEVEE 特写，并结合 visual_standard.md 中 B 形态比例、C 材质、D 风格、F 构图、H 技术瑕疵。1=严重失败、2=较大缺陷、3=基本可辨但需精修、4=较好、5=高质稳定。单模型不涉及完整 A/E/G 场景项，因此不是加权场景总分，也不意味着通过 PASS。仅七种形态已进行本轮 EEVEE 材质观察，其他形态的材质证据有限。")
A("")
A("| 品类 | 形态 | 参数数 | 安装 mount | 原自评分 | 本轮独立分 | 生成 | 3次确定性 | GLB节点数 | 主要不足 |")
A("|---|---|---:|---|---:|---:|:---:|:---:|---:|---|")
for s in sorted(specs,key=lambda z:(z["family"],z["form"])):
 key=s["family"]+"/"+s["form"];r=by[key];grade,note=REV[key]
 A("| %s | %s | %d | %s | %s | %d/5 | %s | %s | %d | %s |"%(s["family"],s["form"],len(s["params"]),s["metadata"].get("mount","?"),S[key][1] if key in S else "未列",grade,"✓" if r["generated"] else "×","✓" if r["deterministic"] else "×",r["node_count"],note))
A("")
A("### 与原自评分相差严格大于 1 分：%d 项"%len(diff))
A("")
A("task01 的自评分本身为 /100 的加权总分，按 /20 换算至 /5 仅用于数值对照；与夜间单件 Workbench 自评分的定义不完全相同，故下表只能作为复核线索。")
A("")
A("| 形态 | 原折合 /5 | 本轮 /5 | 自评－复评 | 原因 |")
A("|---|---:|---:|---:|---|")
for k,original,grade,reason in sorted(diff):
 A("| %s | %g | %d | %+g | %s |"%(k,original,grade,original-grade,reason))
if missing:A("\n原报告未给出明确可匹配自评分的形态（原分留空、不猜）："+", ".join(missing)+"。")
A("")
A("## 3. 至少五项非 Workbench 材质复核：实际完成七项")
A("")
A("| 形态 | EEVEE 路径 | 独立观察 |")
A("|---|---|---|")
observations={
 "sofa/L_corner":"修复后前端软包滚边与支脚归位；材质近纯色、坐垫过规则",
 "bed/platform":"床品和枕头有层次，床头浅橡木纹理像重复短线，布料纤维不够真实",
 "lamp/pendant_globe":"球罩灰黑颗粒状、不能看到玻璃内部，透明/折射不合格",
 "plant/floor_pot":"整体株型和陶盆可用，叶片重叠过规律且缺可见叶脉",
 "tableware/glass":"杯壁深灰不透明、有显著噪点，玻璃硬门槛失败",
 "table/round":"桌边/桌柱木纹呈非常规律的斑马条带，明显不自然",
 "mirror/round_wall":"镜面近黑只有高光，缺真实反射背景，不能作为合格镜面",
}
for e in ev:
 key=e["family"]+"/"+e["form"]
 A("| %s | %s | %s |"%(key,mark("output/task11/eevee/"+e["family"]+"_"+e["form"]+".png"),observations[key]))
A("")
A("7 张 EEVEE 均为 -b 生成。透明/镜面问题至少部分与 EEVEE 后台光线追踪与纯色影棚环境相关；既不能仅靠 Workbench 推断材质合格，也不能把影棚的问题全部归咎于生成几何。应专设带反射目标和不同背景的实验，不用本任务禁止的 Cycles 冒充正式验收。")
A("")
A("## 4. 每项修改：文件、原因、前后结果")
A("")
A("| 修改对象 | 修改原因及内容 | 前后实证 |")
A("|---|---|---|")
A("| tools/item_cli.py | 添加 export_apply=True，把 Bevel/Solidify 等 Blender 修改器实际导出到 GLB | 如 bed/platform 顶点 6,596→53,674；cabinet/sideboard 8,956→65,681。此步骤初始引发 UV 级别哈希不稳定，因此继续修复 |")
A("| tools/item_cli.py 和 tools/task11_one.py | 现有 GLB 无图片贴图，但 Blender 产生极小 UV 浮点漂移；增加 export_texcoords=False，保留几何真实导出 | 最终 70/70 形态×3 次 GLB/JSON 一致；若未来烘焙纹理，需重新建立稳定 UV |")
A("| interior_engine/catalog/items/sofa.py | L_corner 前端滚边、脚、缝线使用错误 Y 参考坐标 -length；统一为 depth/2 - chaise_depth + offset | 修复前 EEVEE 有明显悬空横条/单脚；修复后 EEVEE 和新 catalog/sofa.png 已目视归位；全量 GLB 哈希回归执行 |")
A("| output/catalog/cabinet.png | 初次并行渲染受 Intel 图形驱动 ig9icd64.dll 访问冲突影响 | 在 -b -t 1 下重渲返回成功，PNG 可解码；30/30 目录图覆盖 |")
A("| 新增 tools/task11_*.py 与 output/task11/ | 为 70 个形态补全统一自动化验证、材质预览、独立评价、总览与报告；无新模型品类 | 保留首轮失败和修后 210 次记录、70 条 GLB 重新导入、30 张目录与 7 张 EEVEE，便于复核 |")
A("")
A("共享文件变更之后已对所有 70 个形态重新执行三次独立 Blender 进程回归，最终版本又进行完整 GLB 导入。其他 28 个目录图本轮重绘后沿用；sofa/cabinet 在定位修复后重新绘制。总览在 sofa 修正后重新拼接。")
A("")
A("## 5. 尚未修复的主要问题（优先级）")
A("")
A("1. P1：EEVEE 玻璃（tableware/glass、lamp/pendant_globe）不透明，mirror/round_wall 镜面近黑；必须先准备真实背景和可反射目标，验证材质/光照和光线追踪，不能宣称 B1 达标。")
A("2. P1：木纹（table/round、bed 床头）像重复条纹；亚麻、织物缺真实细尺度经纬结构，GLB 不携带程序纹理烘焙。要以固定材质近景做改进。")
A("3. P1：armchair/wood_frame 后腿穿扶手，bed 被角僵硬；rug 三形态平板、tablecloth/runner 垂端笔直、sofa 模块像盒体、花束只是占位。已修正 sofa/L_corner 明显的离位部件，其余需要建模精修。")
A("4. P1/A4：rug attach_to、tablecloth 的 mount:host、杯盘高度、窗帘墙/窗、镜面贴墙、吊灯/蜡烛实际点亮、靠垫跟随 sofa 都只有 metadata/layout_rules；正式锚点求解和校验未建立。")
A("5. P2：超高/超大变体让 catalog_sheet 格距不理想，lamp 细小吊灯在大弧灯旁难看；wall_shelf 单独预览缺背景墙；bookcase 减层尚未写 clamps；共享几何 helper 耦合 lamp.py；desk 抽屉柜 GLB 有额外父层。")
A("6. P2：本次确定性严格覆盖 70 个形态的默认参数三次，未穷举全部合法参数/随机种子；原夜间非默认测试并不能替代全参数一致性证明。")
A("")
A("## 6. task02–task10 做到和没做到")
A("")
A("| 任务 | 做到 | 没做到 / 余项 |")
A("|---|---|---|")
task={
2:("自动注册及目录通用化；bed 三形态完成","原先重复启动三次；床被角/软包纹理、格距待改；发现的 sofa 悬空已在本轮修"),
3:("lamp 五形态，含弧灯及灯泡、色温/功率元数据","夜间点灯/室内照明未完成；本轮 EEVEE 玻璃球不合格"),
4:("cabinet 三形态、shelf 两形态，柜门抽屉和承载台面","柜内物件/书柜夹层细节、隐藏固定件及书架内层数 clamp 未做"),
5:("coffee_table 三、side_table 二、rug 三；支持表面与 attach 元数据","地毯太平，真正附着布局未实现，目录格距存在缺陷"),
6:("books 二、plant 三、vase 三；种子及装饰元数据","导出漏应用倒角的 GLB 缺陷本次修复；叶脉、水线、织理仍弱"),
7:("cushion 三、throw 二、tableware 三；餐具结构完整","玻璃 EEVEE 不透明；支持座面与扶手自动摆放尚无场景求解"),
8:("cake 二、candle 三、gift_box 二、string_lights 一、flowers 一，共九形态","花束占位，点光源尚未纳入场景，玻璃材质等问题未清"),
9:("tablecloth 二、balloon 二、banner 一、tray 二，桌面手工示意","host 与 table_width 自动传入尚未实现，桌旗垂端过平"),
10:("armchair 二、desk 二、wardrobe 二、mirror 二、curtain 一，共九形态","镜面反射不理想，扶手椅木结构和帘褶仍未精修，墙面定位未实现")
}
for i in range(2,11):
 yes,no=task[i];A("| task%02d | %s | %s |"%(i,yes,no))
A("")
A("task09/tabletop_demo.png："+("文件存在，但只是手动坐标的组合演示，不是场景求解。" if (ROOT/"output"/"task09"/"tabletop_demo.png").exists() else "未找到指定文件，不能确认该组合示意已交付。"))
A("")
A("## 7. ROADMAP 三条线进度")
A("")
A("| 步骤 | 状态 | 证据/缺口 |")
A("|---|---|---|")
A("| A1 | 部分 | Item schema 已用于注册，Space/Scene 仍是草案，缺完整跨字段和引用校验 |")
A("| A2 | 工程验收通过 | 30品类70形态可单独生成/导出/预览，70×3 默认值双哈希通过；不能等同视觉验收 |")
A("| A3–A7 | 未正式交付 | 四空间、八场景、单件操作隔离、独立场景 GLB、ChatGPT/Claude MCP 端到端均未在本轮完成 |")
A("| B1 | 部分，需返工 | 程序节点材质已建；透明玻璃/镜面及木纹未过实际 EEVEE，五材质同图未通过正式验收 |")
A("| B2 | 未正式验收 | studio 有单件 EEVEE 机位/灯光，但四时段、场景光源和≥80 分未验证 |")
A("| B3 | 五个主要品类都存在，质量待提升 | table/chair/sofa/bed/lamp 均能生成，但软包、木纹和灯玻璃未达目标 |")
A("| B4 | 装饰品类已有，密度未验收 | 书、花瓶、植物、毯、靠垫、餐具已建，但 0.5–1.2 组/m² 需要场景求解 |")
A("| B5 | 未完成 | 8 张参考场景未在新引擎复刻，不能报告八场景 PASS |")
A("| C1 | 覆盖常用节庆品类，视觉未验收 | 蛋糕/蜡烛/礼盒/灯串/餐具/花束都已入库，但跨场景精修未验 |")
A("| C2 | 数量目标达到 | 30 品类已达到路线图 30–40 的下限 |")
A("| C3 | 30张目录技术覆盖达到 | 每个品类有形态×三组参数 Workbench 对照图；个别格距构图仍待精修 |")
A("")
A("### 下一步按优先级")
A("")
A("1. P0：把当前 70×3 默认 SHA-256、70 GLB 回导及目录图 PNG 生成变成自动回归门槛；有新纹理后必须重验 UV。")
A("2. P1：先统一修玻璃、镜面、木纹和布料；在有墙和背景/反射物的 EEVEE 固定测试条件下核验，明确不冒用 Cycles 质量。")
A("3. P1：优先修扶手椅交接、床品被角、地毯和桌旗、软包接缝的真实几何，保留修前后 EEVEE/Workbench 对比。")
A("4. A3：复现原型的 L型、凸窗、斜顶和窄长带柱子四空间及分区；不把求解后的坐标写入 Scene 声明。")
A("5. A4：实现 relation/host/support_surfaces 解析、碰撞和净空检查，复现原型 round4 八组场景，并加入装饰密度验证。")
A("6. 再推进 A5/A6/A7、B2/B5 的场景测试和 MCP 对话闭环，暂不继续扩充新模型类别。")
A("")
A("## 8. 最终 GLB 节点名附录（70 项）")
A("")
A("每条均直接取自 form_results_verified.json 的 glb_nodes，真实节点可有嵌套（例如 desk/with_drawers 的 pedestal），不能假设一层结构。")
A("")
for s in sorted(specs,key=lambda x:(x["family"],x["form"])):
 k=s["family"]+"/"+s["form"];x=by[k]
 A("- "+mark(k)+" （"+str(x["node_count"])+" 节点）："+", ".join(mark(n) for n in x["glb_nodes"]))
A("")
A("## 9. 产物、验证范围和约束")
A("")
A("- 主报告："+mark("output/task11/report.md"))
A("- 30 品类总览："+mark("output/task11/catalog_overview.png"))
A("- 每个品类目录："+mark("output/catalog/<family>.png")+"；最终核验 "+mark("output/task11/catalog_results_final.json"))
A("- 七张 EEVEE："+mark("output/task11/eevee/*.png")+"；运行记录 "+mark("output/task11/eevee_results.json"))
A("- 最终 210 条确定性运行："+mark("output/task11/runs_verified.json")+"；70 条摘要及节点："+mark("output/task11/form_results_verified.json"))
A("- 原始失败证据："+", ".join(mark("output/task11/"+x) for x in ["runs.json","form_results.json","runs_singlethread.json","form_results_singlethread.json","runs_serial.json","form_results_serial.json","baseline_before_export_fix.json"]))
A("- 独立 GLB 回导："+mark("output/task11/glb_import_results.json")+"（70 项均成功）。")
A("- 可复现脚本："+", ".join(mark("tools/"+x) for x in ["task11_audit.py","task11_verified.py","task11_one.py","task11_glb_import.py","task11_eevee.py","task11_material_batch.py"]))
A("- 限制：仅验证当前默认参数的三次逐字节确定性，没有全参数组合穷举；没有创建场景、未作 Cycles 或八参考场景正式评分。禁止改动的参考资料及原型保持不动；没有做 Git commit/push。")
A("")
p=OUT/"report.md"
p.write_text("\n".join(out)+"\n",encoding="utf8")
print("REPORT_READY",str(p),"bytes",p.stat().st_size,"lines",len(out))
print("STATS","families",len(families),"forms",len(specs),"self",len(S),"missing",len(missing),"diff_gt1",len(diff),"verify",sum(x["deterministic"] for x in verified),"import",sum(x["ok"] for x in imports),"sheets",len(sheets),"eevee",sum(x["ok"] for x in ev))
