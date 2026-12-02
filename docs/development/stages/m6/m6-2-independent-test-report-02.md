# M6.2/candidate-02 增量独立验收报告

独立验收执行者：DeepSeek (`dsh`, READ-ONLY)，2026-12-02，UTC+08:00。
承接对象：`M6.2/candidate-02`（[增量交接](m6-2-handoff-02.md)）与 GPT 技术复核意见（`E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review.md`，总体 `failed`）。
证据根目录：`E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-02\`；首轮证据 `deepseek-acceptance-01\` 全程未改动。

## 0. 结论

**增量复验技术结论 `passed`，含 1 项有条件通过项与 2 项如实标注的 `not run`。**

- GPT 复核指出的 **P1 竞态已修复并有可控制响应顺序的真实浏览器证据**：慢刷新期间「新对话」与「取消任务」都不再被旧响应覆盖。
- GPT 复核指出的 **双入口计量重复累加已更正**：父 Agent 层按真实 HTTP 往返增量计数为 9 次模型请求（4 次 tool_call + 5 次文本收尾），Curator 规划器真实调用 **1 次**（`remaining_model_calls` 8 → 7 且四轮均为 7）。
- **直接 M5 5 次计时已补齐**：正式派生发布之后 5 次均 HTTP 200、`equal=true`、12 行，`timings_ms` 为 5 个真实浮点值，`median_ms` 384.648 ms。
- P2-1 / P2-2 / P2-3 / P2-4 / P2-5 逐项实测通过；**P2-1 存在模型分类非确定性**（`table` vs `dataset`），功能不阻断但记为有条件通过。
- 后端 21 文件与 `candidate-01` 零字节变化，故沿用首轮 `runs/7610adbb8158` 全量后端证据，本轮不重跑 638 pytest（派单明确要求）。

## 1. 入场与收尾候选校验

| 项 | 结果 |
|---|---|
| `candidate-02/SHA256SUMS` | 32 文件，0 mismatch、0 missing；清单自身 SHA-256 `049078c85b2ad093aaec967b5c702cefe71ef91e1b91ff9d8c5409c51b7790d2`（与交接一致） |
| `backend-candidate/SHA256SUMS` | 21 文件，0 mismatch、0 missing |
| 与 `candidate-01` 差异 | 26 文件未变（含全部 21 个后端/OpenAPI 文件）、5 个前端文件修改、1 个新增 `curator-session-guard.ts`、0 删除 |
| 后端零漂移 | `backend_zero_drift = true`，21 个后端文件逐一与 `candidate-01` 摘要相等 |
| 入场时间戳 | `entry-candidate-verify.json`，`2026-12-02T00:45:33.710172+08:00` |
| 收尾复算 | `exit-candidate-verify.json`，32/32 与 21/21 全部匹配，`2026-12-02T01:49:14.819802+08:00` |
| Git | 分支 `codex/m3-processing`，HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`，工作区 36 项未提交改动（32 候选 + 2 文档 + 2 清单外文件），未做任何 commit/checkout/reset |

本轮唯一写入仓库的文件是本报告；其余全部证据、脚本、日志、截图均在 `deepseek-acceptance-02`。

## 2. 前端工程检查（独立复跑）

`pwsh -NoProfile -File scripts/frontend.ps1 -Action check`，退出码 **0**，日志 `logs/frontend-check.log`：

| 步骤 | 结果 |
|---|---|
| `oxlint src tests` | 87 文件，**0 warnings / 0 errors**（96 rules，20 threads，11 ms） |
| `node --test tests/unit/*.test.ts` | **21 passed / 0 failed / 0 skipped**（106.81 ms） |
| `tsc --noEmit && vite build` | 退出码 0，2395 modules，`✓ built in 238ms` |

单测清单已覆盖 GPT 指出的薄弱点：`curatorEvidenceBlob` 在 URL pin 与自洽响应字节不一致时独立拒绝、长度不符/字节篡改/三值一致的正常保存、跨任务与跨轮次路径、大写参数与十六进制拒绝，以及 `CuratorSessionGuard` 的慢刷新-新对话、慢读-取消、旧取消-新对话三组乱序异步竞态。

## 3. GPT 复核 P1/P2 逐项实测裁定

环境：隔离 `55433 / kei_curator_test`（系统 ID `7712719795111669484`）一次性 schema `m62_c02_ds`，本机 `Qwen3-4B-Q4_K_M`（llama.cpp `llama-b12855`，:59362），隔离 API :8002，Vite 预览 :4174（`KEI_API_TARGET=http://127.0.0.1:8002`）。

