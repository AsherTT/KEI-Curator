# 会话交接与上下文触发

更新于 2026-11-25，适用本机 Windows Codex 项目 `E:/Codex存储/KEICurator`。当前次数修正候选 `context-handoff/candidate-02` 为 `awaiting_glm`，独立验收 `not run`。固定范围及开发证据保存在 E 盘项目 `.tmp/context-handoff-candidates/candidate-02/`。原始范围和宿主验收步骤见[通用化交接](context-handoff-generalization-2026-11-17.md)。

## 当前能力与入口

通用源码现整体位于 [.agents/skills/context-handoff](../../.agents/skills/context-handoff/SKILL.md) 实体目录，按用户要求从 `.agent/skills/` 迁入，不再使用 Junction；范围与自检见[目录迁移记录](context-handoff-path-migration-2026-11-17.md)。当前会话技能选择器热刷新尚未实测；文件可通过显式路径读取。[官方技能加载](https://learn.chatgpt.com/docs/build-skills)

`kei-handoff` 已按用户要求移出技能目录，项目补充由本文件和 [AGENTS.md](../../AGENTS.md) 承接。手动命令直接使用[已安装技能的运行器](../../.agents/skills/context-handoff/scripts/runtime.py)。已审核的宿主命令委托本地钩子适配器。项目配置 [.agents/handoff.json](../../.agents/handoff.json) 继续使用原 `.tmp/kei-handoff` 账本和 `KEI_HANDOFF_REQUIRED` 信号；通用默认是 `.tmp/context-handoff` 与 `CONTEXT_HANDOFF_REQUIRED`。包不指定项目路径、模型或验收角色；跨项目安装、参数与恢复见[接入说明](../../.agents/skills/context-handoff/references/codex.md)。原 `handoff`、`claude-handoff` 保留。

上下文不足且还有已授权工作时，可用原生工具新建本项目接续会话。收到自动信号但仍在等待验收或用户时，保存交接并停泊。用户明确要求移交时可让新会话接续等待。保留实际开发参与历史、独立验收门禁、前驱记录和 E 盘存储要求。

### 接续会话的模型与推理强度

按用户 2026-11-18 最新要求，本项目交接会话的模型和推理强度必须与源会话交接时实际生效的设置完全一致，替代此前固定模型和 ultra 的规则。按技能的[读取方法](../../.agents/skills/context-handoff/references/codex.md#读取源会话的模型与推理强度)取得当前值，在交接摘要记录值与来源，并显式传入原生 `create_thread` 的 `model=<源模型>`、`thinking=<源推理强度>`。模型或强度在源会话中切换后，以最新已生效轮次为准，不从全局默认或旧交接推断。

`thinking` 是创建工具的参数，省略它不能保证沿用源会话或全局 `model_reasoning_effort`。此前接续会话 `01a1ead3-d9ea-7f81-a97c-306400050485` 只显式传了模型，实际首轮记录为 `medium`。创建前须确认工具支持源组合；无法读取当前值或不支持时保存交接并说明，不静默降强度、换模型或重复开会话。后继核对实际模型和强度与请求一致；新规则适用于之后创建的交接会话，不代表已有会话已被修改。

子 Agent 的独立默认及显式调度方式见[子代理设置](codex-subagents.md)；普通手动新会话继续使用应用自己的选择。

### 交接缺信息时回查原会话

接续中缺少用户修正、授权、决策或测试依据，或交接与当前事实矛盾时，执行技能的[源会话回查](../../.agents/skills/context-handoff/references/source-history.md)：先核对引用的项目证据，再按源会话及前驱读取相关历史，包含已归档会话；必要时只读本机原始日志。补回的事实附出处，未找到的依据保留未证实，不用猜测补齐。此流程只读取记录，不唤醒旧会话或更改归档状态。

2026-11-18 本轮补齐的是技能指令与历史定位要求；没有增加检索索引、修改运行器或改写旧冻结候选。技能格式和链接已校验，另实际从归档列表定位本项目源会话 `01a1e978-833d-7551-8a99-2255d8261203`，用原生 `read_thread` 读取用户消息并翻阅两页；未取消归档、恢复运行或发送消息。脱敏记录见项目 `.tmp/context-handoff-source-history-20261118/`。这次只读抽查不代表新后继完整执行流程、所有宿主或长期记忆效果已经验收。

这是一条由宿主事件提示模型执行的交接链。迁移前已真实观察到 PreCompact → 恢复信号 → 原生新建本接续会话 → 源候选 verify 成功；该观察属于旧实现，不是70%提前阈值或新通用包完整宿主验收。新包已做脚本、跨项目和 Windows 命令测试。本次目录迁移不改 `.codex/hooks.json`，保留 H2 协作入口；不据此推定宿主当前信任状态，首次启用/定义变化按 Hooks 页面审核。不得写信任数据库或绕过审核。[官方 hooks 文档](https://learn.chatgpt.com/docs/hooks)

## 自动流程

```mermaid
flowchart LR
    A[会话开始] --> B[提供当前状态与任务入口]
    C[工具执行结束] --> D[读取本会话最近用量]
    D --> E{达到预警阈值}
    E -->|是| F[发送交接信号]
    F --> G{还有可继续的授权工作}
    G -->|有| H[安全停点写摘要与范围哈希]
    H --> I[预留唯一后继创建]
    I --> J[原生工具创建新任务]
    J --> K[新任务校验并继续]
    G -->|完成或等待验收| L[保存交接并停下]
```

- `SessionStart`：提供简短协作入口；压缩后的恢复也能收到已记录的交接请求。
- `PostToolUse`：读取宿主传入的本会话 transcript。先确认会话 ID，再取末尾最近 `token_count.info.last_token_usage.total_tokens / model_context_window`。只读最多 2 MiB 尾部，不复制对话原文。
- 当前预警阈值为 **70%**，是本项目留出交接余量的选择，不是 OpenAI 公布的自动压缩阈值。使用最近请求的计数；累计 token、账户配额和上下文容量不是同一个指标。
- `PreCompact(auto)`：若提前阈值未命中，记录待交接请求；允许正常压缩，在恢复事件里给出指针。不能保证一定在压缩前创建新会话。
- 一轮只提醒一次；缺少 `turn_id` 时采用 60 秒提醒间隔。不会让每个工具输出反复塞入整份文档。

本机只读核对时，CLI 为 `0.159.0-alpha.12.1`；当前会话 transcript 确有上述数值字段。官方将 transcript 格式列为非稳定接口，所以此适配器需要随宿主升级复验。字段未知时不编造用量；会话身份不匹配时不替父会话发起交接。

若以后确需更强的确定性，应基于官方 App Server 的 `thread/tokenUsage/updated` 事件开发受控客户端，并负责启动、授权、暂停和会话归属。当前没有把这项独立客户端工作伪装成已完成的桌面插件。[官方 App Server](https://learn.chatgpt.com/docs/app-server)

## 交接数据与恢复

运行记录继续位于仓库 `.tmp/kei-handoff/`，保留已有会话 ID、请求和续接计数。长期阶段证据仍按阶段目录归档。本项目薄入口使用已有后端 Python；可移植包只需 Python 3.10+ 标准库和有 HEAD 的 Git 项目，不依赖本仓布局。没有安装依赖或改动 C 盘。

| 状态 | 含义 | 下一动作 |
|---|---|---|
| `monitoring` | 尚未提出交接 | 继续当前任务 |
| `requested` | 已到预警或压缩边界 | 在安全停点判断是否需续接 |
| `launching` | 已固定交接和范围，预留创建 | 创建一次；结果不明先查已有任务 |
| `launched` | 已记录原生工具返回的目标 ID | 仅后继继续本任务范围 |
| `parked` | 当前轮已停在完成、待用户或待独立验收状态 | 获准继续时先显式 `resume`。报告入队可以唤醒会话，监测恢复仍需这一步。 |

`reserve` 记录 HEAD、分支、交接 SHA-256 和显式范围文件哈希，纳入未跟踪实现及删除项；`verify` 由后继执行。它不是整个工作区快照，也不冻结其它任务的文件。实现清单中已包含的文件发生变化会拒绝接手；未列入的并行改动需要在交接中说明归属。

2026-11-28 的原生回传开启了新的 Codex 轮次，账本仍停泊。该轮达到 94.7% 后压缩，两个容量入口均未登记交接；核对回传后已显式恢复监测。 [原生回传与容量记录](../development/stages/m5-2/codex-review-candidate-01-2026-11-28.md#回传与容量交接)

创建一个后继后旧会话停止写入，是技能执行规则；脚本没有操作系统级锁住所有编辑器。`launching` 无结果先通过 request_id 查任务；证明没有创建后，使用 `recover --request <ID> --confirmed-not-created --reason <证据>` 保留失败记录并允许一次显式重试。目标已确认、请求不匹配或重试耗尽会拒绝恢复。活锁不自动删除；先核对写入者已退出、保存账本后再人工恢复。

自动接续链不设次数上限。后继执行 `reserve` 时携带前驱 ID，脚本确认前驱指向当前会话并递增 `rotation_count`。该字段只记录接续序号。每个源会话只确认一个后继，完整前驱链保留在本地账本中。

## 使用与首次验证

1. 文件安装后，确认可读取 `.agents/skills/context-handoff/SKILL.md`；旧会话的技能列表不保证热刷新，显式文件指针仍可使用。
2. 在宿主 Hooks 页面检查项目命令：应为项目已审核并委托给技能的容量钩子，本地记录写 E 盘。审核后再开始真实链路验证。
3. 开发自检命令为 `backend/.venv/Scripts/python.exe -X utf8 -B scripts/handoff/test_runtime.py`，跨项目检查为同 Python 执行 `.agents/skills/context-handoff/scripts/test_portability.py`。它们使用 E 盘隔离样本，不连接数据库，不创建真实会话。
4. 首次真实验收应由符合项目规则的验收角色记录：SessionStart 是否进入上下文；PostToolUse 是否触发；安全停点是否落盘；创建是否仅一次；新任务模型、项目、工作区和验证结果；旧任务是否停止写入。仅运行脚本不够。
5. 补验等待 GLM 时停泊、同轮维持停泊、新一轮自动恢复监测、显式 `resume`、创建超时后的去重、转录缺失或格式未知、子代理与父会话隔离，以及第四次和后续接续沿原前驱链完成。

所有新增会话继续遵守原独立验收和提交授权要求。`park/resume` 中的原因文本不能自行证明用户授权或 GLM 已实测，仍需检查真实记录。

## 限制与停用

宿主未信任 hook、未发送事件、会话格式变化、没有原生创建工具或模型不可用时，只能保存交接并说明原因。宿主未暴露“上下文百分比”工具，不能用账户使用额度替代。技能能被自动选择，也不能保证模型在每次信号后完全遵守流程。

本方案创建的是 Codex 新任务/会话；打开它可使用原生导航工具，不保证另开操作系统窗口。不自动启动 Claude CLI，不借一次交接切换开发或验收模型。

停用可在 Hooks 页面禁用本项目 hook；保留技能仍可手动交接。卸下本次 `.codex/hooks.json` 前先确认没有别的 hook 合入；不要覆盖全局配置，也不要删除原 handoff 技能和历史交接。

详细审查与开源对比见[handoff 评估](../research/handoff-skill-review-2026-11-17.md)。
