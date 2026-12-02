# M6.2 缺口调查、来源准入与受控获取

2026-12-01。承接已验收的 [M6.1 多轮对话与已有数据检索](m6-1-spec.md)（`M6.1/candidate-01`，[最终复核](m6-1-final-review.md)）及 Wave 0 路径/环境基线（`codex/m3-processing`）。当已有已发布数据无法满足需求（无结果或覆盖/期间缺口）时，Curator 执行只读外部候选调查，经明确两步授权（来源准入 → 受控获取）复用 M4/M1/M3 既有获取、质检与发布链路，在对话与业务 Agent 双入口中持久化追踪长任务进度，**严格在正式发布后交付固定证据**。

[M6 总范围与原型](spec.md) · [M6 对话原型](../../../../design-demos/m6-curator/index.html) · [Harness 与平台边界](../../../decisions/0001-harness-and-platform-boundaries.md)

---

## 1. 范围与边界

### 纳入范围
1. **只读缺口调查与多候选对比（零写入）**：
   - 当 `CuratorEvidence.resolve()` 返回 `no_results` 或 `partial`（存在覆盖/期间缺口）且用途未被拦截（`purpose != "external"`）时，触发受控外部来源调查。
   - 调查范围限定于平台既有三类受控连接器家族：**官方 HTTP**（`official.py` 受控目录，含机构、覆盖、许可、时效、质量风险、成本与可扩展注册表）、**Hugging Face 数据集**（只读仓库/文件元数据检查）与 **Roboflow Universe**（已配置凭据时的只读项目/版本元数据检查，保留“上游加工快照”说明），并可纳入本仓已登记但尚未准入或未订阅的候选来源用于对比。不引入无约束全网爬虫。
   - 返回结构化 `InvestigationResult`（多候选对比：机构/来源、连接器类型、来源地址、目标规格、覆盖范围、许可及验证状态、时效、质量风险、成本说明、推荐标记、阻断项）及绑定当前需求与候选集合的 `proposal_sha256`（若后续修改主题/期间/用途，旧提案自动失效返回 `409`）。
   - **调查与待授权阶段严禁写入** `sources`、`assets`、`subscriptions`、`subscription_checks`、`acquisition_tasks` 等任何业务表。
2. **两步显式授权与受控写入（复用 M1/M4 规则）**：
   - **调用方能力控制**：`curator_access.py` 向后兼容扩展 `curator-access.json`（保留旧格式完全可用）；Portal 会话默认可发起人工确认，业务 Agent 调用方需在宿主配置中显式授予 `allow_admit` / `allow_acquire` 才可执行写确认，无权限返回 `403` 且零写入。
   - **动作一：确认来源准入（`POST /api/v1/curator/tasks/{task_id}/admit`）**：校验调用方、归属、授权、用途（`external` 拦截）、`proposal_sha256`、`step_id` 幂等与候选无硬许可阻断；幂等复用或通过 `Catalog` 创建并批准对应 `Source`（记录 `license_name` 与 `usage_notes`）；持久化进入 `source_admitted` 状态，**此时仍不创建订阅或获取任务**。
   - **动作二：提交受控获取（`POST /api/v1/curator/tasks/{task_id}/acquire`）**：再次核验已准入 `Source` 当前仍 `approved_for_use` 且许可非空（若中途撤权返回 `409` 且零写入）；使用由 `(task_id, candidate_id, proposal_sha256)` 派生的确定性幂等键调用现有 `Subscriptions.create()` 与 `Subscriptions.create_check()` 创建或复用资产、订阅与检查任务，并将关联 ID 持久化到 PostgreSQL（**不依赖进程内存 `asyncio.Task`**）。重复提交或进程重启后恢复绝不重复创建任务。
3. **长任务持久化进度追踪与质量门禁交付**：
   - `GET /api/v1/curator/tasks/{task_id}`（`get_data_task`）保持严格只读，实时聚合关联的 `Source / Subscription / SubscriptionCheck / AcquisitionTask / AssetVersion / ProcessingRun / DerivedRelease / PublicationEvent` 状态，输出明确阶段（`awaiting_admission` / `source_admitted` / `queued_check` / `checking` / `check_failed` / `discovered` / `acquiring` / `acquisition_failed` / `pending_quality_review` / `quality_blocked` / `published_deliverable` / `cancelled`）与具体原因。
   - **质量与许可硬门禁**：在获取失败、原件隔离、未通过质量检查、未正式发布、来源许可撤销或用途改为 `external` 时，绝不提前交付数据或返回 `evidence_url`，必须保留明确阻断原因；仅当对应原件版本或派生发布通过现有发布规则正式发布后，`get_data_task` 自动解析并返回固定 M5 证据与可校验下载的 `evidence_url`。
   - **取消与失败回查**：`POST /api/v1/curator/tasks/{task_id}/cancel/{step_id}` 支持取消进行中的查询或待确认/待获取的 Curator 任务，保留审计记录供后续回查。