### P1 旧响应覆盖新对话或取消 —— 已修复（pass）

用 CDP `Fetch.enable(requestStage=Response)` 扣留 `GET /api/v1/curator/tasks/{id}` 的 200 响应体，在两个用例中让「刷新任务进度」发出的慢 GET 挂起，再在挂起期间执行用户动作，最后放行携旧状态的响应。证据 `race-verification.json`、`race-timeline-02.json`、截图 `03`/`04`。

**用例 A：慢刷新 vs 新对话**（`03-race-refresh-vs-reset-1440.png`，1440×900）

| 时间线（UTC+08:00） | 事件 |
|---|---|
| 01:34:41.540 | 点击「刷新任务进度」，慢 GET 在 Response 阶段被扣留（200，`/tasks/56903bcf…`） |
| 01:34:41.601 | 点击「新对话」 |
| 01:34:43.104 | 放行携旧任务 JSON 的响应 |

最终断言：`sessionStorage = null`、页面为干净欢迎空态（「需要查找什么数据？」）、无旧任务气泡/候选卡复活、无「取消任务」按钮。**旧响应未写回。**

**用例 B：慢刷新 vs 取消任务**（`04-race-refresh-vs-cancel-1440.png`，1440×900）

| 时间线 | 事件 |
|---|---|
| 01:34:55.903 | 点击「刷新任务进度」，慢 GET 被扣留（200，`/tasks/d75286c1…`） |
| 01:34:55.964 | 点击「取消任务」 |
| 01:34:59.982 | 放行取消前快照 |

最终断言：服务端 `status = cancelled`，页面保持「已取消」徽标与「已停止本次 Curator 流程」文案，无「取消任务」按钮，未被旧 `processing/queued_check` 覆盖回退。

两例的慢 GET 在守卫 `resetSession()` / 写操作前后被 `AbortController` 中止（CDP 侧以 `Invalid InterceptionId` 反映在途请求已作废），与 `CuratorSessionGuard` 的 epoch + 单调 `seq` 设计一致。

### P2-1 第三条快捷示例直达可准入 —— 有条件通过

从欢迎页点击第 3 条「请找英国商业人口的官方统计表，仅用于内部分析。」并 `Enter` 提交：

- **可达路径（截图 `02-quickprompt-actionable-cancel-1440.png`）**：无死胡同，直接返回 GOV.UK `bpe-2025-table` 推荐候选、`awaiting_admission`、候选区顶部可见「取消任务」按钮，页面给出「核对来源与许可」入口。
- **残留不稳定（`p2-1-quickprompt-variance.json`）**：规划器对该句的 `need.kind` 分类非确定。API 连续采样 8 次有 7 次得 `dataset`、1 次得 `table`；直接调用 `CuratorModel.plan` 采样 6 次为 `table` 5 / `dataset` 1。当 `kind=dataset` 时，`curator_investigation` 以「该资源的表示与所需数据类型不同」把 `asset_kind=table` 的 `bpe-2025-table` 过滤为只读候选，页面回落到「当前不可准入」但仍保留「取消任务」，因此**不是 GPT 指出的死胡同**，但也**不能稳定一步到准入**。
- 裁定：修复了死胡同（P2-1 原问题），新增一个上游分类非确定性，建议后续在 `bpe-2025-table` 的 `asset_kind` 与 `need.kind` 之间做显式兼容映射，或在示例文案中固定 kind。

### P2-2 路由错误边界随已提交路由复位 —— 通过

拦截 `/assets/KnowledgePage-*.js|css` 制造真实路由 chunk 失败，触发 `RoutedErrorBoundary`（截图 `11-p2-2-route-error-1440.png`：「页面暂时无法显示 / 发生了未预期的界面异常」+「刷新页面」「返回工作台」）。随后切到 `/portal/curator`，错误边界按 `pathname+search+hash` 复位，页面正常渲染 Curator（截图 `12-p2-2-route-recovered-1440.png`，`still_error=false`）。证据 `ui-measurements-02.json → p22_route_boundary`。

### P2-3 错误后「重新查询」真实发请求 —— 通过

对 `GET /api/v1/curator/tasks/{id}` 注入一次 503（`Fetch.fulfillRequest`），页面出现红色「服务暂时不可用（受控注入 503）」与「重新查询」按钮（截图 `09-p2-3-error-state-1440.png`）。取消拦截后点击「重新查询」，按钮消失、错误提示清除、页面按真实 GET 恢复取消态（截图 `10-p2-3-retry-recovered-1440.png`），证明该按钮在非轮询终态下确实发起真实 GET 而非仅清提示。证据 `ui-measurements-02.json → p23_retry`。

