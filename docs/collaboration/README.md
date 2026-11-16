# 跨 Agent 协作入口

三个角色共用一个 GitHub 仓库和可追踪的交接记录，不依赖共享聊天记忆。用户切换模型后，新角色先读当前状态，再领取下一项工作。

当前 GPT 继续负责架构与开发；GLM 或 Deepseek 可承担独立测试/审查，Deepseek 也是备用开发模型。接替规则和实际报告命名以角色文档为准。

| 需要了解的内容 | 入口 |
|---|---|
| 本阶段做到哪里、下一步由谁做 | [当前状态](current-state.md) |
| 实际完成、未实现能力与下一步 | [整体开发进度](../development/progress.md) |
| 本次会话摘要与续接注意事项 | 见[当前状态的下个会话入口](current-state.md#下个会话入口) |
| 七个大阶段的范围、顺序和完成条件 | [开发路线](../development/roadmap.md) |
| 完整平台有哪些模块、哪些页面已经实现 | [平台功能地图](../development/feature-map.md) |
| GPT、GLM、Deepseek 的职责和交接规则 | [角色与交接](roles-and-workflow.md) |
| 新模块、关键流程与工作区重构先过原型 | [原型先行流程](../design/prototype-first-workflow.md) |
| 中文提交格式、粒度及授权 | [提交规范](commit-convention.md) |
| 文档分类、命名、索引及归档 | [文档管理约定](documentation-guide.md) |
| 技能来源、固定版本和 DSH 加载边界 | [技能记录](skill-sources.md) |
| Codex 子代理默认 High 与项目作用域 | [子代理设置](codex-subagents.md) |
| 开发交接记录 | [交接模板](templates/handoff.md) |
| 会话交接归档 | [2026-11-14 前端 demo 与角色接替](handoff/2026-11-14-frontend-demo-and-role-switch.md) |
| 全量测试与浏览器测试报告 | [测试模板](templates/test-report.md) |
| Standards / Spec 双轴审查报告 | [审查模板](templates/code-review.md) |
| 历次阶段 Spec、交接和报告 | [阶段索引](../development/stages/README.md) |

执行一个阶段时，将对应模板复制到 `docs/development/stages/<阶段ID>/`，按实际进度填写；阶段路径使用小写连字符，只有真实记录产生时才创建目录并登记到阶段索引。报告指向经过脱敏的证据，截图、日志、下载和缓存保存在 E 盘。大文件及含敏感信息的证据放仓库外，报告保留受控位置和哈希。

每个小阶段自检后保留未提交代码并停下，交 GLM 实际完成约定测试链路，经 GPT 核对报告和证据通过后才继续；大阶段仍须正式全量测试与双轴审查。门禁及替代验收者规则见[角色与交接](roles-and-workflow.md#大阶段与小阶段)。文档不会自行调用模型、安装 DSH 插件、发送消息或运行测试，不虚构任何 GLM/Deepseek 结果。
