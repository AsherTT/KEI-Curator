# KEICurator 协作约定

## 长期要求

1. 新任务先查成熟、活跃且有较多 Star 的 GitHub 方案，核实适配、许可与维护后决定复用；用户指定的技能仓库按要求安装。
2. 开始前检查错误前提、逻辑跳跃和信息缺失；区分事实、推测与观点，核实数字和结论，说明遗漏的成本、变量及风险。目标不明确时直接询问，目标明确且已授权则继续执行。
3. 项目产物、技能、临时文件、缓存和运行数据全部保存到 `E:/Codex存储`。只有无替代且获得用户允许后才能向 C 盘安装或写入；读取已有工具可用。
4. 使用最小、直接的实现，只添加当前需求所需能力。

## 接手顺序

1. 运行 `scripts/collaboration.ps1 context`，读[协作入口](docs/collaboration/README.md)和[当前状态](docs/collaboration/current-state.md)，找到当前产品候选、实际角色、门禁与本次任务。按状态指向读取 spec 和固定交接；命令失败按[状态操作说明](docs/collaboration/state-workflow.md)诊断。
2. 读[角色与交接](docs/collaboration/roles-and-workflow.md)，核对分支、HEAD、含未跟踪文件的差异；保留既有改动。主工作区保持 `codex/m3-processing`，demo 实验工作树单独维护，不切换、合并或改写它。
3. 按任务读取下表材料；固定本次范围与完成条件后执行。维护任务领取当前状态指向的交接，不从历史阶段推断下一步。

## 验收与操作边界

- 每个小阶段自检后保留未提交改动，设为 `awaiting_glm` 并停下；GLM 实测及 GPT 报告复核通过后才进入下一步。替代 GLM 须用户明确指定，参与本步开发者不能占独立验收栏；同模型子代理不能代替跨模型验收。完整流程以[角色规则](docs/collaboration/roles-and-workflow.md#大阶段与小阶段)为唯一规范。
- GPT 核对已有报告和必要证据；除非用户明确要求，不运行 code-review 技能或派子代理重复双轴审查。记录实际执行者；未执行为 `not run`，确认阻塞后才记 `blocked`。
- 提交、推送、合并、部署分别按用户授权，验收通过不自动授权；提交按[中文规范](docs/collaboration/commit-convention.md)拆成逻辑完整、可回退的单元。
- 数据库复验先读当前固定交接；保留 `55432`，测试仅用经核实的 `55433/kei_curator_test`。通用测试入口尚待修复期间，不直接执行 `scripts/backend.ps1 check`。
- `.agents/skills/` 整体忽略，仅本机使用。文档变动按[文档约定](docs/collaboration/documentation-guide.md)同步索引和引用，保留原始报告、候选及证据。

## 按需读取

| 任务触发 | 必读入口 |
|---|---|
| 产品范围、架构或阶段设计 | [产品事实](PRODUCT.md)、[平台设计](docs/architecture/platform-design.md)、[开发路线](docs/development/roadmap.md)；harness/Roboflow 另读[边界决策](docs/decisions/0001-harness-and-platform-boundaries.md) |
| 新模块、关键流程或主要工作区重构 | [原型先行](docs/design/prototype-first-workflow.md)、[前端简报](docs/design/frontend-brief.md)；沿用已批准方向，批准范围内细节与修复直接推进 |
| 前端实施 | `.agents/skills/shadcn/SKILL.md`；视觉沿用[8898 Home/Portal 与 graphite 批准](docs/design/direction-approved.md#首页与portal一比一还原银墨灰2026-11-14)，旧稿仅供历史参考 |
| Agent 协作文档 | `.agents/skills/writing-for-agents/SKILL.md` |
| 测试或验收任务 | 先按[浏览器验收规则](docs/collaboration/roles-and-workflow.md#glm--deepseek-的-dsh-浏览器测试)判断适用性；满足触发条件须实际调用指定浏览器插件并检查视觉与交互，记录证据 |
| 用户授权的子代理调度 | [子代理设置](docs/collaboration/codex-subagents.md)，使用当前主会话模型、推理默认 High；不改变独立验收规则 |
| 技能来源与版本 | [技能记录](docs/collaboration/skill-sources.md)；安装技能不授权创建 Issues、评论或 PR |
| 收到 `KEI_HANDOFF_REQUIRED` 宿主信号，或用户要求跨会话交接 | 读取[context-handoff 技能](.agents/skills/context-handoff/SKILL.md)与[宿主交接说明](docs/collaboration/handoff-automation.md)；普通接手仍按上方顺序；工具开发自检不代表宿主已审核或自动续接已验收 |

阶段叙事与已结束的角色切换见[H1 前归档](docs/archive/project-hardening-2026-11-17/agents-before-h1.md)，不作为现行状态。
