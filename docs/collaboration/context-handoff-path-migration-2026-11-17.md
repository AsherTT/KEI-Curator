# context-handoff 目录迁移

日期：2026-11-17。执行：GPT Codex。用户要求将最新通用技能整体迁入 `.agents/skills/`，并删除 `kei-handoff`。目录迁移自检完成，状态 `awaiting_glm`；独立验收 `not run`。不改变 H2 或产品阶段门禁。

## 结果与范围

- [context-handoff](../../.agents/skills/context-handoff/SKILL.md) 的六个文件已从 `.agent/skills/context-handoff/` 整体迁入 `.agents/skills/context-handoff/` 实体目录；旧源目录已不存在，目标不是 Junction。
- `kei-handoff` 已移出 `.agents/skills/`。自动审批拒绝直接删除，返回 `blocked by policy`；采用可恢复的移出方式，包与旧链接归档到 E 盘项目 `.tmp/context-handoff-path-migration-20261117/`，不再位于技能发现目录。
- [项目薄入口](../../scripts/handoff/runtime.py)、测试入口、项目配置、AGENTS 与接入文档统一使用新路径。原项目授权、角色与门禁补充移至[宿主交接说明](handoff-automation.md)。
- 通用包仅三处文件需要内容调整：运行器默认技能路径、跨项目测试安装路径、接入说明。其余三个文件（含 SKILL.md 与 openai.yaml）和迁移前逐字节一致；六个相对文件名全部保留。
- `.codex/hooks.json` 与迁移前逐字节一致。原 `.tmp/kei-handoff/` 账本继续使用，五个既有条目均保留；检查时三个摘要未变，两个活跃会话的监测数据由宿主 hook 正常更新。没有重置交接链或更改历史候选哈希。

## 自检与边界

| 检查 | 结果 |
|---|---|
| 旧项目测试入口 | 24 项通过 |
| 两个隔离项目的复制与真实 CLI 流程 | 1 项通过，含中文与空格路径 |
| skill-creator quick_validate | `Skill is valid!` |
| 原 Windows SessionStart 命令 | 退出码 0，输出新技能路径，无已移除技能引用 |
| 协作状态检查 | `passed revision=4` |
| 真实宿主技能列表热刷新、完整自动续接 | `not run` |

备份、前后六文件 SHA-256、账本检查与自检日志均在项目 `.tmp/context-handoff-path-migration-20261117/`。原[通用化交接](context-handoff-generalization-2026-11-17.md)是迁移前的固定证据，原路径与哈希保留；当前复验需同时读取本迁移记录。没有提交、推送、连接数据库或创建后继会话。
