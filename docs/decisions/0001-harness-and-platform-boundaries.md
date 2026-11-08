# 0001：复核 Agent harness、Roboflow 与方案 A

日期：2026-11-09（北京时间）

状态：架构建议，尚未做集成验证或冻结运行依赖；未开始业务开发。

替代：当前平台设计中“LangGraph 单 Agent 工具循环”为唯一 Agent 层选型的旧建议。三套方案与 7 个模块仍保留。

## 结论和修订理由

建议以 **Deep Agents SDK 作为 Curator 的首选 harness 验证对象，LangGraph 作为其底层运行内核**。这不是同时搭建两套独立 Agent 系统。

此前直接推荐 LangGraph，说明了运行内核，却没有充分比较现成 harness；这一层选型不完整。用户指出 Deep Agents 后，应补齐比较，而不是用“更新”或“旧框架过期”直接得出结论。

Deep Agents 是面向复杂任务的高层 Agent harness，构建于 LangChain/LangGraph 之上；LangGraph 负责更底层的状态、执行和恢复。它们不是同层二选一。[Deep Agents 官方概览](https://docs.langchain.com/oss/python/deepagents/overview)、[LangGraph 官方概览](https://docs.langchain.com/oss/python/langgraph/overview)

## 哪一层用什么

```text
人 / 其它赛道 Agent
          │
          ├── 明确的查询、筛选、下载 ──────────┐
          │                                  │
          └── 开放式数据需求                  │
                 ↓                           │
            Curator                          │
       Deep Agents SDK（harness）             │
       LangChain / LangGraph（底层）           │
                 │ 受控工具                  │
                 └───────────────────────────┤
                                             ↓
                             KEI 业务服务与统一数据契约
                             来源 / 订阅 / 资产 / 版本
                             质量 / 发布 / 权限 / 交付
                                             │
                 ┌───────────────────────────┴───────────┐
                 ↓                                       ↓
       Dagster 周期与补采任务                     查询与交付服务
       官方 API / HF / Roboflow                   文档检索 / 表格查询
       解析 / 检查 / 版本发布                      图片集筛选与下载
                 │                                       │
                 └────────── PostgreSQL + 独立资产存储 ────┘
```

这是职责图，不表示每个框都要单独部署成微服务。

Deep Agents 主要用于发现新来源、调查冲突、分析覆盖、规划补采及复杂证据研究。已有资产的简单查询走直接服务，避免每次都启动研究和子 Agent。

Dagster 承担已准入来源的定期生产。Agent 可以提交补采请求、观察任务和解释失败，但质量发布与业务授权由服务强制执行。数据任务中的确定性步骤有助于重现、审计和恢复；模型能力提升会减少人为规定的研究步骤，不会自然取消版本、事务和质量约束。

## Harness 的比较

| 维度 | Deep Agents SDK | 直接使用 LangGraph |
|---|---|---|
| 层级 | 已组合的 harness | 底层编排与运行内核 |
| 对本项目的价值 | 复用上下文转存/摘要、文件式工作区、子任务能力；规划按需配置 | 精确控制状态和执行，可构建更小的专用 Agent |
| 自己需要承担的工作 | 工具与权限边界、持久化、配置、评测及升级兼容 | 上述工作，加上需要的 harness 能力组合与维护 |
| 主要代价 | 默认行为与依赖更多，可能增加调用、延迟和调试难度 | 更容易少带能力，也更容易重复造上下文管理等通用设施 |
| 本轮建议 | 作为 Curator 首选验证对象 | 保留作简单任务基线和必要时的直接控制手段，不另起重复平台 |

当前默认行为有版本差异：官方文档说明 v0.7 起任务规划为按需开启，不能照早期文章声称 `write_todos` 永远默认存在。子 Agent 的上下文分离也不等于访问权限隔离。[概览](https://docs.langchain.com/oss/python/deepagents/overview)、[子 Agent](https://docs.langchain.com/oss/python/deepagents/subagents)

本项目优先验证自托管 SDK。采用 SDK 不强制购买托管 Agent 服务；许可证、可选服务费用和模型费用分别评估。[开源仓库](https://github.com/langchain-ai/deepagents)

## 必须补齐的运行边界

1. **恢复**：SDK 的 checkpointer/store 需要显式配置。默认 thread 状态和内存示例不等于进程重启后恢复。业务任务状态、Agent checkpoint 和资产版本使用关联 ID，分别保存。[持久化](https://docs.langchain.com/oss/python/langgraph/persistence)、[后端](https://docs.langchain.com/oss/python/deepagents/backends)
2. **文件**：工作文件是临时研究材料，正式资产由 KEI 服务登记与保存。Web/API 场景采用隔离的状态/存储后端，不直接开放宿主机工作盘。确需执行代码时另设受限沙箱；本轮不为 Agent 开放 shell。[后端约束](https://docs.langchain.com/oss/python/deepagents/backends)
3. **权限**：Deep Agents 文件 permissions 不自动覆盖自定义工具/MCP。每次查询、下载、提交补采均由 KEI 服务核对调用者与项目权限，子 Agent 继承受控范围。[权限范围](https://docs.langchain.com/oss/python/deepagents/permissions)
4. **副作用**：重试和恢复可能再次调用工具。以稳定任务 ID、幂等键、唯一约束与事务处理提交、版本和发布；不能从有 checkpoint 推导外部写入恰好一次。[容错说明](https://docs.langchain.com/oss/python/langgraph/fault-tolerance)
5. **证据**：聊天摘要、模型判断和工作文件都不是正式真相。返回的数据引用资产版本与证据位置；数值/页码/标注不依赖摘要恢复。
6. **预算**：明确工具次数、运行时长、子任务并发、取消和模型费用边界。复杂任务才启用额外规划和子任务，不预先为每个功能制造一个 Agent。

## Roboflow 是一等图片与标注来源

Roboflow Universe/官方 SDK 放在来源接入层，与 HF、官方 API 并列。它提供候选数据集发现及版本获取，不是文本/表格通用中台底座，也不是数据质量认证机构。

图片资产保留这一关系：

`数据集 → 上游版本 → 图像/标注/数据划分 → 平台加工版本 → 质量报告/发布记录`

最小连接器职责是 `discover / inspect / list_versions / fetch(version, format)`。本轮只规定接口边界，不编写连接器代码。[Universe 搜索](https://docs.roboflow.com/datasets/universe/universe/universe-search)、[官方 SDK](https://github.com/roboflow/roboflow-python)

### 定期更新链路

1. 根据需求发现候选，核查任务类型、许可、覆盖、样本及使用成本。
2. 将通过准入的 `workspace/project` 加入订阅，而不是无条件全站抓取。
3. Dagster 按订阅周期检查项目版本列表，对比已保存的上游版本；无变化只更新检查记录。
4. 固定版本和导出格式获取内容，记录导出过程、文件清单、哈希与来源元数据。导出未就绪、限流或失败按任务状态恢复，不提前发布。
5. 执行图像、标签和数据划分检查，结合语义抽检决定能否发布。
6. 发布后供人工与业务 Agent 查询、筛选和下载；新批次失败时保留上一可用版本并说明陈旧情况。

项目/版本枚举与固定版本导出有官方支持，但周期、去重、质量与发布由中台实现。[项目和版本](https://docs.roboflow.com/platform/workspaces/list-workspaces-and-projects)、[版本导出](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data)

### 需要明确的限制

- 公开可见不等于可随意商用或再分发；逐数据集保存许可及用途约束，未知许可先保持候选状态。[许可说明](https://docs.roboflow.com/datasets/universe/universe/find-a-dataset-on-universe)
- 常规版本导出面向训练，可能压缩图片、规范类别名及包含预处理/增强。应标为“上游加工快照”。中台保存的是实际取得的源响应/文件，不能宣称得到原始无损采样。原图获取权限与可用性逐集验证。[导出行为](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data)
- Fork 是复制到自己的项目，不是持续跟随上游的订阅。只有要在 Roboflow 内编辑标注时才考虑，不能替代版本检测。[Fork](https://docs.roboflow.com/datasets/universe/universe/fork-a-universe-dataset)
- Health Check 可辅助检查数量和分布，也可能返回缓存报告；记录生成时间。它不能证明每个框、掩膜或类别的语义正确。[Health Check](https://docs.roboflow.com/datasets/versions/dataset-health-check)
- 来源检查时间、版本发布时间、实际采样期间分别记录。作者停止更新、未生成新版本、删除内容或授权变化都需要状态和处置规则；中台无法保证上游永久更新。

### 图片发布的最低验证范围

文件可解码、图像与标注引用一致、类别映射可解释、坐标/掩膜符合格式、split 文件可重现、训练与验证/测试中的完全重复可识别；近重复和标签语义按风险抽检。空标注可能是合法背景样本，按数据任务规则判断。

平台保留图片和标注本体及数据划分；RAG 可检索数据集说明，但不能代替视觉样本筛选、数据集下载和后续训练数据交付。

## A 能否成为可靠的数据中台

**可以作为建设路线，但当前还不能称为已验证可靠的中台。** A 是组合成熟组件、建设必要业务核心的产品方案，不是安装几个库便完成的平台。更换 harness 只能改善 Curator，不能补齐数据生命周期。

修订后的 A 为：

`React/TypeScript/Vite + FastAPI + Deep Agents SDK（基于 LangGraph）+ Dagster + Docling + PostgreSQL/pgvector + 独立资产存储 + 官方 API/HF/Roboflow 等连接器`

7 个模块仍按当前设计划分；KEI 自有核心负责来源、订阅、资产、版本、权限、质量发布与交付契约。研究、调度、解析和通用存储复用成熟项目。

继续优先 A 的理由是：当前要提供面向人和多赛道 Agent 的统一多模态产品，尚未出现大量存量数仓治理需求。B（CKAN）和 C（OpenMetadata）可以减少各自擅长领域的开发，但同样需要补上内容版本、多模态质量、权限联动及 Agent 集成；它们不会自动保证更高数据质量。

A 的风险也更直接：需要自行完成资产业务核心，工程、测试和长期运维投入较高。团队投入、数据规模、来源预算、部署资源与可用性目标仍未明确；现有信息不足以给出工期、容量或月费用承诺。若团队无法维护这些核心，优先重评 B，而不是继续扩展自研范围。

## 如何将建议变成有证据的定版

| 验证范围 | 必须见到的证据 |
|---|---|
| 文本、表格、图片各一条完整链路 | 发现/准入→固定源版本→加工→检查→发布→查询/下载，所有结果可追溯 |
| 持续更新 | 文本修订、表格历史改值、Roboflow 新版本可发现；无变更不重复发布 |
| 中断与重跑 | 在获取、加工和发布前后终止进程，恢复后不丢版本、不重复发布、不出现半成品可见 |
| 质量和撤回 | 坏批次被阻断，旧可用版与陈旧状态明确；权限撤销/来源撤回在查询、检索、下载中生效 |
| Harness | 同模型、同工具、同任务比较 Deep Agents 与最小循环的结果、证据、费用和耗时；记录失败案例 |
| Agent 隔离 | 项目间文件/记忆/工具不能越权；取消、超时、预算与并发限制真实生效 |
| 可运维性 | 备份恢复、索引重建、规则/依赖固定版本和升级回归完成；告警能定位失效来源 |

先确定上述证据与样本，再依据实际目标设通过阈值。没有这些验证报告时，文档中的“推荐 A”始终是架构判断，不写为生产可靠性结论。

## 本轮明确没有完成的事

没有安装业务运行依赖、创建业务模块、下载行业数据、运行采集、部署服务或执行产品测试。两个技能包安装与协作文档完成情况见 [协作当前状态](../collaboration/CURRENT_STATE.md)。
