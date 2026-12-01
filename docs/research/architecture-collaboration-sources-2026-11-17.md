# 架构选型与跨 Agent 协作稳定性：一手来源核查

日期：2026-11-17（北京时间）。执行者：GPT（Codex）调研子代理。性质：资料核查和架构判断，不是产品代码审查、业务测试或独立验收。

背景入口：[平台设计](../architecture/platform-design.md)、[harness 与平台边界 ADR](../decisions/0001-harness-and-platform-boundaries.md)。当前实现与阶段事实仍以[当前状态](../collaboration/current-state.md)为准；本记录不改变已批准选型、阶段状态或验收角色。

## 结论及证据边界

**判断：保留 Python 业务服务、PostgreSQL 和独立内容存储的核心边界；不要因为出现 Agent 编排框架，就将确定性取数、版本登记、质量发布全部改造成 Agent 自主流程。** 现有设计已经把研究型 Curator 与周期数据生产分开；本轮官方资料支持继续验证该分工，没有提供必须整体迁移的新证据。[当前设计](../architecture/platform-design.md)、[LangGraph 副作用与重试边界](https://docs.langchain.com/oss/python/langgraph/fault-tolerance)、[OpenAI Agents SDK 的应用职责](https://developers.openai.com/api/docs/guides/agents/sdk)

**判断：跨 Agent 稳定性的优先改进是“小而明确的入口 + 可校验状态 + 与候选版本绑定的执行证据”。** Markdown 仍适合表达规则、理由和交接；JSON Schema 负责结构检查；实际文件哈希、执行结果、角色独立性和状态转换必须另由确定性程序校验。增加一个 Agent 管理器不会自动实现这些保证。[AGENTS.md 定位](https://agents.md/)、[JSON Schema 条件校验](https://json-schema.org/understanding-json-schema/reference/conditionals)

本轮已核实官方功能与仓库元数据，未执行候选框架性能测试、依赖兼容测试、客户端上下文注入测试、故障恢复测试或真实模型身份验证。不把官方能力描述写成 KEI 已接入能力。

## GitHub 维护与许可快照

以下数值来自 2026-11-17 只读请求 `GET https://api.github.com/repos/{owner}/{repo}` 的返回；时间为 UTC，保留字段 `stargazers_count`、`pushed_at`、`archived`、`license.spdx_id`。十个仓库均返回 `archived=false`。终端沙箱最初拒绝网络套接字，之后经授权的只读请求成功；无仓库克隆或安装。最新 release 本轮未逐项核验，不提供未经核验的版本号。

| 项目 / 官方仓库 | Star | 最近推送 UTC | API 许可证 | 本轮适用性判断 |
|---|---:|---|---|---|
| [Docling](https://github.com/docling-project/docling) / [API](https://api.github.com/repos/docling-project/docling) | 70,685 | 2026-11-17 10:35:08 | MIT | 文档解析底座；维持适配边界 |
| [Prefect](https://github.com/PrefectHQ/prefect) / [API](https://api.github.com/repos/PrefectHQ/prefect) | 24,165 | 2026-11-17 08:11:47 | Apache-2.0 | Python 流程编排的可比候选 |
| [Dagster](https://github.com/dagster-io/dagster) / [API](https://api.github.com/repos/dagster-io/dagster) | 16,431 | 2026-11-17 02:35:16 | Apache-2.0 | 与资产、分区及回填导向契合的既定候选 |
| [LangGraph](https://github.com/langchain-ai/langgraph) / [API](https://api.github.com/repos/langchain-ai/langgraph) | 45,061 | 2026-11-17 06:44:02 | MIT | Agent 状态、持久化和执行内核 |
| [Deep Agents](https://github.com/langchain-ai/deepagents) / [API](https://api.github.com/repos/langchain-ai/deepagents) | 31,351 | 2026-11-17 10:00:34 | MIT | 当前 ADR 中 Curator 的 harness 验证对象 |
| [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) / [API](https://api.github.com/repos/openai/openai-agents-python) | 30,731 | 2026-11-17 06:29:09 | MIT | Curator 的对照候选，不是数据生产平台替代品 |
| [AGENTS.md](https://github.com/agentsmd/agents.md) / [API](https://api.github.com/repos/agentsmd/agents.md) | 25,528 | 2026-09-10 18:46:16 | MIT | 共享指令格式；不是强制执行或跨客户端一致性协议 |
| [markdownlint-cli2](https://github.com/DavidAnson/markdownlint-cli2) / [API](https://api.github.com/repos/DavidAnson/markdownlint-cli2) | 981 | 2026-11-16 20:14:03 | MIT | 文档结构与风格检查，规模较小但近期维护 |
| [lychee](https://github.com/lycheeverse/lychee) / [API](https://api.github.com/repos/lycheeverse/lychee) | 4,139 | 2026-11-16 12:44:27 | Apache-2.0 | 本地链接及按需远程链接检查 |
| [python-jsonschema](https://github.com/python-jsonschema/jsonschema) / [API](https://api.github.com/repos/python-jsonschema/jsonschema) | 4,996 | 2026-11-16 18:44:26 | MIT | 结构化阶段状态与证据清单校验 |

`pushed_at` 是仓库近期推送信号，不证明默认分支每次推送均是功能维护，也不证明无缺陷或符合生产要求。AGENTS.md 是格式与说明仓库，不应拿它与大型运行时的提交频率直接比较。markdownlint-cli2 的 Star 少于其他候选，仍应按功能、维护和接入成本评估，不能称它是万 Star 项目。

lychee API 只返回一个识别结果，但其仓库同时列出 Apache-2.0 和 MIT 许可证文件；采用时以具体发行包与许可证正文为准。[lychee 许可证与文件](https://github.com/lycheeverse/lychee)

上述许可证仅描述代码项目，不涵盖文档解析所用模型权重、底层数据集、云服务或外部来源的使用权。不能由软件开源推导数据可商用、可再分发或外部服务免费。

## 选型应按职责比较

| 能力 | 已核实事实 | 对 KEI 的判断 |
|---|---|---|
| 文档转换 | Docling 提供多格式解析、PDF 版面/表格处理、OCR、统一文档表示和本地执行能力。[官方概览](https://docling-project.github.io/docling/) | 继续作为解析适配器；输出仍要接受样本质量核对，不能由“支持 XLSX/PDF”推导所有公式、数字或版面语义无损 |
| 数据生产编排 | Prefect flow 以 Python 函数定义，提供运行状态、重试、超时与部署；工作池连接编排层和执行基础设施。[Flows](https://www.prefect.io/docs/v3/concepts/flows)、[工作池](https://www.prefect.io/docs/v3/concepts/work-pools) | 适合主要围绕动态 Python 作业的需求；需实测集成与运维成本，不能仅凭装饰器少就认定总成本更低 |
| 资产导向编排 | Dagster 提供周期调度、资产检查以及分区/回填能力。[调度](https://dagster.io/docs/guides/automate/schedules)、[分区与回填](https://dagster.io/docs/guides/build/partitions-and-backfills) | 与已批准的资产、版本和持续取数方向相符；优先完成既定最小验证，无新证据不切换到 Prefect |
| Agent 执行内核 | LangGraph 区分线程级 checkpoint 与跨线程 store；节点重试不保证外部副作用恰好一次。[持久化](https://docs.langchain.com/oss/python/langgraph/persistence)、[容错](https://docs.langchain.com/oss/python/langgraph/fault-tolerance) | 用于研究状态与中断恢复；业务发布仍应依赖服务授权、稳定幂等键与数据库约束 |
| 研究型 harness | Deep Agents 在 LangChain/LangGraph 上组合上下文管理、文件系统和子任务能力。[官方概览](https://docs.langchain.com/oss/python/deepagents/overview) | 与 LangGraph 不是同层二选一；按照既有 ADR 验证，不额外并行建设一套重复系统 |
| 另一种 Agent SDK | OpenAI Agents SDK 由应用持有部署、工具实现、状态存储和审批决策，SDK 执行 Agent 循环；handoff 与 agents-as-tools 的回复责任不同。[SDK](https://developers.openai.com/api/docs/guides/agents/sdk)、[编排与交接](https://developers.openai.com/api/docs/guides/agents/orchestration) | 适合作为 Curator 对照基线；不自动调度外部 Codex/DSH 客户端，也不自动证明 GLM/Deepseek 的验收独立性 |

**关键事实：Dagster 的资产检查失败，默认不会阻断下游物化；需要显式设置阻断行为。** 因此“接入质量检查”与“发布确实被阻断”必须分别验收。即使调度器配置正确，直接调用业务 API 的发布路径也应执行同一业务约束。[官方资产检查](https://dagster.io/docs/guides/test/asset-checks)

**关键事实：LangGraph 的重试会重新执行节点，外部写入不在 checkpoint 的原子边界中。** 这是继续保留幂等发布和事务规则的依据；框架名称或 checkpoint 的存在不构成恰好一次保证。[官方副作用边界](https://docs.langchain.com/oss/python/langgraph/fault-tolerance)

## 轻量核心何时需要调度器

以下是架构判断和验证条件，不是已测容量阈值。没有来源数量、任务耗时分布、故障频率、恢复目标与运维投入的数据，不能给出“超过多少任务一定迁移”的可靠数字。

| 实际情况 | 建议 |
|---|---|
| 人工触发、单机、少量已批准链路，已有持久任务状态和可控重跑 | 保持当前业务服务；不为展示架构图先部署完整编排平台 |
| 开始承诺无人值守周期更新，需要持久排程、并发限制、超时、取消、失败恢复和运行可见性 | 在该承诺上线前引入并验证调度层，不能把进程内循环当成已验收的生产调度 |
| 开始自研通用重试队列、租约、心跳、失联 worker 回收、回填、分布式并发管理 | 停止无限扩展自有调度内核，用同一真实链路比较 Dagster/Prefect 与当前实现的总成本 |
| 主要成本在资产依赖、分区回填与可观测血缘 | 优先 Dagster 验证路线 |
| 主要成本是将现有 Python 函数安排到不同执行环境，资产视图价值不明显 | 将 Prefect 纳入小型对照验证，再决定是否修改 ADR |

这些判断基于二者公开能力，不是二者已在本机通过实测的结论。[Prefect 流程能力](https://www.prefect.io/docs/v3/concepts/flows)、[Dagster 调度](https://dagster.io/docs/guides/automate/schedules)、[Dagster 分区与回填](https://dagster.io/docs/guides/build/partitions-and-backfills)

最小接入应保持现有服务函数可直接调用，让调度节点只传业务任务 ID、输入版本及幂等键，记录编排运行 ID 与业务运行 ID 的映射。编排器负责何时运行和如何重试；来源准入、版本唯一性、权限及发布决定保持在业务层。此为沿用[现有依赖边界](../architecture/platform-design.md)的建议，不新增产品实现。

CAS（按内容寻址的存储）可以帮助识别相同字节和保存不可变内容；它不能单独证明来源授权、内容语义正确、同一内容在不同来源中的身份相同，或数据库与文件发布已实现原子性。这些是从内容哈希职责边界得出的判断，仍需项目级恢复与发布测试；本轮未复验现有 CAS 实现。

建议调度验收至少包含：进程在下载后/登记前/发布后中断，重复调度同一版本，来源限流，任务超时或取消，以及前一版本仍可用但新批次失败。目标是确认不重复发布、无半成品可见、运行状态能解释失败；不能只验收调度 UI 中出现绿色记录。[现有可靠性验证要求](../decisions/0001-harness-and-platform-boundaries.md)

## 上下文自动注入：格式、客户端与运行实例要分开

**事实：AGENTS.md 是为编码 Agent 提供项目指令和上下文的开放格式。** 它给出可预测的位置，但并未提供跨工具统一的强制执行器；“支持此格式”也不意味着所有工具对覆盖顺序、目录、长度和会话刷新采用完全相同行为。[官方格式说明](https://agents.md/)

| 客户端 / 层次 | 本轮核实的官方行为 | 尚不能推导的结论 |
|---|---|---|
| Codex | 启动时构建指令链；项目根到当前目录逐层发现，单目录优先 override；合并默认上限为 32 KiB。[官方说明](https://learn.chatgpt.com/docs/agent-configuration/agents-md) | 本机具体版本、覆盖文件、配置或当前会话是否已刷新；Markdown 链接指向的全部文档是否自动加载 |
| Claude Code | 官方当前文档说明 v2.1.277 起可直接读 AGENTS.md；默认在工作目录及祖先没有相应 CLAUDE.md 时使用，并受设置与插件状态影响。[官方说明](https://code.claude.com/docs/en/memory) | 旧版、第三方壳、模型兼容接口、DSH 是否具有相同行为 |
| DSH 中的 GLM / Deepseek | 本轮没有查明运行客户端的官方加载协议和实际版本，也未运行注入探针 | 不能从模型品牌、OpenAI/Anthropic API 兼容或能读文件，推导自动加载 AGENTS.md、自动恢复记忆或相同 hooks |
| 自建 LangGraph / Agents SDK | 应用可以定义状态、工具、输入和执行逻辑。[LangGraph 持久化](https://docs.langchain.com/oss/python/langgraph/persistence)、[Agents SDK](https://developers.openai.com/api/docs/guides/agents/sdk) | 安装 SDK 不等于自动读取本仓库协作入口，也不等于控制另一个桌面客户端 |

Claude Code 官方还明确区分“在 CLAUDE.md 中口头要求读取另一个文件”和 `@path` 导入：前者依赖 Agent 是否实际打开，后者属于加载机制。这个差异说明必须验证注入行为，而不是只检查导航文字是否存在。具体机制不得直接外推到其他客户端。[官方共享指令说明](https://code.claude.com/docs/en/memory#share-one-file-with-other-coding-tools)

**建议的最小上下文方案：** 根 AGENTS.md 只保留长期不变量和入口；单一当前状态指向当前 spec、冻结清单、最新有效交接及角色规则。启动前由确定性程序读取这些入口，生成本次上下文摘要和来源路径/哈希，交给当前客户端支持的输入机制。支持原生指令文件就复用；不支持则通过明确的任务输入提供。不要为了“更完整”把所有历史报告注入每次会话。

Codex 的官方 hooks 机制可作为这一方案的实现入口：`SessionStart` 支持 `startup`、`resume`、`clear`、`compact`、`fork`，并可返回额外上下文；项目 hooks 受项目配置层信任和具体定义审阅约束。它提供自动注入机制，但本机是否启用及实际生效仍须测试。特别是 MCP hook 的服务器缺失、工具不可用或错误不阻断操作，因此不能把它单独视为不可绕过的授权系统。[官方 Hooks](https://learn.chatgpt.com/docs/hooks)

32 KiB 是 Codex 自动合并项目指令的默认限制，不是随后经文件工具读取的所有协作文档的总量上限。仅统计 AGENTS.md 及其链接文件的合计大小，不能证明发生自动注入截断。[指令发现规则](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

该建议必须先验证客户端能否接收启动输入、是否存在长度限制、恢复/压缩后是否保留、子代理是否继承，以及怎样从实际日志确认读到。建议探针只含无副作用的识别字符串和返回当前 spec/阶段/允许动作的检查；成功只证明本次实例读到了这些内容，不证明未来会始终遵守规则。DSH 未验证前标 `not run`，不是 `blocked`。

## 用可执行门禁补足 Markdown

以下是待批准的最小设计建议，本轮没有创建 schema、脚本、hook 或 CI 配置。

1. **单一结构化状态。** 用一个受 schema 校验的记录表达阶段、候选 ID、spec、基线、实现文件清单摘要、开发参与者、测试实际执行者、测试结果、证据路径、最终复核及用户替代验收决定。Markdown 展示从该记录提取的摘要和解释，避免两个可独立手改的“当前事实”。
2. **固定候选身份。** 不能只保存 HEAD：未提交/未跟踪实现也是候选的一部分。清单记录规范化相对路径、文件内容哈希、删除项和范围排除规则；证据必须指向同一候选摘要。报告新增不应导致实现清单无意义漂移，因此候选代码与报告证据分别建模。该建议延续本仓库已有的[未提交代码验收规则](../collaboration/roles-and-workflow.md)。
3. **校验状态转换。** `awaiting_glm` 不应仅凭文本改名进入通过状态。转换程序检查规定测试是否实际执行、候选是否一致、独立验收角色是否未参与开发、最终复核是否完成，以及用户特例是否有原始授权引用。`not run`、`blocked`、失败、自检通过和独立通过应是不同字段/状态。
4. **限制授权含义。** 验收通过不是提交、推送或合并授权。状态校验结果仅决定下一步是否满足前置条件，仍由已有用户授权决定可执行动作；不能让 Agent 在 JSON 中自己填一个 `authorized=true` 取得权限。
5. **把检查接入真实边界。** 本地启动器/preflight 先提供错误阻断和诊断；提交/发布入口再次校验，后续如获授权再接 CI 和远端保护。若客户端可以绕过启动器直接写文件，启动器不是强制安全边界；需靠实际工具权限、隔离工作区或受控操作入口实现更强保证。

JSON Schema 可表达必填字段、类型、枚举与条件依赖，适合拒绝缺字段或不合法的状态形状。但 schema 不会自行读取文件核对哈希、判断测试是否真的运行，也不能验证执行者是否冒名；这些要由校验程序结合受信任运行记录或人工核验承担。`format` 在 python-jsonschema 中也不默认强制验证，使用日期/URI 格式时须显式配置对应检查。[条件校验](https://json-schema.org/understanding-json-schema/reference/conditionals)、[python-jsonschema 格式检查](https://python-jsonschema.readthedocs.io/en/stable/validate/)

模型身份与角色独立性尤其不能只信自报：`executor_model` 字符串应有运行平台或已确认会话证据支持；开发参与者清单按实际参与维护。同模型子代理的不同名称不构成跨模型独立验收。本条是本项目角色规则的执行设计，不是框架可自动认证模型身份的事实。[角色与交接](../collaboration/roles-and-workflow.md)

本地 Git hooks 只宜作为防误操作层；官方文档说明部分 hook 可被 `--no-verify` 跳过。GitHub 保护分支可要求状态检查，但默认存在管理员/特定权限绕过等配置边界；远端门禁不能阻止本地提前修改下一阶段文件。本轮未检查或更改本仓库远端规则。[Git hooks](https://git-scm.com/docs/githooks)、[GitHub 保护分支](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

## 文档检查工具的适用边界

| 工具 | 适合自动检查 | 不能证明 | 建议接入方式 |
|---|---|---|---|
| markdownlint-cli2 | Markdown 标题、空行、列表等配置规则；支持项目依赖与命令行运行。[官方仓库](https://github.com/DavidAnson/markdownlint-cli2) | 业务结论正确、验收真实、阶段状态一致 | 使用少量必要规则；只检查变更及权威入口起步，避免一次性格式化所有历史证据 |
| lychee | 文档链接；`--offline` 只检查本地文件并阻止网络请求。[官方仓库](https://github.com/lycheeverse/lychee) | 引用目标真的支持论断、文件内容未过期、远端临时失败等于文档错误 | 本地链接作稳定门禁；远端检查单独运行，区分限流、认证和临时故障；锚点行为按固定版本验证 |
| JSON Schema + python-jsonschema | 状态/证据清单格式及条件必填。[规范](https://json-schema.org/understanding-json-schema/reference/conditionals)、[实现](https://python-jsonschema.readthedocs.io/en/stable/validate/) | 测试真实性、角色独立性、跨文件哈希一致性 | 结构校验之后由小型程序核对文件、候选及转换前置条件 |

工具互补而非互相替代。文档 lint 全绿仍然可能存在过期架构状态、错误 spec 指针或用开发自检冒充独立验收；真正需要减少的是这些语义失配，而不仅是格式噪声。

## 下一步验证及未覆盖项

建议先完成一个小范围、无产品修改的协作验证：同一份已冻结候选由两个实际使用客户端分别启动，确认当前状态、spec、角色、允许动作和候选摘要一致；故意缺少独立测试、改动候选文件或使用旧报告时，状态校验应明确拒绝通过。是否运行该验证及其实现范围应由后续任务确定。

调度选型验证应等当前阶段门禁满足并进入获准的调度范围后进行；本调研不构成提前开发下一阶段的许可。对比以同一输入、故障注入、恢复结果、维护代码量和运维步骤为依据，不以 Star 或框架宣传排名。

未覆盖：候选软件版本冻结与完整依赖许可、模型权重许可清单、系统资源/吞吐/费用、现有代码可靠性、DSH 客户端加载机制、本机 Codex/Claude 配置、实际跨模型身份、远端规则及跨客户端自动执行能力。上述均保留为未核验，不以外部文档检查替代实测。
