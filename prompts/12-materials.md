请通过 OWL LAB 在我的 Windows 电脑上继续 Interior 项目。项目文件夹：C:\Users\i95i\mcp-workspace\interior\

这一步是 task12：修材质（路线图 B1 的返工）。**这个任务和 task13、task14 同时进行，先读 `prompts\parallel-rules.md`，严格遵守里面的文件归属和输出规则。**

## 先阅读

- README.md、docs\ARCHITECTURE.md、docs\ROADMAP.md、docs\STRUCTURE.md、docs\LESSONS.md
- reference\benchmark\visual_standard.md（重点：B 节颜色、C 节材质规范、第 08 张材质门槛）和 reference\benchmark\ref_08.png
- prompts\parallel-rules.md
- output\task11\report.md（第 3、5 节列出的材质问题）和 output\task11\eevee\ 下的 7 张图
- 代码：interior_engine\materials\pbr.py、interior_engine\render\studio.py、tools\task11_eevee.py

## 背景

task11 用 EEVEE 复核发现：玻璃（tableware/glass、lamp/pendant_globe、vase）是深灰色、不透明、有噪点；镜子（mirror）近乎全黑；木纹（table/round、bed 床头）像规律的斑马条纹；亚麻和沙发织物缺少细尺度的经纬结构。其中一部分原因是影棚背景是纯色的，玻璃透不出东西，镜子也没有东西可以反射。

## 要做的事

一、材质测试台 `tools\material_lab.py`
- 做一个固定的 EEVEE 测试场景：有墙角、有地板，背景里放一些有颜色、有纹理的物体（例如条纹板、彩色方块），让玻璃能透出后面的东西，镜子能反射出东西。灯光用一盏有方向的主光加柔和的环境光。
- 测试台的场景、机位、灯光都写在代码里，同样的输入，渲染结果一致。
- 输出到 `output\task12\`。

二、修材质（只改 `pbr.py`，需要时可改 `studio.py` 的 EEVEE 设置）
- 透明玻璃：要能看透、有折射和杯口高光（visual_standard C 节：IOR 1.45–1.52，roughness 0–0.08）。检查 EEVEE 的透明设置（材质的混合模式、光线追踪 / 屏幕空间折射、渲染设置）。
- 镜面：在测试台里能清楚反射出背景物体。
- 浅橡木、胡桃木：纹理沿板长方向连续，有细孔，不要有规律重复的条纹（木纹尺度 5–30 mm）。
- 亚麻、沙发织物：能看出经纬编织（纱线 0.3–1.0 mm），不能用大幅噪声假装布纹。
- 拉丝黄铜、陶瓷、哑光墙漆：在测试台里检查，不合格的也修。
- 不改已有材质的名字，不删已有材质，保证已有品类都能正常生成。

三、验证
- 复刻第 08 张参考图的思路：在测试台里放一组近景（木桌面、亚麻布、陶瓷杯、玻璃杯、黄铜灯座），出一张图 `output\task12\material_closeup.png`，检查五种材质能不能清楚区分。
- 用测试台重新渲染 task11 的 7 个形态（sofa/L_corner、bed/platform、lamp/pendant_globe、plant/floor_pot、tableware/glass、table/round、mirror/round_wall），和 `output\task11\eevee\` 的旧图并排对比。
- 改了 pbr.py 以后，30 个品类每个取默认形态，用 `item_cli.py --dest output\task12\items` 生成，确认都能生成；再选 5 个形态做 3 次确定性测试。

四、汇报 `output\task12\report.md`
- 每种材质改了什么，修改前后的对比图路径；
- 按 visual_standard C 节逐项自评（1–5 分，满分 5 分），写清楚哪些还不够好；
- 回归和确定性结果；
- 需要合并的改动；下一步建议（例如光线预设 B2）。

完成后告诉我 report.md 和 material_closeup.png 的路径。如实汇报，做不到就写做不到。