4. **多轮对话历史持久化**：
   - 在 PostgreSQL `curator_tasks`（迁移 `0010_curator_acquisition.py`）持久化结构化轮次摘要 `turns`，刷新 Portal 页面后完整恢复多轮对话、候选对比、准入/获取状态与进度卡片。
5. **双入口对齐（Portal + 真实父 Agent）**：
   - Portal 前端（`CuratorPage`）沿用 8898 银墨灰与 [M6 对话原型](../../../../design-demos/m6-curator/index.html) 补齐：桌面双栏（对话区 + 右侧“当前需求 / 获取任务”摘要栏，窄屏自动收纳）、欢迎页快捷示例、候选来源对比卡、来源准入确认卡、提交获取确认卡、获取任务进度卡（含刷新进度及直达获取/加工/资产页面深链），并在 `App.tsx` 增加轻量 `ErrorBoundary`。
   - 业务 Agent 工具集（`backend/src/kei/agents/curator_tools.py`）保持 `request_data` / `get_data_task` 向后兼容，新增受控确认与取消工具函数（`admit_data_source` / `submit_data_acquisition` / `cancel_data_task`），并定义对应 `FUNCTION_TOOLS` schema。

### 架构与 Harness 取舍说明
- 延续 M6.1 的**确定性 PostgreSQL 持久状态机 + 有界 OpenAI-compatible 规划器**实现后端核心，确保零写入门禁、重启恢复、幂等性与预算控制由服务强制执行，不在主后端提前引入重型 SDK 耦合；对外暴露标准 `FUNCTION_TOOLS` 与 HTTP 契约，保持与外层 Deep Agents / LangGraph 宿主的完全兼容。

### 不在本步范围
- 不引入无约束全网网页爬虫或自动绕过人工审核自动发布。
- 不改变既有 M1/M3/M4 质量规则与发布门禁；加工队列自动调度、生产多用户认证、Docker/K8s 部署归后续阶段。

---

## 2. 必测验收矩阵（M6.2）

| ID | 完成条件 |
|---|---|
| `investigation` | 面对缺失或过期需求时，Curator 返回结构化外部候选对比（含机构、覆盖、许可、时效、质量风险、成本与 `proposal_sha256`）；条件或用途变化后旧提案返回 `409`；**调查与待授权阶段数据库零业务写入**。 |
| `authorization` | 两步显式确认（`admit` → `acquire`）均校验调用方权限、项目归属、用途与来源许可；无授权返回 `403` 零写入；准入后若撤销许可，`acquire` 返回 `409` 零写入；`external` 用途拦截生效。 |
| `acquisition_lifecycle` | 真实走通至少一条受控外部来源的**发现 → 准入 → 受控获取 → 质量发布 → 固定证据交付**全链路（含未发布/质检失败/撤权/撤回时的阻断原因，绝不提前交付）。 |
| `idempotency_recovery` | 重复提交 `admit` / `acquire` 只创建唯一来源、订阅与检查任务；后端重启后通过 `get_data_task` 完整恢复任务、轮次历史与获取进度且不重复建单；取消与失败可回查。 |
| `entrypoints` | Portal 与真实父 Agent（function calling）分别实测 M6.2 完整受控获取链路，验证先返回任务编号、待授权零写入、授权后追踪直至质量发布交付；记录两层模型总调用次数、耗时与 token/费用字段，并与直接 M5 查询对照。 |
| `regression_ui` | 隔离 `55433/kei_curator_test` 全量 pytest、Ruff、format、mypy 全部通过；前端 `lint / test / build` 通过；DeepSeek 实际调用 `dsh-browser-cdp` 检查桌面（1440px）与窄屏（390px / 320px）的对比卡、准入确认、获取追踪、右侧栏收纳、刷新恢复、键盘交互与无横向溢出，亲自查验截图。 |

---

## 3. 角色与验收门禁（Mode A `--worktree current`）

1. **后端开发**：GPT (`codex`) 完成迁移 `0010`、契约、调查与受控获取服务、双入口工具、后端测试与 `frontend/openapi.json` 导出，完成隔离 `55433` 自检。
2. **前端开发**：Gemini 完成 OpenAPI 类型生成、`CuratorPage` 扩展与 `ErrorBoundary`、前端工程自检，固定候选范围。
3. **独立验收（READ-ONLY）**：按本轮三端编排授权，由 **DeepSeek (`dsh`)** 执行全量矩阵与 `dsh-browser-cdp` 真机视觉验收，证据落 E 盘。
4. **技术复核与终审**：GPT (`codex`, READ-ONLY) 完成前端改动与测试报告的代码级技术复核；Gemini 结合真实截图完成审美与门禁终审。全部通过后按授权拆分中文提交并推送 `origin codex/m3-processing`。
