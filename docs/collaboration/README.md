# 跨 Agent 协作入口

三个角色共用一个 GitHub 仓库和可追踪的交接记录，不依赖共享聊天记忆。用户切换模型后，新角色先读当前状态，再领取下一项工作。

当前 GPT 继续负责架构与开发；GLM 或 Deepseek 可承担独立测试/审查，Deepseek 也是备用开发模型。接替规则和实际报告命名以角色文档为准。

| 需要了解的内容 | 入口 |
|---|---|
| 本阶段做到哪里、下一步由谁做 | [CURRENT_STATE.md](CURRENT_STATE.md) |
| 七个大阶段的范围、顺序和完成条件 | [开发路线](../development/ROADMAP.md) |
| GPT、GLM、Deepseek 的职责和交接规则 | [ROLES_AND_WORKFLOW.md](ROLES_AND_WORKFLOW.md) |
| 中文提交信息格式 | [COMMIT_CONVENTION.md](COMMIT_CONVENTION.md) |
| 两个技能包的位置、来源和 DSH 加载边界 | [SKILLS.md](SKILLS.md) |
| 开发交接记录 | [templates/HANDOFF.md](templates/HANDOFF.md) |
| 全量测试与浏览器测试报告 | [templates/TEST_REPORT.md](templates/TEST_REPORT.md) |
| Standards / Spec 双轴审查报告 | [templates/CODE_REVIEW.md](templates/CODE_REVIEW.md) |

执行一个阶段时，将对应模板复制到本目录下的 `records/<阶段ID>/`，按实际进度填写；只有真实记录产生时才创建阶段目录。报告指向经过脱敏的证据，截图、日志、下载和缓存保存在 E 盘。大文件及含敏感信息的证据放仓库外，报告保留受控位置和哈希。

小阶段自检后直接继续；只有大阶段完成才建立正式测试/审查交接。文档不会自行调用模型、安装 DSH 插件、发送消息或运行测试，不虚构任何 GLM/Deepseek 结果。