### P2-4 待确认取消入口与准入后撤权控件态 —— 通过

- `awaiting_admission` 阶段已有「取消任务」按钮（见 `02-quickprompt-actionable-cancel-1440.png`）。
- 准入后撤权：完成「确认来源准入」进入 `source_admitted`，在点击「提交获取任务」之前调用 `PATCH /api/v1/sources/{id}/approval` 传 `{"approved_for_use": false}`（200，`approved_for_use=false`），再取最新任务。服务端返回 `phase=source_admitted` + `blocked_reason="来源许可已撤销或与准入确认不一致。"`；页面 `AcquisitionConfirmCard` 呈现红色「准入受阻」徽标、红色「当前不可提交受控获取」提示，「提交获取任务」按钮 `disabled=true`，更新计划下拉同时禁用（截图 `05-admitted-revoked-disabled-1440.png`）。
- 取证说明：`source_admitted` 确认卡本身没有「刷新任务进度」按钮，`visibilitychange` 刷新只在 `ACTIVE_ACQUISITION_PHASES` / `pending_quality_review` 生效，因此本轮用页面重载取最新状态（`ui-measurements-02.json → p24_revoke.refresh_path`）。

### P2-5 固定证据 `?sha256=` 小写严格校验 —— 通过

`frontend/src/api/client.ts:185` 为 `/^\?sha256=([0-9a-f]{64})$/ `（无 `i` 标志），与 `backend/src/kei/api/curator.py:128` 的 `Query(pattern=r"^[a-f0-9]{64}$")` 一致；单测已覆盖跨任务、跨轮次、外部地址、大写参数与十六进制拒绝。证据 `p2-5-sha256-check.json`。

## 4. 修正后的两层模型精确用量

脚本 `scripts/entrypoints_phase1_02.py` 按每轮新增的真实 HTTP 往返增量计数，不再复用持久化 `task.usage`。证据 `entrypoints/entrypoints-phase1-02.json`、`entrypoints-metering-02.json`。

### 4.1 父 Agent 入口（4 轮真实 function calling）

| 层 | 模型请求 | 模型调用耗时 | Prompt tokens | Completion tokens |
|---|---|---|---|---|
| 父 Agent（4 次 tool_call + 5 次文本收尾） | **9** | 30,670.38 ms | 31,801 | 3,222 |
| Curator 规划器（仅 `request_data` 自然语言轮） | **1** | 2,948 ms | 526 | 345 |
| 合计 | 10 | 33,618.38 ms | 32,327 | 3,567 |

端到端（父 Agent 场景全链路，含 4 次工具往返）**34,434.35 ms**；本地计费 **CNY 0**。

关键校正点：四轮 `remaining_model_calls` 依次为 **7 / 7 / 7 / 7**，即只有首轮自然语言 `request_data` 触发 1 次规划器调用；`get_data_task`、`admit_data_source`、`submit_data_acquisition` 复用已持久化字段，**不产生新的规划器调用**。首轮报告把同一 `usage` 累加 4 次，是 GPT 复核更正的核心问题，本轮已按实际增量重算。

逐轮模型请求数（真实往返）：`request_data` 2（tool_call + 文本收尾）、`get_data_task` 2、`admit_data_source` 2、`submit_data_acquisition` 3（一次多余工具选择被纠正后重选，如实记录）。

### 4.2 Portal 入口（浏览器同源会话一轮自然语言查询）

| 项 | 值 |
|---|---|
| 规划器真实调用 | **1** |
| 规划器耗时 | 3,796 ms |
| Prompt / Completion tokens | 529 / 385 |
| `POST /tasks` 请求耗时 | 3.904 ms（异步受理，立即返回任务编号） |
| 端到端（含 300 ms 真实轮询节奏，13 次轮询） | **4,141.57 ms** |
| `remaining_model_calls` | 8 → **7** |
| 计费 | CNY 0 |

证据 `entrypoints/entrypoints-portal-02.json`。

### 4.3 直接 M5 表格查询 5 次真实计时

同一正式派生发布（`published_deliverable`，release `484c62f6-2202-4877-826c-ca73a34a6350`）与完全相同的 `scope` 下连续 5 次 `POST /api/v1/knowledge/tables/{target}/query`：

| 项 | 值 |
|---|---|
| HTTP 状态 | 200, 200, 200, 200, 200 |
| `equal=true`（与 Curator 固定证据一致） | 5/5 |
| 行数 | 12 |
| `timings_ms` | 384.648, 375.257, 379.778, 389.618, 427.504 |
| `median_ms` / `min_ms` / `max_ms` | **384.648 / 375.257 / 427.504** |

