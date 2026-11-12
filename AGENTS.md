# KEICurator 协作约定

## 用户的长期要求

1. 新任务先检查成熟、活跃且有较多 Star 的 GitHub 方案，再决定复用与必要调整。用户指定的技能仓库照其要求安装；Star 不能代替适配、许可与维护检查。
2. 开始前检查错误前提、逻辑跳跃和信息缺失。区分事实、推测和观点，核实数字与结论，主动说明成本、变量和风险。
3. 本项目产物、技能、临时文件、缓存和运行数据全部保存到 `E:\Codex存储`。只有无替代且取得用户允许后才能向 C 盘安装或写入。读取现有运行工具不等于向 C 盘安装。
4. 先理解目标；目标不明确时直接询问。已授权且目标明确的工作继续执行。
5. 使用最小、直接的实现，只添加当前需求所需能力。

## 每次接手

先读 [协作入口](docs/collaboration/README.md)、[当前交接状态](docs/collaboration/current-state.md) 和当前任务指向的 spec；再按 [角色与交接](docs/collaboration/roles-and-workflow.md) 执行。

架构入口为 [当前平台设计](docs/architecture/platform-design.md)。涉及 harness、Roboflow 或 A 方案可靠性时，同时读取 [本轮复核](docs/decisions/0001-harness-and-platform-boundaries.md)。历史调研不覆盖当前设计。

用户已授权开始分阶段开发。阶段顺序与启动条件见 [七阶段开发路线](docs/development/roadmap.md)，当前阶段范围以 current-state.md 指向的 spec 为准。M1、M2已验收；当前shadcn Portal布局已批准定版，可据此开发，模块范围已定；首页与Portal已获正式开发批准，M3-UI candidate-02已完成DS复测与GPT最终报告复核；多模态加工尚未启动。旧设计退出视觉依据。产品事实先读[PRODUCT.md](PRODUCT.md)，批准范围与当前设计入口见[前端简报](docs/design/frontend-brief.md)；实际采集和部署尚未开始。

## 阶段验收与 Git

按用户2026-11-13最新要求，每个小阶段完成必要测试和自检后，保留未提交代码，设为 `awaiting_glm` 并停下；GLM 实际跑完约定测试链路、通过且经 GPT 核对报告和证据后，才能开发下一小阶段。失败项先在当前小阶段修复并交 GLM 复测。小阶段以 Spec 中的步骤为界（如 M3.1），不按每次文件修改切分；替换 GLM 须用户明确指定。

