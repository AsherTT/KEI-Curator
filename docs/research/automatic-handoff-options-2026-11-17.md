# 接近上下文上限时自动交接：开源候选与 Codex 能力核查

日期：2026-11-17。执行者：GPT（Codex）调研子代理。范围：现有 handoff 技能、GitHub 官方仓库和实现、Codex 官方接口。未安装候选、修改配置、创建接棒会话或执行业务验收；本记录不验证同期开发中的本地自动交接实现。

## 结论

**没有核实到同时满足“热门、持续维护、原生 Codex 桌面版、Windows、阈值触发、自动新建指定模型会话并继续”的现成完整方案。** 有成熟组件与部分适配，值得复用；不能因项目介绍写着 handoff 就认为上述链路全部具备。

本项目建议复用 Codex 原生生命周期和会话创建能力，保留一个范围很小的项目适配层：检测本线程上下文 → 保存经校验交接包 → 创建全新 `gpt-6.1-sol` 任务 → 新任务读包核对 → 旧任务停止继续写代码。这一建议是基于官方接口与现有项目边界的工程判断，必须经过本机真实生命周期验证。[Codex Hooks](https://learn.chatgpt.com/docs/hooks)、[App Server](https://learn.chatgpt.com/docs/app-server)

GSD 的活跃官方后继项目值得参考，但不适合为了这一项需求整体安装：其当前 Codex 适配**明确不支持上下文警告**，而完整流程引入阶段、子代理、规划状态和提交行为，超出本仓库所需的小型交接功能。[GSD Core Codex 安装说明](https://github.com/open-gsd/gsd-core/blob/next/docs/how-to/install-on-your-runtime.md)、[pause-work 实现](https://github.com/open-gsd/gsd-core/blob/next/gsd-core/workflows/pause-work.md)

## 调研方法与维护快照

2026-11-17 通过 GitHub REST API 读取 `stargazers_count`、`pushed_at`、`archived`、`fork`、`license.spdx_id`，并阅读官方 README、具体 hook 和工作流源码。下表时间均为 UTC。Star 是社区规模信号；最近推送不等于发布稳定性、Windows 测试或能力验收。本轮未逐项冻结最新 release，分支文件链接代表调研时内容。

| 仓库 / 元数据来源 | Star | 最近推送 UTC | 归档 / fork | 许可证 |
|---|---:|---|---|---|
| [gsd-build/get-shit-done](https://github.com/gsd-build/get-shit-done) / [API](https://api.github.com/repos/gsd-build/get-shit-done) | 64,129 | 2026-05-31 17:46:54 | 已归档 / 否 | MIT |
| [open-gsd/gsd-core](https://github.com/open-gsd/gsd-core) / [API](https://api.github.com/repos/open-gsd/gsd-core) | 11,632 | 2026-11-17 07:22:43 | 否 / 否 | MIT |
| [gsd-build/gsd-2](https://github.com/gsd-build/gsd-2) / [API](https://api.github.com/repos/gsd-build/gsd-2) | 7,734 | 2026-05-22 23:08:59 | 已归档 / 否 | MIT |
| [parcadei/Continuous-Claude-v3](https://github.com/parcadei/Continuous-Claude-v3) / [API](https://api.github.com/repos/parcadei/Continuous-Claude-v3) | 3,952 | 2026-11-16 11:51:13 | 否 / 否 | MIT |
| [openai/codex](https://github.com/openai/codex) / [API](https://api.github.com/repos/openai/codex) | 135,615 | 2026-11-17 08:09:26 | 否 / 否 | Apache-2.0 |
| [alexknowshtml/claude-auto-handoff](https://github.com/alexknowshtml/claude-auto-handoff) / [API](https://api.github.com/repos/alexknowshtml/claude-auto-handoff) | 125 | 2026-10-04 20:55:07 | 否 / 否 | MIT |
| [Sunwaycoser/codex-context-handoff](https://github.com/Sunwaycoser/codex-context-handoff) / [API](https://api.github.com/repos/Sunwaycoser/codex-context-handoff) | 5 | 2026-11-02 03:35:15 | 否 / 否 | MIT |
| [timyeou1234/context-handoff](https://github.com/timyeou1234/context-handoff) / [API](https://api.github.com/repos/timyeou1234/context-handoff) | 2 | 2026-10-15 13:15:44 | 否 / 否 | MIT |
| [impawangupta/claude-auto-handoff](https://github.com/impawangupta/claude-auto-handoff) / [API](https://api.github.com/repos/impawangupta/claude-auto-handoff) | 0 | 2026-05-15 15:21:29 | 否 / 否 | MIT |

旧 GSD README 已明确宣布迁往 `open-gsd/gsd-core`，因此后继仓库的身份不只来自相似名称。本轮搜索还出现 `TheRocketCodeMX/gsd-core`：API 返回 0 Star、`fork=false`，但描述自称 fork；不能只根据 GitHub fork 标记认定它是上游。这里采用旧官方仓库提供的迁移指向。[旧主仓迁移声明](https://github.com/gsd-build/get-shit-done)、[旁支元数据](https://api.github.com/repos/TheRocketCodeMX/gsd-core)

## 本地两个技能实际做什么

已读取 [handoff](../../.agents/skills/handoff/SKILL.md) 与 [claude-handoff](../../.agents/skills/claude-handoff/SKILL.md)。以下是所读版本事实，后续编辑应重新核对。

| 本地技能 | 已有能力 | 缺口或不适配 |
|---|---|---|
| handoff | 把当前对话总结为交接文档，引用已有产物，删除敏感信息，推荐下一会话技能 | 没有上下文指标采集、阈值触发器、Codex 新线程创建或接棒核验；`disable-model-invocation: true` 也不是自动监视器 |
| claude-handoff | 编写摘要后运行 `claude --bg --name ...`，目标是 Claude 后台代理 | 不是 Codex 任务；没有选择 `gpt-6.1-sol`、阈值监测、目标确认或旧会话停止协议；示例是 Bash 语法，不是可直接粘贴的 PowerShell 流程 |

两个技能均要求使用操作系统临时目录；这与本仓库“全部产物在 E 盘”规则存在冲突。应按项目用户要求将交接产物放入明确的 E 盘目录，不能因为 skill 写了 `%TEMP%` 就向 C 盘写。它们作为摘要模板可以参考，但不宜直接当作用户要求的自动交接实现。

## GSD Core：成熟但未覆盖本需求的关键缺口

**已核实的能力：** GSD Core 主线为 `next`。它提供多运行时安装转换、fresh-context 子代理，以及 `pause-work`/`resume-work`。pause 工作流生成机器可读 `.planning/HANDOFF.json` 和人可读 `.continue-here.md`，记录未完成工作及实测的 Git 未提交状态；resume 恢复状态并选择下一动作。[项目说明](https://github.com/open-gsd/gsd-core)、[pause 实现](https://github.com/open-gsd/gsd-core/blob/next/gsd-core/workflows/pause-work.md)、[resume 命令](https://github.com/open-gsd/gsd-core/blob/next/commands/gsd/resume-work.md)

**关键限制：** 当前官方 Codex 安装说明仅登记用于检查更新的 `SessionStart` hook；上下文警告标为不支持。原因是 context monitor 读取的桥接文件由 Claude 的 statusline 写入，而 Codex 没有对应写入器。旧版本把 monitor 挂到 Codex 多个事件上实际不会产生警告，当前安装器会移除这些无效注册。[Codex 适配说明](https://github.com/open-gsd/gsd-core/blob/next/docs/how-to/install-on-your-runtime.md)

Claude 等支持该监控的宿主默认在剩余 35%/25% 时提示，当前文档的分母是距自动压缩点的空间，而非简单的模型窗口。提示是 advisory，缺失/失效指标会降级；这不能外推为 Codex 有相同检测能力，也不能与“已用 70% 模型窗口”直接等价。[上下文监控说明](https://github.com/open-gsd/gsd-core/blob/next/docs/context-monitor.md)、[监控源码](https://github.com/open-gsd/gsd-core/blob/next/hooks/gsd-context-monitor.js)

Windows 有具体适配：Codex update hook 使用 `commandWindows` 指向 `.cmd` shim，运行时查找 Node；文档要求 Codex CLI 最低 0.130.0，稳定 hook schema 0.137.0+。这些是上游支持声明及代码设计，不是本机已通过测试。[官方安装说明](https://github.com/open-gsd/gsd-core/blob/next/docs/how-to/install-on-your-runtime.md)

**不整体安装的理由：** 它解决完整开发流程，fresh-context 子代理不等于新的顶层 Codex 桌面任务。pause 流程还包含提交交接文件的步骤，与本仓库分别授权提交及阶段停止要求需要重新整合。只取交接字段与恢复核验思路更贴合最小实现原则；否则需要维护 `.planning` 与现有 `current-state` 两套状态的权威边界。[pause 提交步骤](https://github.com/open-gsd/gsd-core/blob/next/gsd-core/workflows/pause-work.md)、[本仓角色门禁](../collaboration/roles-and-workflow.md)

## Continuous Claude：有真实 hooks，但偏向 Claude Code

本轮直接读取三个实现文件，而不只依赖 README：

- [auto-handoff-stop.py](https://github.com/parcadei/Continuous-Claude-v3/blob/main/.claude/hooks/auto-handoff-stop.py)：从 statusline 写入的临时文件取得百分比，在 85% 以上返回阻止正常结束并要求 `/create_handoff`；读不到指标则不阻止。它不是检测到阈值后直接创建新的 Codex 会话。
- [pre-compact-continuity.ts](https://github.com/parcadei/Continuous-Claude-v3/blob/main/.claude/hooks/src/pre-compact-continuity.ts)：自动压缩前，在已有 ledger 等前置条件下解析 transcript 并写 YAML 交接；仍允许宿主继续压缩。手动压缩路径主要提醒更新 ledger。
- [session-start-continuity.ts](https://github.com/parcadei/Continuous-Claude-v3/blob/main/.claude/hooks/src/session-start-continuity.ts)：启动时查找交接材料；fresh startup 提示执行 `/resume_handoff`，clear/compact 分支可注入交接内容。没有从这些实现核实到原生 Codex 新线程自动创建。

README 提供 Windows PowerShell 安装说明，但核心能力绑定 Claude hook 输入、状态栏与目录；有 Windows 安装步骤不等于适配 Codex。项目还有用户报告“85% 触发晚于其环境自动压缩”的未关闭问题；该报告只是具体环境证据，不应当成所有 Claude 或 Codex 都在固定 75% 压缩的事实。[项目说明](https://github.com/parcadei/Continuous-Claude-v3)、[问题 #128](https://github.com/parcadei/Continuous-Claude-v3/issues/128)

判断：适合借鉴机械兜底交接、压缩后恢复和 ledger 思路；为了 Codex 单一需求整体迁入其 hooks、数据库/索引与技能体系，集成范围过大。未做上游全仓审查或 Windows 运行测试，不能据此宣称其不稳定或已稳定。

## 其他方案覆盖程度

下表的“声明”仅代表作者 README；未在本机安装或复现。

| 候选 | 检测 / 打包 | 新会话与恢复 | Windows / Codex 判断 |
|---|---|---|---|
| [Sunwaycoser/codex-context-handoff](https://github.com/Sunwaycoser/codex-context-handoff) | 声明读取 Codex rollout 用量、默认 0.75 比例、hooks 提醒、skill 写结构化包，并有机械 dump | README 明确**不自动打开新会话**，输出接手提示词 | 有 PowerShell 安装、Windows 提醒；只有 5 Star，且默认写用户目录，不能称成熟热门完整方案 |
| [timyeou1234/context-handoff](https://github.com/timyeou1234/context-handoff) | 声明用生命周期 hook 检测压缩/健康情况，由 skill checkpoint、校验、转移 | 声明可在授权后创建/核验新线程，依赖具体宿主 API 和可确认目标；不支持时保留恢复路径 | 2 Star，最接近 Codex 语义，但本轮只核对公开说明与元数据，不能直接认证其可用性或上游自报测试数字 |
| [alexknowshtml/claude-auto-handoff](https://github.com/alexknowshtml/claude-auto-handoff) | 声明按 token 阈值检查，Haiku 写交接，失败用事实兜底 | 声明自动 `/clear` 并注入接手提示，有连续交接次数限制 | Claude Code function-hook mod；125 Star；记录 Windows 修复，部分 viewer 功能仍依赖 POSIX shell。不是 Codex 6.1 Sol 插件 |
| [impawangupta/claude-auto-handoff](https://github.com/impawangupta/claude-auto-handoff) | 按对话轮数而非实测上下文：21 轮提醒、25 轮建议 | 用户确认后写包，仍要求用户输入 `/clear` | Claude Code Bash hook；0 Star、最近推送为 5 月，既非热门也未满足全自动需求 |

不采纳小项目 README 中“优于原生压缩”“固定压缩点”“绝不会漏掉阈值”等推广性结论。阈值、摘要质量和消费量收益需要同任务、同模型、同验收结果的对照；手动交接和自动压缩都会有信息遗漏风险。

## Codex 官方具备哪些原语

| 环节 | 官方已核实能力 | 还需实现或验证 |
|---|---|---|
| 自动压缩 | `model_auto_compact_token_limit` 控制压缩 token 阈值；未设置使用模型默认值。[配置](https://learn.chatgpt.com/docs/config-file/config-reference) | 这是原会话压缩，不是自动换新任务；不应伪造模型窗口或禁用兜底压缩来强迫交接 |
| 生命周期 | Hooks 包含 `PreCompact`、`SessionStart` 等；后者有 startup/resume/clear/compact/fork 来源，可注入额外上下文。[Hooks](https://learn.chatgpt.com/docs/hooks) | 项目层信任、具体 hook hash 信任、版本、输出格式和错误语义须真机验证 |
| 用量 | App Server 提供 `thread/tokenUsage/updated`。[App Server 事件](https://learn.chatgpt.com/docs/app-server) | 控制器应核对当前上下文与累计用量口径，不能用会话总消费当窗口占用；不能默认另一个进程能接管桌面版活动线程 |
| 新建与继续 | `thread/start` 新建，`turn/start` 发送输入；`thread/resume` 继续旧线程，`thread/fork` 复制已有历史。[App Server](https://learn.chatgpt.com/docs/app-server) | 真正清空历史的交接要创建新线程再送包；fork 不是天然的干净上下文 |
| 指定模型 | 官方 `thread/start` 示例使用 `gpt-6.1-sol`，并提示以 `model/list` 核对账户可用性。[App Server](https://learn.chatgpt.com/docs/app-server) | 不能只在 prompt 写“你是 6.1sol”；请求参数和实际返回/运行身份要核对 |
| Windows 命令 | 官方 hook 配置支持 `commandWindows`；command 使用会话 cwd。[Hooks](https://learn.chatgpt.com/docs/hooks) | 这不证明任意 PowerShell 引号组合均可用。应测试完整配置命令的 stdin、UTF-8、退出码与超时，而不只单独运行 Python 文件 |

官方仓库曾收到“多次压缩后自动切 fresh session”的请求 #22641，该请求于 2026-05-14 被关闭为 `not planned`。这说明不能把该提议/fork 误报为已合并的官方内置功能；也不能据此断言永远无法通过官方线程接口实现外部编排。[官方议题与维护者回复](https://github.com/openai/codex/issues/22641)

当前 Codex 应用若向 Agent 提供原生创建任务工具，可以优先使用已有工具；App Server 是另一种需自行负责生命周期的集成路径。本轮只确认官方原语，不保证 App Server 创建的任务在特定桌面窗口中自动可见、自动选中或继承其插件/权限。

## 可靠实现需要明确的约束

以下是工程建议，不代表现有候选已全部做到：

1. **阈值是触发预算，不是质量保证。** 70% 可作待测起点，但需预留在途工具输出、交接生成和系统指令余量；不能承诺每次都在压缩前完成。`PreCompact` 的机械快照应作兜底，无法凭一个 hook 阻止全部信息损失。
2. **检测与续跑分层。** hook 可靠地采样、落小型状态并注入明确请求；有模型/工具能力的执行层完成总结和创建任务。只注入一句提醒仍依赖 Agent 响应，不能称为无条件控制器。若要更强保证，需外部受控协调器且承认额外复杂度。
3. **一个交接键只创建一个目标。** 以源线程 ID 与交接版本去重，记录目标 ID；创建调用结果未知时先恢复查询，不能重复创建多个写同一工作区的接棒任务。
4. **旧任务安全停写，新任务再继续。** 已启动测试/服务/子代理记录 PID 或任务 ID 与状态，不能新任务一开始又启动重复进程。不要清空未提交代码、默认提交、自动跨过 `awaiting_glm` 或把开发者身份变成独立验收。
5. **新任务确认真实状态。** 读取包后核对工作目录、分支、HEAD、未提交范围、当前 spec、阶段门禁和模型；模型或权限不可用就报告限制，不静默换模型或扩大权限。
6. **全部可控写入在 E 盘。** 交接包、临时文件、状态、日志和依赖缓存使用明确路径；用户目录、系统 `%TEMP%` 和框架默认缓存必须逐项检查。敏感凭据不进包，原始 transcript 不无条件复制传播。

交接包以“用户目标/授权边界、当前门禁、候选身份、已完成及证据、进行中进程、失败尝试、下一步、已知缺口”为核心。引用权威文件而非复制全部历史，避免不断交接使摘要越来越大；包的文件哈希和完成标记由程序核验，语义摘要由接棒 Agent 重新对照事实。

建议真实验收至少覆盖：低于阈值不触发；超过阈值只生成一次交接；压缩抢先发生有兜底；同目录并行会话不串包；空/损坏指标不冒称通过；目标模型不支持时不偷换；目标创建失败可重试且不重复；新任务能核对 E 盘工作区并在原阶段边界内继续。单元测试、shell smoke 与真实宿主触发应分别记录。

## 本轮未覆盖

未安装/运行任何候选；未修改本机配置；未实测完整桌面 hook→总结→新建→接棒链路；未执行候选项目完整代码审查、供应链审计或性能对照；未将项目自报 Windows 测试、节省 token、稳定性和上下文质量结论当成独立事实。本地新实现的测试结果由实际开发/验收记录承担，本调研不为其背书。