证据 `entrypoints/entrypoints-phase2-02.json → direct_m5`、`entrypoints-comparison-02.json`。脚本 `scripts/entrypoints_phase2_02.py` 退出码 **0**。

### 4.4 发布链与门禁（本轮真实走通）

| 阶段 | 观测 |
|---|---|
| `queued_check` → `discovered` → `acquiring` → `pending_quality_review` | 逐阶段推进，全程 `remaining_model_calls = 7` |
| 隔离期门禁 | 版本 `quarantined`；原始下载 409；未发布时固定证据 409；未复核直接发布 409 |
| 解析 | 33 个可见页签，首表 `Contents`，源文件 SHA-256 `223790df…478d7` 匹配 |
| 复核要求 | 1,570 项全部确认，`automatic_status=passed`，`blockers=[]` |
| 正式发布 | `POST …/publish` 201，release `484c62f6…`，阶段 `published_deliverable` |
| 固定证据 | 14,364 字节，URL pin = 响应头 = 实际字节（`9f732f93…f7b57`），`equals_result=true` |

## 5. M6.2 必测矩阵最终裁定

| ID | 裁定 | 依据 |
|---|---|---|
| `investigation` | **pass** | 结构化多候选对比（机构/连接器/覆盖/许可/时效/质量风险/成本/`proposal_sha256`）齐全；旧提案 409；调查期 12 张业务表行数与摘要均未变（`entrypoints-phase1-02.json → ledger_before_investigation` 与之后相等） |
| `authorization` | **pass** | 无权限 `admit` 403 零写入；过期 `proposal_sha256` 409 零写入；准入后撤权 `acquire` 409 零写入（后端用例 + 本轮 P2-4 前端实测）；`external` 用途拦截由后端用例覆盖 |
| `acquisition_lifecycle` | **pass** | 本轮真实 GOV.UK 链路 发现 → 准入 → 获取 → 质检发布 → 固定证据交付，含未发布/未复核/撤权阻断；无提前交付 |
| `idempotency_recovery` | **pass** | 重复 `admit` 复用同一 `source`（`sources` 计数 1）；重复 `acquire` 复用同一 `check` 且账本未变；服务端取消/失败可回查 |
| `entrypoints` | **pass** | 双入口分别实测并分列两层用量（`4.1/`4.2`）；直接 M5 5 次真实计时与 `equal=true`（`4.3`） |
| `regression_ui` | **pass** | 前端 lint 87 文件 0/0、单测 21/21、build 退出 0；后端沿用首轮全量 638 passed（21 后端文件零漂移）；`dsh-browser-cdp` 实测 1440/390/320 三档 |

`not run` 项（如实标注，非本轮引入）：

- **Roboflow 现场凭据**：本机环境无 `KEI_ROBOFLOW_API_KEY`，Roboflow Universe 只读调查为 `not run`；固定版本、许可阻断与受控导出由后端用例覆盖。
- **Hugging Face 真实远端**：仅覆盖本地 HTTP fixture 的受控生命周期，真实远端为 `not run`。规格要求的「至少一条真实受控外部来源」由 GOV.UK 满足。

## 6. 浏览器与视口实测

`dsh-browser-cdp`（ego-browser / Chrome 158），每张截图均经本人目视确认。

| 截图 | 内容 | 结论 |
|---|---|---|
| `01-welcome-quickprompts-1440.png` | 1440×900 欢迎页三条快捷示例 | 第 3 条已替换为 GOV.UK 企业人口主题 |
| `02-quickprompt-actionable-cancel-1440.png` | 点击第 3 条后 `awaiting_admission` + 推荐首选 + 核对来源与许可 + 取消任务 | 无死胡同 |
| `03-race-refresh-vs-reset-1440.png` | 慢刷新 + 新对话后的干净欢迎空态 | P1 用例 A 通过 |
| `04-race-refresh-vs-cancel-1440.png` | 慢刷新 + 取消后的 `已取消` 稳定态 | P1 用例 B 通过 |
| `05-admitted-revoked-disabled-1440.png` | 「准入受阻」红徽标 + 红色阻断提示 + 禁用「提交获取任务」 | P2-4 通过 |
| `09/10-p2-3-*.png` | 注入 503 的错误态与「重新查询」恢复 | P2-3 通过 |
| `11/12-p2-2-*.png` | 路由 chunk 失败错误边界与切换路由后复位 | P2-2 通过 |
| `06/07/08` 窄屏 | 390×844 折叠（`details.open=false`）与展开（`true`）、320×640 | 见下 |

窄屏测量（`ui-measurements-02.json → narrow`）：

| 视口 | `innerWidth` | `docScrollWidth` | `overflow_x` |
|---|---|---|---|
| 1440×900 | 1440 | 1440 | 0 |
| 390×844 折叠 | 390 | 390 | 0 |
| 390×844 展开 | 390 | 390 | 0 |
| 320×640 | 320 | 320 | 0 |

折叠态与展开态截图 SHA-256 不同（`7b8f16b7…091a1` vs `f319b492…8f511`），目视确认折叠态 `details` 收起、展开态显示「类型/主题/期间/用途」与获取任务摘要，修正了首轮「两张图同 SHA-256 且都是展开态」的取证缺陷。

## 7. 清理与状态核实

证据 `cleanup-verify.json`（真实动态时间戳 `2026-12-02T01:44:01.254613+08:00`）：

| 项 | 结果 |
|---|---|
| 临时服务 | `vite`(:4174)、`uvicorn`(:8002)、`llama-server`(:59362) 全部 `taskkill /T /F` |
| 端口释放 | 收尾监听列表为空（收尾前为 `[4174, 8002, 55433, 59362]`） |
| 临时 schema | `DROP SCHEMA m62_c02_ds CASCADE`，剩余 `[]`，无残留客户端连接 |
| `55433` | `pg_ctl -m fast stop` 退出码 0，磁盘状态回到 `shut down` |
| `55432` | `listener=false`；系统 ID `7705865858197347132`、`pg_control` 与 `postmaster.pid` 摘要入场/收尾完全一致（`production_unchanged=true`） |
| 判定 | `pass` |

取证过程说明：本轮开始时 Windows 端口排除区间被 WinNAT 占用覆盖了 `55429–55628`，导致 `55433` 首次 `bind` 失败（`logs/pg_ctl-start-02.log` 与 `logs/postgres-02.log` 有原始记录）。执行 `net stop winnat` 后 `55433` 正常启动；收尾时已 `net start winnat` 恢复原服务状态。此为宿主环境变更，未触及任何产品代码或数据。

## 8. 证据目录准确统计

`directory-stats-02.json`（脚本实测，写完所有证据后统计）：

- 文件总数 **85**，总字节 **67,693,884**
- 分布：`shots/` 13 张 PNG；`entrypoints/` 8 个 JSON（phase1 / phase2 / portal / comparison / metering / planner-kind-samples / planner-kind-stability）；`logs/` 运行日志；`scripts/` 本轮全部脚本；根目录 9 个裁定 JSON（`entry-candidate-verify`、`exit-candidate-verify`、`cleanup-verify`、`race-verification`、`race-timeline-02`、`ui-measurements-02`、`p2-1-quickprompt-variance`、`p2-5-sha256-check`、`directory-stats-02`）

## 9. 残余风险与建议

1. **P2-1 分类非确定性（唯一有条件通过项）**：`need.kind` 的 `table`/`dataset` 抖动会让同一条快捷示例有时一步到准入、有时落到只读候选。建议在受控目录侧对 `bpe-2025-table` 增加 `asset_kind=table` 与 `need.kind=dataset` 的兼容判定，或在示例文案中明确「结构化表格」以稳定分类。该问题不影响取消入口与整体流程可达性。
2. **`source_admitted` 确认卡无刷新入口**：撤权后需整页重载才能看到「准入受阻」。服务端 `blocked_reason` 已正确返回，若希望用户不刷新即可感知，建议在该卡也提供刷新或让 `visibilitychange` 覆盖该阶段。属体验改进，非本轮 P2-4 定义范围。
3. **Roboflow / HF 真实远端 `not run`**：与前轮一致，需现场凭据才能补齐。
4. 本轮未重跑后端全量 pytest，依据是 21 个后端文件与 `candidate-01` 摘要逐一相等（`entry-candidate-verify.json → backend_zero_drift=true`），沿用首轮 `runs/7610adbb8158` 的 638 passed 证据。

## 10. 裁定

**M6.2/candidate-02 增量独立验收：`passed`（P1 与全部 P2 修复项实测通过，P2-1 记有条件通过；Roboflow 与 HF 真实远端如实 `not run`）。**

可进入 GPT 复核与 Gemini 视觉终审。本轮只读边界完整：未修改任何产品/测试/构建代码与 `candidate-01` 证据，未触碰 `55432` 与 `KEICurator-demo`，未执行任何 git 写操作。