开发前明确大阶段的用户价值、范围和验收条件。大阶段完成后仍须冻结交接版本，由 GLM 或用户指定、未参与开发的 Deepseek 完成全量测试与双轴代码审查，GPT 独立复核通过后才能进入下一大阶段。小阶段测试不替代大阶段验收。实际承担者写入 current-state.md，Codex 自检不冒称独立验收；细则见[角色与交接](docs/collaboration/roles-and-workflow.md#大阶段与小阶段)。

提交以逻辑完整、可审查、可独立回退的改动为单位，不默认每个大阶段只提交一次。小阶段GLM测试及GPT报告复核通过后，获得提交授权即可按逻辑拆成一条或多条提交，无需等大阶段结束；提交、推送和合并分别按用户授权执行。提交遵循[中文提交规范](docs/collaboration/commit-convention.md)，例如 `feat(后端): 建立运行入口`；标题描述、正文和脚注说明使用中文，保留feat/fix等标准类型及机器可读标记。

本地 `.agents/skills/` 整体忽略，保留本机使用，不加入代码仓库。技能来源与固定提交记录在文档中。

文档从[总索引](docs/README.md)进入，新增、移动、归档或更名时遵循[文档管理约定](docs/collaboration/documentation-guide.md)：按用途分类，普通路径使用小写连字符，正文使用中文；同步索引与引用，保留原始证据。阶段记录统一保存到 `docs/development/stages/<阶段ID>/`。

阶段交接按 [未提交代码验收](docs/collaboration/roles-and-workflow.md#未提交代码验收) 固定待测范围，纳入未跟踪实现。小阶段记录范围、文件哈希、自检及 GLM 实测证据即可，按需建立快照；大阶段保留完整候选和正式测试/审查报告。

## 角色

- GPT（Codex）：架构设计、代码开发、复杂 bug 修复，以及 GLM/Deepseek 测试和审查报告的最终技术复核。每个小阶段自检后停下交 GLM，不自动提交或推送；测试与复核通过后再继续。逐条核对需求、实际代码、测试范围与原始证据，按需复现；分别记录采纳、驳回、待验证和延后处理的理由。报告中的通过、缺陷等级与修复建议均不自动采信；以证据为准，不把模型名称或能力排序当作结论依据。
- GLM：每个小阶段实际执行约定测试链路并记录证据；大阶段执行全量测试和报告，在 DSH 通过 `dsh-browser-cdp` 做浏览器测试，使用本地 `code-review` 技能审查大阶段代码。
- Deepseek：可独立接替 GLM 的全量测试、DSH 浏览器测试、双轴代码审查与报告职责；同时是 GPT 的备用开发模型，用户明确切换后才承担开发。自己开发的阶段仍交未参与开发的独立验收角色，不能用开发自检替代验收。

当前架构设计与代码开发由 GPT 负责。M3-UI曾因GPT额度中断，由用户明确启用Deepseek备用开发完成剩余实现与自测，现已交回GPT复核；此历史例外不把开发自测自动改名为独立验收。GLM 限额时 Deepseek 可接手待验收任务，保持相同验收矩阵和证据要求；报告署名实际执行模型，不改写原 GLM 记录。

角色按实际运行模型或用户明确指定的职责认领。同模型子代理不能冒充 GLM/Deepseek 完成跨模型验收。只在用户调用或授权调度后接棒，文档不会自动启动其它模型。

## Agent skills

技能安装在项目级 `.agents/skills/`，来源、固定提交和使用范围见 [技能安装记录](docs/collaboration/skill-sources.md)。按任务读取对应 `SKILL.md`，不全量加载。

- 前端重设计：用户已选择shadcn/ui布局与控件作为主要参考，使用 `.agents/skills/shadcn/SKILL.md` 查组件、文档及工程接入；设计输入见[前端简报](docs/design/frontend-brief.md)。已有视觉偏好继续有效，不再随机重选风格；Impeccable、Pro Max、Huashu及旧稿保留历史和按需参考。原型确认前不覆盖生产前端。
- 阶段代码审查：由 GLM／Deepseek 使用 `.agents/skills/code-review/SKILL.md`，以交接记录提供的 base/head 和 spec 开始；Standards 与 Spec 分开报告。为节省 token，GPT 不运行该技能，也不另派子代理重复双轴审查，除非用户明确要求；GPT 仅核对已有报告和必要证据，有疑点才针对性复验。
- 编写 Agent 协作文档：参考 `.agents/skills/writing-for-agents/SKILL.md`。
- 问题与任务记录：当前以 `docs/collaboration/current-state.md` 及其指向的阶段任务为本地交接依据；GitHub 远端为 `AsherTT/KEI-Curator`。安装技能本身不授权自动创建 Issues、标签、评论或 PR。

后续代码验收必须记录实际测试/审查的提交与工作区状态、执行过程、证据和未覆盖项。环境缺失记录为 blocked，未执行记录为 not run；文档检查不代表业务测试通过。

收到其它角色报告时先区分静态审查与真实测试。`blocked` 需要已确认的阻塞条件和证据；尚未尝试或未核实环境属于 `not run`。GPT 的最终复核不免除大阶段的独立测试门禁，可由 GLM 或 Deepseek 完成。具体过程见角色与交接文档的“GPT 独立复核”。
