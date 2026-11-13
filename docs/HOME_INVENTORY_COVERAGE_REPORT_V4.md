# Interior 全家居参数系统：全域名称盘点 v4

**结论（2026-11-12）：已完成第一轮跨全部住宅空间的逐名清单整理；不是全球所有未来物品的数学穷举，也不再设置固定 Family 数量目标。**

## 当前真实规模

| 统计层级 | 已核实数量 | 含义 |
|---|---:|---|
| Category | 30 | 原有 24，新增工具、个人护理、衣物鞋包、出行运动、食物和住宅管线设备 6 类 |
| 物品覆盖组 | 64 | 原有 44 个来源领域，新增 20 个专业领域；不是强制重复的 API Group 层 |
| Family 名称候选 | **2,973** | 原有 500 个 + 新增去重候选 2,473 个；均有英文 ID、中文名称、类别与参数域 |
| 新增候选原始记录 | 2,543 | 来自 8 份按行业/场景编制的逐名源表 |
| 排除的重名/归并 | **70** | 已有 Form 同名 58、确认同义/组合 11、重复 ID 1 |
| 尚待语义复核的名称关系 | **413** | 根据名称结构发现潜在 Form/Familiy 重叠；只是审查线索，不能直接当重复删除 |
| 设计级参数语义 | **206** | 原有 173 + 新增领域 33 个；全部 64 个组都有已列名的参数域 |
| 原有 Form | 1,208 | 仅旧的 500 Family 已完成 Form 候选枚举，88 个已有 Blender Registry |
| 新 Family 待枚举 Form | **2,473** | 尚未定义各自应有多少独立结构 Form，因此**最终独立模型数量未知** |

**关于“500”**：原数是先前人工/AI 设计与整理的规模，被代码和验收测试当成固定基线；它不是从全市场分类标准完整扫描获得的自然精确数量。新枚举也没有固定的 3,000 或其他凑整目标。清单会继续随着真实缺漏增加或随着概念合并而减少。

**关于“模型总数”**：1,208 是旧范围已列出的 Form。如果 2,473 个新名称未来经语义审查全部仍为独立 Family，且每个恰有一个新 Form，条件性计算量为 **3,681 个 Form**；但这**不是可靠的全量下限或最终排产数量**，因为有些新名称会被认定为现有 Form，也有些 Family 需要多个 Form。

## 文件与职责

| 路径 | 内容 | 下一环节 |
|---|---|---|
| `catalog/home_inventory_open_world.v4.json` | **2,973 个 Family 候选的全量机器目录**：唯一 ID、中文名、Category、Subcategory、来源组、参数键、原有 Form 或待枚举标记 | Family/形态审查 |
| `docs/HOME_INVENTORY_FULL_NAMES_V4.md` | **2,973 个名称全部逐个列出**，按 30 个 Category、64 个组展示 | 用户阅读、查漏 |
| `catalog/home_inventory_name_collisions.v4.json` | 70 条已归并/隔离，413 条需要复核的近名关联 | ChatGPT 分类复审 |
| `catalog/home_parameter_domains_open_world.v4.json` | 64 个参数域、33 个新增可重用语义及原 173 个的继承范围 | 参数语义复审 |
| `catalog/coverage_expansion/part01.json` … `part08.json` | 2,543 条新候选的逐名原始来源、中文标签和源领域 | 版本化补录 |
| `tools/production/build_full_home_name_inventory.py` | 从 500 旧基线+8 份源表生成全部结果，不设数目上限，保留同义词决策，校验每个参数名与分组 | S0 目录编译 |
| `tests/test_open_world_home_inventory.py` | 检查唯一性、溯源、参数映射、重复归并、来源 SHA、不可凭空制造 Form | CI |

## 具体完整性标准与下一步

完成的部分：全覆盖组的**名称枚举第一轮**、中英名称、层级归属、继承参数名字与类型/单位、已知等价类排除、每项可追溯源文件、源 SHA、机器可复算数量。

尚未完成、不能假称完成：413 个潜在跨族 Form/Family 关系的逐条语义裁决；对新 2,473 个 Family 逐项确定完整 Form 结构，才能算真实独立模型总数；根据实物和功能证据对 206 个全局语义及专业规则深入验收。ISO/ETIM/GS1 所有标准条目和世界所有商品 SKU 没有被逐条导入；这套目录是**开放世界的家居模型覆盖清单**，不是关闭增量的绝对百科。

CURRENT 2026-11-13: Stage-1 source of truth is catalog/execution_worklist.v1.json (500 target Families), generated against the 2,973-Family inventory. Retired older S1/S2 queues are NOT production inputs.

**覆盖参考（仅用于检查漏类，不是逐行商品证明）：** <https://www.ikea.com/ch/en/cat/products-products/>；<https://www.homedepot.com/>；<https://www.etim-international.com/classification/model-information/>；<https://www.gs1.ch/en/barcodes-standards/gs1-standards/share/global-product-classification-gpc>。
