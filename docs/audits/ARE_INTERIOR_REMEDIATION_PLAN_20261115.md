# Interior · ARE 用户价值 P0 修复说明（2026-11-15）

依据 ARE_INTERIOR_AUDIT_20261115.md 与 docs/audits/ARE_INTERIOR_20261115/evidence/task_agent_evidence.md。本轮目标不是提高 ARE 评级，而是让 Agent 对物理可编辑场景的“已完成”声明符合用户明确要求。

## 修复项与不会宣称的能力

1. 明确需求合同：cloud/design_requirements.py 对高置信中文/英文家具与功能要求建立受限的可审查规则，包括沙发、茶几、床、工作桌椅、阅读灯、地毯、餐桌、四人餐椅、独立客餐区域。自动布局与编译后真实对象、实际区域逐项对照。规则没有声称能理解任意开放文本。
2. 卧室工作区：bedroom_work 在 4 × 3m 真实使用已发布 bed、desk、dining_wood chair、lamp、nightstand，布局解算及参数边界校验通过。
3. 双区客餐厅：矩形 multi_use 可基于明确“左客厅、右餐区”要求设置 zone_plan=living_dining。布局引擎生成两个非重叠虚拟功能区，不虚构真实隔墙/门窗/通道。客厅物品在左、餐桌及四张围绕该餐桌的椅子在右，修复旧 dining_chair 错绑到第一件 sofa 的真实布局错误。schema/space.v1.json、cloud/schema/space.v1.json、本地及云端布局副本保持同步。
4. 缺失审核资产不冒充已发布：T3 要求地毯但目前没有对应已发布 rug 时，返回 needs_input、saved=false、unmet_requirements=["地毯"]，不丢掉或虚构用户要求。未测量的通道净宽、开口、物理采光与施工准确性未被验收。
5. 自然语言新增：“为茶桌增加一把木椅”优先解析新增动词后的家具，不把茶桌参照物误当目标；木椅精确选择 chair/dining_wood，不悄悄换 upholstered。工具只支持逐件新增时，对“一次新增多把椅子”返回 needs_input 而不是谎称已完成。实际茶室两次木椅新增经 solver 编译、原六件家具身份和参数位置不变。
6. 缺失开口：没有窗户测量却要求“靠窗”，refine_design 返回 needs_input/window_location_required，不提交、不发明开口。存在真实窗户并不代表任意自然语言移动自动完成。
7. 已有设计读取：get_design/get_scene 根据原始用户需求重新计算 unmet_requirements；当要求的物品被移除时 status=partial。刻意生成空房间仍是 room_shell_only/ready（代表空房画布创建完成，而非家具要求满足）。

## 验收与真实局限

tests/test_are_user_value_regression.py 覆盖茶室、两张木椅局部增加、双区四人用餐、地毯缺失诚实回报、结构化未分区的负面用例、工作卧室和无窗场景。原有 tests/test_agent_first.py、tests/test_anonymous_mcp_protocol.py、tests/test_commercial_reference_editor.py 继续覆盖旧工具语义、材料修改、撤销、商业必需角色与匿名权限。9 个 MCP Tool 名称/输入 Schema/顺序没有改变，115/116 件旧审核 GLB 与发布票据不修改。生产 ChatGPT 真实 Agent 第二轮 T1–T5 将另外核验，不拿单元脚本冒充自主 Agent。

这轮不保证任意复杂分区、未发布的地毯、从图片推算真实门窗、施工级通道宽度，也不替代用户的真实测量、视觉评审与 A/B 测试。下一步由独立 ARE 复审和 Owner 试点共同决定实际产品价值。
