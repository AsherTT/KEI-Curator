# KEICurator 协作约定

## 用户的长期要求

1. 新任务先检查成熟、活跃且有较多 Star 的 GitHub 方案，再决定复用与必要调整。用户指定的技能仓库照其要求安装；Star 不能代替适配、许可与维护检查。
2. 开始前检查错误前提、逻辑跳跃和信息缺失。区分事实、推测和观点，核实数字与结论，主动说明成本、变量和风险。
3. 本项目产物、技能、临时文件、缓存和运行数据全部保存到 `E:\Codex存储`。只有无替代且取得用户允许后才能向 C 盘安装或写入。读取现有运行工具不等于向 C 盘安装。
4. 先理解目标；目标不明确时直接询问。已授权且目标明确的工作继续执行。
5. 使用最小、直接的实现，只添加当前需求所需能力。

## 每次接手

先读 [协作入口](docs/collaboration/README.md)、[当前交接状态](docs/collaboration/CURRENT_STATE.md) 和当前任务指向的 spec；再按 [角色与交接](docs/collaboration/ROLES_AND_WORKFLOW.md) 执行。

架构入口为 [当前平台设计](docs/architecture/KEI_PLATFORM_DESIGN.md)。涉及 harness、Roboflow 或 A 方案可靠性时，同时读取 [本轮复核](docs/decisions/0001-harness-and-platform-boundaries.md)。历史调研不覆盖当前设计。

用户已授权开始分阶段开发。阶段顺序与启动条件见 [七阶段开发路线](docs/development/ROADMAP.md)，当前阶段范围以 CURRENT_STATE 指向的 spec 为准。M2 正式前端实施前按前端简报完成 Huashu 三方向和用户选择；实际采集和部署尚未开始。

## 阶段验收与 Git

小阶段由开发者完成必要测试和自检后继续推进，不要求独立验收报告，也不逐个冻结等待。开发前明确大阶段的用户价值、范围和验收条件；大阶段完成后才冻结交接版本、设为 `awaiting_glm` 并停止进入下一个大阶段。GLM 或 Deepseek 中一位未参与该阶段开发的实际验收者完成全量测试与双轴代码审查，GPT 独立复核通过后，才能继续下一大阶段；不要求两者重复验收。`awaiting_glm` 沿用历史名称，表示等待独立验收，实际承担者写入 CURRENT_STATE。Codex 自检不冒称独立验收。

提交、推送和合并分别按用户授权执行，不因小阶段结束自动操作。提交遵循 [中文约定式提交规范](docs/collaboration/COMMIT_CONVENTION.md)，例如 `feat(后端): 建立运行入口`；标题描述、正文和脚注内容使用中文，保留规范要求的类型及机器可读标记。

本地 `.agents/skills/` 整体忽略，保留本机使用，不加入代码仓库。技能来源与固定提交记录在文档中。

大阶段交接时按 [未提交代码验收](docs/collaboration/ROLES_AND_WORKFLOW.md#未提交代码验收) 固定提交或未提交候选，纳入未跟踪实现。小阶段不要求另建快照和正式交接报告；保留必要自检结果与当前进度即可。

## 角色

- GPT（Codex）：架构设计、代码开发、复杂 bug 修复，以及 GLM/Deepseek 测试和审查报告的最终技术复核。逐条核对需求、实际代码、测试范围与原始证据，按需复现；分别记录采纳、驳回、待验证和延后处理的理由。报告中的通过、缺陷等级与修复建议均不自动采信；以证据为准，不把模型名称或能力排序当作结论依据。
- GLM：大阶段代码的全量测试和报告；在 DSH 通过 `dsh-browser-cdp` 做浏览器测试；使用本地 `code-review` 技能审查大阶段代码。
- Deepseek：可独立接替 GLM 的全量测试、DSH 浏览器测试、双轴代码审查与报告职责；同时是 GPT 的备用开发模型，用户明确切换后才承担开发。自己开发的阶段仍交未参与开发的独立验收角色，不能用开发自检替代验收。

当前架构设计与代码开发继续由 GPT 负责，尚未切换开发模型。GLM 限额时 Deepseek 可接手待验收任务，保持相同验收矩阵和证据要求；报告署名实际执行模型，不改写原 GLM 记录。

角色按实际运行模型或用户明确指定的职责认领。同模型子代理不能冒充 GLM/Deepseek 完成跨模型验收。只在用户调用或授权调度后接棒，文档不会自动启动其它模型。

## Agent skills

技能安装在项目级 `.agents/skills/`，来源、固定提交和使用范围见 [技能安装记录](docs/collaboration/SKILLS.md)。按任务读取对应 `SKILL.md`，不全量加载。

- 前端前置视觉设计：使用 `.agents/skills/huashu-design/SKILL.md`；设计输入见 [前端设计简报](docs/design/FRONTEND_BRIEF.md)。该技能用于原型探索，生产应用按项目工程规范实现。
- 阶段代码审查：使用 `.agents/skills/code-review/SKILL.md`，以交接记录提供的 base/head 和 spec 开始；Standards 与 Spec 分开报告。
- 编写 Agent 协作文档：参考 `.agents/skills/writing-for-agents/SKILL.md`。
- 问题与任务记录：当前以 `docs/collaboration/CURRENT_STATE.md` 及其指向的阶段任务为本地交接依据；GitHub 远端为 `AsherTT/KEI-Curator`。安装技能本身不授权自动创建 Issues、标签、评论或 PR。

后续代码验收必须记录实际测试/审查的提交与工作区状态、执行过程、证据和未覆盖项。环境缺失记录为 blocked，未执行记录为 not run；文档检查不代表业务测试通过。

收到其它角色报告时先区分静态审查与真实测试。`blocked` 需要已确认的阻塞条件和证据；尚未尝试或未核实环境属于 `not run`。GPT 的最终复核不免除大阶段的独立测试门禁，可由 GLM 或 Deepseek 完成。具体过程见角色与交接文档的“GPT 独立复核”。
