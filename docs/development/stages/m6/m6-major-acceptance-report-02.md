# M6 大阶段增量独立复验报告 · M6/candidate-02

- **日期**：2026-12-02
- **执行者**：DeepSeek（`dsh`）— 独立只读测试与真实浏览器验收
- **对象**：`M6/candidate-02`（40 文件，清单 SHA-256 `582aef70f1610b1cd5a6828939510e8b5696f7e5267e9316c9d33a8810aaf0cc`）
- **分支与 HEAD**：`codex/m3-processing` @ `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`
- **上一轮裁定**：GPT `needs_fix_before_human_review`（阻塞项 SPX-1、SPX-2；建议顺带 S-1 与 4 处口径校正）
- **证据目录**：`E:\Codex存储\KEICurator-m6-major\deepseek-major-02\`
- **写入范围**：仅本报告与本证据目录；未改动任何其他仓库文件，未执行任何 git 写操作，未触碰 `55432` 与 `KEICurator-demo`。

## 0. 结论摘要

| 项目 | 结果 |
|---|---|
| 冻结清单入场/收尾 | 40/40 相符，**0 mismatch / 0 missing**，清单 SHA-256 前后一致 |
| 相对 `candidate-01` | **新增 2 + 修改 10 + 未变 28**，与交接文档完全一致 |
| 后端工程回归 | `ruff check` / `ruff format --check`（124 文件）/ `mypy`（61 源文件）全部退出 0；**pytest 672 passed / 0 failed / 0 skipped** |
| OpenAPI | `create_app().openapi()` 的 LF JSON 与 `frontend/openapi.json` **逐字节一致**（219,596 字节，SHA-256 `3d20b25b…0a45`） |
| 前端工程回归 | `oxlint` 87 文件 0 warning / 0 error；`node --test` **29/29 passed**；`tsc --noEmit && vite build` 退出 0（2395 模块） |
| **SPX-1** | **阻塞已关闭**。缺失/陌生/受限/冲突许可全部阻断，`admit`/`acquire` 返回 409 或 422，业务表零写入；正向 OGL、HF CC0 准入与排队成功；旧持久化记录在 `acquire`/M4 衔接/进度交付三处被重验阻断 |
| **SPX-2** | **阻塞已关闭**。双入口在 `queued_check`（检查前/检查完成衔接前）、`pending_quality_review`、`published_deliverable` 追问进度均保留原 `step_id`/`check_id`/`subscription_id`，M4 衔接继续推进，发布前无证据，发布后固定 URL 三值一致 |
| **S-1** | EvidenceCard 改用 shadcn `Table`，`div[data-slot="table-container"]` 实测具备 `role="region"`、`tabIndex=0`、`aria-label="固定表格源行"`，键盘可聚焦、横向可滚动、多行换行、窄屏零溢出、固定证据可下载 |
| 真实父 Agent | 本机 Qwen3-4B 定向追问 **1 次实测**（2 次模型请求、3,967.84 ms、prompt 2,747 / completion 437 tokens、CNY 0） |
| 环境收尾 | `55433` 磁盘状态 `shut down`、临时 schema 已回收、临时端口全部无监听、`55432` 前后指纹完全一致 |

**总判定：SPX-1 与 SPX-2 两项代码阻塞在本轮独立复验中均已关闭，S-1 收口达成，4 处口径已按要求校正。建议交人工审查。**

## 1. 入场/收尾零漂移与相对 candidate-01 的变化

### 1.1 入场与收尾复算

| 阶段 | 文件数 | 相符 | mismatch | missing | 清单 SHA-256 | 证据 |
|---|---|---|---|---|---|---|
| 入场 | 40 | 40 | 0 | 0 | `582aef70…0cc` | [entry-candidate-verify.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/entry-candidate-verify.json) |
| 收尾 | 40 | 40 | 0 | 0 | `582aef70…0cc` | [exit-candidate-verify.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/exit-candidate-verify.json) |

两次复算均为逐行读取 `SHA256SUMS`、对每个路径重算 SHA-256 并与清单比对；`manifest.json` 摘要同时记录在案。

### 1.2 相对 `M6/candidate-01`（38 文件）的精确变化

| 类别 | 数量 | 路径 |
|---|---|---|
| **新增** | 2 | `backend/tests/test_huggingface_acquisition.py`、`frontend/src/components/ui/table.tsx` |
| **修改** | 10 | `backend/src/kei/agents/curator_tools.py`、`backend/src/kei/modules/curator_acquisition.py`、`backend/src/kei/modules/curator_investigation.py`、`backend/src/kei/modules/curator_model.py`、`backend/src/kei/modules/curator_tasks.py`、`backend/tests/test_curator_acquisition.py`、`frontend/src/features/curator/CuratorPage.tsx`、`frontend/src/features/curator/EvidenceCard.tsx`、`frontend/src/features/curator/curator-session-guard.ts`、`frontend/tests/unit/curator-delivery.test.ts` |
| **未变** | 28 | 其余成员，含 `frontend/openapi.json` 与迁移 `0010_curator_acquisition.py` |

差异由脚本按路径集合与逐文件摘要计算，非人工抄录；`added`/`removed`/`modified`/`unchanged` 四个明细数组完整保存在两份核验 JSON 中。

## 2. 隔离 `55433/kei_curator_test` 工程回归

### 2.1 运行环境

- 隔离集群：`E:/Codex存储/KEICurator/.tmp/m5-1-20261127/isolated-postgresql/data`，系统 ID **`7712719795111669484`**（与 `55432` 的 `7705865858197347132` 明确不同，也与上一轮一致）。
- 一次性 schema：`m6major2_b376d9c03e52`（运行后已 `DROP SCHEMA … CASCADE` 并断言 `to_regnamespace` 为空）。
- 迁移：`alembic upgrade head` → `0010_curator_acquisition`；因本轮迁移文件相对上一轮未变，按任务书**不重复**做 0009↔0010 往返。
- 生命周期证据：[lifecycle.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/backend-run/b376d9c03e52/lifecycle.json)

### 2.2 实跑结果

| 检查 | 退出码 | 关键输出 | 日志 |
|---|---|---|---|
| `ruff check .` | 0 | `All checks passed!` | [ruff-check.log](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/backend-run/b376d9c03e52/ruff-check.log) |
| `ruff format --check .` | 0 | `124 files already formatted` | [ruff-format.log](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/backend-run/b376d9c03e52/ruff-format.log) |
| `mypy` | 0 | `Success: no issues found in 61 source files` | [mypy.log](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/backend-run/b376d9c03e52/mypy.log) |
| `pytest`（全量） | 0 | **672 passed / 0 failed / 0 skipped**（205.766 s） | [pytest.log](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/backend-run/b376d9c03e52/pytest.log) · [pytest.xml](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/backend-run/b376d9c03e52/pytest.xml) |

JUnit 解析结果：`tests=672 failures=0 errors=0 skipped=0`，`testcase` 节点计数同为 672，与开发方自检数值一致。

### 2.3 OpenAPI 逐字节一致

`create_app().openapi()` 以 `json.dumps(..., ensure_ascii=False, indent=2) + "\n"` 导出为 LF 字节流后与 `frontend/openapi.json` 比对：

- 导出 219,596 字节，SHA-256 `3d20b25b538c223fa9501d3826cd1a41c36adc824c157820ace8603f94ba0a45`
- 仓库文件 219,596 字节，SHA-256 同上
- `byte_equal=true`，两侧均无 CRLF
- 证据：[openapi-compare.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/openapi-compare.json) · [openapi-exported-lf.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/openapi-exported-lf.json)

### 2.4 前端工程回归

`pwsh -NoProfile -ExecutionPolicy Bypass -File scripts/frontend.ps1 -Action check` 退出码 **0**：

- `oxlint src tests`：**87 文件，0 warnings，0 errors**
- `node --experimental-strip-types --test tests/unit/*.test.ts`：**tests 29 / pass 29 / fail 0 / skipped 0**
- `tsc --noEmit && vite build`：成功，**2395 modules transformed**，`built in 236ms`
- 日志：[frontend-check.log](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/logs/frontend-check.log)

## 3. SPX-1 来源许可硬门禁实测

全部经**真实隔离 HTTP 入口** `http://127.0.0.1:8003/api/v1`（真实 `kei.bootstrap:create_app` + 隔离 schema）。陌生/受限许可场景使用本地可控 HF 上游夹具（`127.0.0.1:8021`，仅替换网络边界，产品代码未改），正向场景使用真实远端 GOV.UK 与 huggingface.co。

**账本口径**：`ledger_unchanged` 指在**被拒的 admit/acquire 尝试前后**对 `sources/assets/asset_versions/subscriptions/subscription_checks/subscription_check_attempts/acquisition_tasks/acquisition_attempts/processing_runs/processing_attempts/derived_releases/publication_events` 十二张业务表逐行 `to_jsonb` 摘要做快照对比；调查本身产生的合法 Curator 任务行不在该窗口内。

| # | 场景 | 候选许可 / 状态 | 阻断原因 | admit | acquire | 业务表 |
|---|---|---|---|---|---|---|
| A | 缺失许可 | `null` / `unverified` | 缺少已核实且适用于内部用途的许可 | 空许可 422；改填 MIT、CC0-1.0 均 **409** | **409** | 未变 |
| B | 陌生许可 `TBD` | `TBD` / `unverified` | 同上 | 原样 409；改填 MIT / Apache-2.0 / 内部授权 全部 **409** | **409** | 未变 |
| C | 陌生许可 `custom` | `custom` / `unverified` | 同上 | 原样 409；改填 MIT / Apache-2.0 / 内部授权 全部 **409** | **409** | 未变 |
| D | 受限 `All rights reserved` | `blocked` | 来源许可明确限制使用 | 原样/改填 MIT 均 **409** | **409** | 未变 |
| D2 | 受限 `proprietary` | `blocked` | 同上 | 原样/改填 MIT 均 **409** | **409** | 未变 |
| E | 上游/目录冲突 | `custom` / `blocked` | 缺许可 + 「上游声明与目录许可不一致，需要先核对。」 | 改填 MIT、原样均 **409** | **409** | 未变 |
| F | 人工改名绕过 | `unknown` / `unverified` | 缺少已核实且适用于内部用途的许可 | MIT / CC0-1.0 / OGL v3.0 / 内部授权 **全部 409** | **409** | 未变 |
| G | 旧提案（`proposal_sha256` 不匹配） | `cc0-1.0` / `verified` | 「当前调查提案已失效或用途未获授权」 | **409** | **409** | 未变 |
| H | **正向 GOV.UK OGL** | `Open Government Licence v3.0` / `verified` | 无 | **200** → `source_admitted` | **200** → `queued_check` | 正常写入 |
| I | **正向 HF CC0** | `cc0-1.0` / `verified`（真实远端 `scikit-learn/iris@0bda0ce8…`） | 无 | **200** → `source_admitted` | **200** → `queued_check` | 正常写入 |
| J | 准入后撤权 | OGL | 撤权后 `approved_for_use=false` | — | 撤权后 **409**，进度 `quality_blocked`，`blocked_reason="来源许可已撤销或与准入确认不一致。"`；恢复后 200 | 未变 |
| K | **已持久化旧记录重验（acquire/进度交付）** | 持久化 `custom` + 存储状态 `verified` | 进度 `quality_blocked`，`evidence_url=null` | — | **409**「所选候选不存在或当前存在准入阻断。」 | 未变 |
| L | **已持久化旧记录重验（M4 衔接）** | 同上 | `bridge_ready` **不含**该任务；`enqueue_discovered` 抛 `SubscriptionError(409, "Curator 授权已失效。")`；该订阅 `acquisition_tasks=0` | — | — | 该订阅未新增获取任务 |
| N | RF 现场固定响应 | — | — | — | — | **not run**（本机无 `KEI_ROBOFLOW_API_KEY`） |

证据：[spx1.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx1.json) · [spx1-m4-bridge.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx1-m4-bridge.json)

**RF 说明（诚实记录）**：本机未配置现场 Roboflow 凭据，`N_roboflow_fixed_response` 记 `not run`。受限许可、换名拒绝与固定版本行为由后端定向测试 `test_roboflow_metadata_candidate_pins_version_and_blocks_restricted_license`（在 672 项全量中通过）覆盖，不冒充现场调用。

## 4. SPX-2 双入口追问进度与范围变更实测

### 4.1 每个场景的独立任务 ID（严禁混拼）

| 场景 | 任务 ID | 入口 | 说明 |
|---|---|---|---|
| Portal 全状态追问 | `b86811ac-a5d2-4e83-969b-ddf78c8d499b` | Portal 会话 | `queued_check`→`discovered`→`acquiring`→`pending_quality_review`→`published_deliverable` 六阶段 |
| 父 Agent `request_data` 全状态追问 | `dbff68a0-5e81-4f54-8c12-f031e0557853` | `curator_tools.request_data` | 同上六阶段 |
| 双入口同任务交叉验证 | `b41f6861-79f4-4bd1-ac98-d597b786c904` | Portal + 父 Agent | 见 4.3 |
| 改月份（真实范围变更） | `1f1781a6-4eb1-4394-8bbd-66d4e7d977a8` | Portal | 2026-08 → 2026-09 |
| 改 `external` 用途 | `a8850c2d-5f99-4026-af26-e7b2fc251129` | Portal | 旧 step 下载 409 |
| 撤权 | `318a414e-46cf-4d9d-908c-b6e6a30c1b04` | Portal | 发布后撤权 |
| 撤回 | `ca3607c4-2580-4025-ae75-98004dd5efd7` | Portal | 发布后撤回 |
| 主动取消 | `94b125e7-d75f-410f-bf8e-cdeb3999ed1b` | Portal | 旧 step 下载 409 |
| 模型额度耗尽 | `8a255a6c-34b4-4e80-8d27-7b35df0f5f25` | Portal | 额度 0 时纯进度追问 |
| 解析失败 | `3ee1f222-cc37-4fb9-b3ca-e6051dfa30c7` | Portal | 规划器不可用 |
| 真实父 Agent（Qwen3-4B） | `46bbf3b8-0da2-42d1-b22b-716d542d414a` | 父 Agent | 单次定向追问 |

以上为**十一个不同任务**，任何两项均未拼成同一轨迹；每个任务的全部阶段快照分别保存在对应证据文件内。

### 4.2 Portal 与父 Agent 入口：六阶段追问结果

两个入口的任务各自独立，但结果一致（`spx2-portal.json` / `spx2-parent.json`）：

| 阶段 | 请求 | 观察到的 phase | 原 `step_id`/`check_id`/`subscription_id` | 说明 |
|---|---|---|---|---|
| `queued_check`（检查未跑） | 「任务进度怎么样」 | `queued_check` | 全部保留 | 追问未更换 step、未清空获取关联 |
| `queued_check`（检查已完成、M4 衔接前） | 同上 | `discovered` | 全部保留 | 状态由实时台账推导，非重置 |
| 衔接 tick 后 | — | `acquiring` | 全部保留 | M4 衔接继续推进 |
| 获取 tick 后 | — | `pending_quality_review` | 全部保留 | 原件已导入 |
| `pending_quality_review` | 「任务进度怎么样」 | `pending_quality_review` | 全部保留 | `evidence_url=null`；该 step 证据下载 **409**（发布前无提前证据） |
| 显式发布后 | 「任务进度怎么样」 | `published_deliverable` | 全部保留 | 固定 URL 带 `?sha256=`；三值一致；去参 URL **409** |

其他实测：

- **重复提交**：同一 `step_id` 连发两次 → 均 200 且 `id` 相同，不重复建单。
- **并发提交**：两个不同 `step_id` 并发 → 一个 200（`same_task=true`），另一个 409「当前一轮正在取数，请等待或停止后再继续。」，仍不新建任务。
- **刷新/重启回查**：重读任务后 `evidence_url` 与发布时完全一致，turn 数一致（9）。
- 证据：[spx2-portal.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx2-portal.json) · [spx2-parent.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx2-parent.json)

### 4.3 同一任务上的双入口交叉验证（含真实隔离行为）

对 `b41f6861…` 这一条 Portal 创建的任务，用同一 `task_id` 分别经两个入口追问：

| 入口 | HTTP | 结果 |
|---|---|---|
| Portal 会话 | 200 | `step_id`/`check_id`/`subscription_id` 全部保留，turn 数 3→4 |
| 父 Agent `request_data` | **404** | 「该取数任务不存在。」 |

**这是访问模型的正确表现，不是缺陷**：`CuratorTasks._find` 以 `(project, caller)` 限定记录，Portal 记录的 `caller` 是 `portal:<nonce>`，父 Agent 是 `agent:parent`，两者作用域隔离。因此本报告的 SPX-2 双入口结论建立在**两个入口各自独立任务的完整轨迹**上（4.2），并用本用例证明「不存在一条记录同时服务两个调用方」这一隔离事实，未把两个任务拼成一条轨迹。

证据：[spx2-dual-entry.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx2-dual-entry.json)

### 4.4 真实范围变更与不可借旧链接交付

| 场景 | 观察 |
|---|---|
| 改月份 2026-08 → 2026-09 | `month_after=2026-09`，任务回到 `needs_authorization`/`awaiting_admission`；用旧 `proposal_sha256` `acquire` → **409**「当前调查提案已失效或用途未获授权，请重新查询。」 |
| 改 `external` 用途 | `purpose_before=internal` → `purpose_after=external`；旧 step 证据下载 → **409** |
| 发布后撤权 | 撤权前固定 URL **200**；撤权后同一 URL **409**；随后进度追问 `phase=quality_blocked`，`blocked_reason="来源许可已撤销或与准入确认不一致。"` |
| 发布后撤回 | 撤回前 **200**；撤回后 **409** |
| 主动取消 | `cancel` **200**，任务 `cancelled`；旧 step 证据下载 **409** |

证据：[spx2-scope.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx2-scope.json)

### 4.5 解析失败与模型额度耗尽

| 场景 | 观察 |
|---|---|
| 规划器不可用时的非进度追问 | HTTP 200，末条 turn `status=failed`、`summary="Curator 模型暂时没有返回可用响应。"`；`step_id`/`check_id`/`subscription_id` 全部保留，获取关联未被清空 |
| 规划器恢复后进度追问 | 200，`phase=queued_check`，`check_id` 仍为原值 |
| 模型额度耗尽（`remaining_model_calls` 7→0） | 7 次正常追问依次 200 并递减至 0；额度为 0 时发送「任务进度怎么样」→ **200**，`step_id`/`check_id`/`subscription_id` 全部保留，额度不再消耗 |

证据：[spx2-parse-failure.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx2-parse-failure.json) · [spx2-budget.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx2-budget.json)

### 4.6 真实父 Agent（本机 Qwen3-4B）定向追问一次

| 项目 | 数值 |
|---|---|
| 模型 | `Qwen3-4B-Q4_K_M`（llama.cpp b12855，`127.0.0.1:59362`） |
| 任务 | `46bbf3b8-0da2-42d1-b22b-716d542d414a`（`check_id=23f1b0a9…`，`phase=queued_check`） |
| 模型请求次数 | **2**（1 次 tool_call + 1 次文本总结） |
| 模型耗时合计 | **3,967.84 ms** |
| 端到端 | **4,093.27 ms** |
| tokens | prompt **2,747** / completion **437** |
| 费用 | **CNY 0**（本机推理，无外部计费） |
| 工具选择 | `get_data_task`（父 Agent 对「帮我查一下这个取数任务现在的进度怎么样」正确选择只读状态工具） |
| 标识保留 | `identifiers_preserved=true`（同 `task_id`、同 `check_id`） |
| 回答 | 「当前取数任务处于排队检查状态…」 |

证据：[parent-agent-qwen.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/parent-agent-qwen.json)

## 5. `dsh-browser-cdp`（`bcdp_*`）真实交互与 100% 原图回执

### 5.1 插件使用与合规

- 使用的插件工具：`bcdp_status`、`bcdp_space`、`bcdp_navigate`、`bcdp_page_info`、`bcdp_script`、`bcdp_cdp`、`bcdp_download`、`bcdp_help`。
- **`direct_websocket_cdp_used = false`**：所有浏览器操作与截图均经插件；视口通过插件内 `cdp('Emulation.setDeviceMetricsOverride')` 设定，截图经插件内 `page.screenshot` / `Page.captureScreenshot`。
- 栈：隔离 `55433` + `uvicorn` `:8003` + `vite preview` `:4178`（代理到 `:8003`）+ 确定性规划器 `:8014` + 本地 HF 夹具 `:8021`。

### 5.2 SPX-1 界面

任务 `79a64758-da21-4673-9606-7d06c1a7bd86`，候选 `fixture/custom-license`（`license=custom`，`license_status=unverified`）：

- 候选卡展示「许可待核实」徽标与许可依据 `custom`；
- 醒目阻断 Alert：「当前不可准入 / 缺少已核实且适用于内部用途的许可，请核对来源后重新调查。」；
- **不出现**「核对来源与许可」（admit）按钮，**不出现**「推荐首选」徽标；
- 结尾标注「仅供对比，当前条件不可准入。」；
- 1440×900 与 390×844 下 `overflow_x=0`。

### 5.3 SPX-2 界面

**失败追问告警**（`e835b9cd-0184-4a4c-bd32-b8a6f49a515a`）：末条追问以 `role="alert"` 展示「Curator 模型暂时没有返回可用响应。」，其下方「受控检查已排队。」进展卡仍在，`InvestigationPanel` 锚定在原授权消息轮次，1440×900 与 390×844 均正确。

**模型额度用尽**（`84899d34-250c-4a84-a12b-ac330a91a889`）：`剩余轮次 3 · 模型额度 0`，输入框下方提示「当前任务模型额度已用完，仍可询问获取进度；如需调整取数条件请新建对话。」；实际填入「任务进度怎么样」后发送按钮**可用**并成功提交；固定下载按钮「下载固定证据」保持可用。

### 5.4 S-1 证据表格（shadcn `Table`）

对 `div[data-slot="table-container"]` 的实测（HF 已发布表格）：

| 属性/行为 | 实测值 |
|---|---|
| `role` | `region` |
| `tabIndex` | `0` |
| `aria-label` | `固定表格源行` |
| 键盘聚焦 | `element.focus()` 后 `document.activeElement === container` 为真 |
| 横向滚动 | `scrollWidth 655 / clientWidth 471`，差值 184，可滚动至 184 |
| `源行` 列 | 表头首列为「源行」，首行首格为源行号 `2` |
| 多行换行 | 72 个 `td` 全部换行（行高 > 24px，样本 37px） |
| 窄屏 390×844 | 页面 `overflow_x=0`；容器内部 `overflow-x=387`，`overflow-x: auto` |
| 固定证据下载 | 插件 `bcdp_download` 成功，文件 19,163 字节，SHA-256 `d03f5dba…65dc`，与 URL 钉扎值、响应头三值一致 |

同时核验 M6.1 已有数据表格（任务 `9fcfe3e4-cc47-47f6-a78c-3219f23984ff`）同样具备上述三项属性。

> 说明：`/portal/knowledge` 的查询结果表是独立的 `TableWorkspace` 实现，其容器**没有**这组属性（`role=null`、`tabIndex=-1`）。任务书要求的是 EvidenceCard 的 M6.1 与 HF 两处表格，二者均达标；此处如实披露差异，不把它算作 S-1 通过项。

### 5.5 逐张截图与 `read_image` 目视回执

本轮共 12 张最终截图，**全部逐张调用 `read_image` 目视核对**，并补读上一轮未变的两张。

| # | 文件 | 尺寸 | 字节 | SHA-256 | 目视核对结论 |
|---|---|---|---|---|---|
| 1 | `01-spx1-blocked-license-1440.png` | 1440×900 | 196,587 | `6338ceea…f673` | 候选卡「许可待核实 / custom」，红色阻断 Alert 文案完整可读，无 admit 按钮，右侧「待确认来源准入 79a64758」 |
| 2 | `02-spx2-failed-followup-1440.png` | 1440×900 | 181,215 | `501af0dd…a5f5` | 红色告警「Curator 模型暂时没有返回可用响应。」与其下「受控检查已排队。」进展卡、调查面板同屏可辨 |
| 3 | `03-spx2-budget-exhausted-progress-1440.png` | 1440×900 | 182,468 | `ea440caa…3ce1` | 右栏「剩余轮次 3 · 模型额度 0」，输入框下额度提示可见，「下载固定证据」在列 |
| 4 | `04-s1-evidence-table-1440.png` | 1440×900 | 185,286 | `6365d93d…d7ff` | 表头「源行/Id/SepalLengthCm/…/Species」与 12 行数据清晰，容器有边框 |
| 5 | `04-s1-evidence-table-element-1440.png` | 664×483 | 29,180 | `619de861…41f8` | 表格元素级裁剪，行内容完整无截断（辅助证据，不作为页面级结论） |
| 6 | `05-s1-narrow-390x844.png` | 390×844 | 47,700 | `8071677f…b32f` | 窄屏下 details 折叠条、表格横向滚动条、首列「源行」可见，无横向溢出 |
| 7 | `05b-s1-narrow-390x844-download.png` | 390×844 | 47,300 | `240b62e2…69e8` | 窄屏滚至底部，「下载固定证据」按钮完整可见 |
| 8 | `06-m61-existing-evidence-1440.png` | 1440×900 | 181,806 | `bc15a6a1…92e8` | M6.1 已有数据证据卡：「北岸 潮位观测月表」、来源/许可/质量范围三行、表头「源行/园区/期间/用量(kWh)/备注」3 行数据、下载按钮 |
| 9 | `07-m62-hf-published-1440.png` | 1440×900 | 176,275 | `0b1d7bb8…c0bc` | HF 正式发布态：「已正式发布，可交付证据 0e90679e」、表格后段、「下载固定证据」按钮 |
| 10 | `08-narrow-390x844-failed-expanded.png` | 390×844 | 53,755 | `deb06d2d…0af2` | 窄屏 details 展开，红色失败告警与其下进展摘要同屏可读 |
| 11 | `09-narrow-390x844-blocked-license.png` | 390×844 | 58,419 | `888cce18…c398` | 窄屏阻断卡：`custom` 许可依据、红色「当前不可准入」提示起始行可见，无横向溢出 |
| 12 | `10-narrow-390x844-budget0-download.png` | 390×844 | 42,177 | `e11d923f…62e6` | 窄屏滚至底部，「已正式发布，可交付证据」徽标、「下载固定证据」按钮与额度用尽提示同屏 |

**补读上一轮未变截图（补齐原生 `read_image` 回执）**：

| 文件 | 尺寸 | 字节 | SHA-256 | 目视核对结论 |
|---|---|---|---|---|
| `deepseek-major-01/shots/02b-m6-2-acquire-confirm-1440.png` | 1440×900 | 185,955 | `37e00ced…b6e3` | 「提交受控获取任务」确认卡：「来源已准入 / 待确认获取」双徽标、已准入来源 `9554bbdc…`、「更新计划：单次受控获取（手动计划）」下拉、「提交获取任务」与「取消任务」按钮均清晰可辨 |
| `deepseek-major-01/shots/04b-m6-narrow-390x844-expanded.png` | 390×844 | 56,706 | `0f6f8a82…d6bd` | 窄屏 details 展开态：类型/主题/期间/用途四行、「来源已准入，待提交获取 5c744597」徽标与说明、下方对话气泡与调查面板起始可见 |

**因此本轮全部最终帧（12 张）加补读 2 张，共 14 张均具备原生 `read_image` 目视回执**，无遗漏。

证据：[ui-smoke-major-02.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/ui-smoke-major-02.json) · [shots 目录](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/shots)

## 6. 四项口径校正（逐条落实）

### 6.1 M6.1 已有数据固定证据 = 响应头 + 响应字节**二值**一致

实测任务 `9fcfe3e4-cc47-47f6-a78c-3219f23984ff`，证据 URL：

    /api/v1/curator/tasks/9fcfe3e4-cc47-47f6-a78c-3219f23984ff/evidence/a7ef7214-6179-4ded-bac7-cb6758613976

- URL **不含** `?sha256=`（`has_sha_param=false`）
- 响应头 `X-Content-SHA256` = `1f8995e9847a706b2de55892a9edc351f23a7d94405ae0c618d47733f069ffac`
- 响应字节 SHA-256 = 同上
- **二值一致成立；不宣称三值一致。** 本轮不再出现上一轮汇总里 `three_way_sha_match=true` 的错误表述。

### 6.2 M6.2 正式发布交付 = URL `?sha256=` + 响应头 + 浏览器响应字节**三值**一致，未钉扎/撤回 URL 返回 409

实测任务 `0e90679e-652d-435f-8715-cc72022865ed`，证据 URL 钉扎值、响应头、浏览器内 `crypto.subtle.digest` 复算值三者同为：

    d03f5dbaa52a2b355febd142ea48237ccc5491fb5d5782991dbe954de92865dc

- 响应 200，19,163 字节，`Content-Disposition: attachment; filename="kei-curator-….json"`
- 同路径**去掉 `?sha256=`** → **409**
- 发布后撤权 / 撤回 → 原固定 URL **409**
- 插件 `bcdp_download` 实际落盘文件 19,163 字节，磁盘 SHA-256 与上述三值一致（第四重旁证）

### 6.3 真实模型计量分列

| 计量项 | 轮次归属 | 数值 |
|---|---|---|
| **本轮定向父 Agent 追问（单次实测）** | 本轮 `M6/candidate-02` 增量复验 | 模型请求 **2** 次（1 tool_call + 1 text），模型耗时 **3,967.84 ms**，端到端 **4,093.27 ms**，prompt **2,747** / completion **437** tokens，CNY **0** |
| **M6.2 二轮（`candidate-02`）继承计量** | 历史轮次，本轮**继承**不重跑 | Portal 规划器 1 次、3,796 ms；两入口累计 11 次、模型耗时 37,414.38 ms；父场景端到端 34,434.35 ms；CNY 0 |

两者**分列**，不合并、不相加；本轮未重复整套模型实验，只做任务书要求的单次定向追问。

### 6.4 逐张截图清单

见 §5.5：12 张本轮新截图 + 2 张补读历史截图，均列明文件名、尺寸、字节数、SHA-256 与 `read_image` 目视结论。

## 7. 环境收尾证明

| 项目 | 收尾状态 | 证据 |
|---|---|---|
| 临时 `vite preview`（:4178） | 已停止 | 端口无监听 |
| 临时 API（:8003） | 已停止 | 端口无监听 |
| 确定性规划器（:8014） | 已停止 | 端口无监听 |
| HF 夹具（:8021） | 已停止 | 端口无监听 |
| Qwen3-4B `llama-server`（:59362） | 已停止 | 端口无监听 |
| 隔离 PostgreSQL `55433` | `pg_ctl stop` 退出 **0**，磁盘状态 **`shut down`** | [cleanup-verify.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/cleanup-verify.json) · [smoke-teardown.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/smoke-teardown.json) |
| 一次性 schema | 已 `DROP … CASCADE`，`to_regnamespace` 为空，剩余仅 `public` | 同上 |
| 其它客户端 | `pg_stat_activity` 中 client backend（排除自身）= **0** | 同上 |
| 临时端口 | `listening = []`（覆盖 55432/55433/8003/8014/4178/8021/59362） | 同上 |
| **`55432` 前后指纹** | 磁盘状态 `in production` 前后相同；`pg_control` SHA-256 `90d30b87…7896` 前后相同；`postmaster.pid` SHA-256 `b66234ff…01a1` 前后相同；系统 ID `7705865858197347132` 未变；全程无监听 | [lifecycle.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/backend-run/b376d9c03e52/lifecycle.json) · [cleanup-verify.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/cleanup-verify.json) |
| 原始审计集群 | `shut down` 前后相同 | 同上 |
| 仓库文件 | 入场与收尾 40/40 相符，工作区 `git status` 条目数与入场相同（53） | [exit-candidate-verify.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/exit-candidate-verify.json) |

**未发现对 `55432` 的任何影响。**

## 8. 明确的保留项与披露

1. **RF 现场固定响应 = `not run`**：本机无 Roboflow 凭据，未伪造现场调用；相关行为由后端定向测试覆盖。
2. **知识与数据服务页表格**：`TableWorkspace` 的表格容器不具备 S-1 要求的三项属性。S-1 的验收范围是 EvidenceCard 的 M6.1 与 HF 两处表格，二者达标；此差异如实披露，供后续决定是否统一。
3. **双入口作用域隔离**：Portal 与父 Agent 的 `caller` 不同，同一 `task_id` 跨调用方返回 404。SPX-2 的双入口结论建立在两入口各自独立任务的完整轨迹上，未拼轨迹。
4. **上游夹具**：陌生/受限许可场景使用本地可控 HF 上游（`127.0.0.1:8021`），仅替换网络连接边界；产品代码、许可分类与准入逻辑均按真实路径执行，正向场景使用真实远端。
5. **本报告与证据写入范围**：仅 `docs/development/stages/m6/m6-major-acceptance-report-02.md` 与 `E:\Codex存储\KEICurator-m6-major\deepseek-major-02\`。未向 C 盘写入本轮产物（宿主工具自身溢出目录除外，属宿主行为）。

## 9. 结论

- **SPX-1**：来源许可硬门禁在真实 HTTP 入口上完整生效——缺失、陌生（`TBD`/`custom`/`unknown`）、受限（`All rights reserved`/`proprietary`）、上游与目录冲突、人工改名绕过、旧提案六类攻击面全部被阻断，且业务表零写入；已持久化旧记录在 `acquire`、M4 衔接与进度交付三处均被重验拦截；正向 OGL 与 HF CC0 正常准入并排队。**阻塞关闭。**
- **SPX-2**：双入口在四个关键状态追问进度时均保留原授权身份，M4 衔接继续推进，发布前无证据、发布后三值一致；真实范围变更、改 `external`、撤权、撤回、主动取消均不能借旧链接交付；解析失败与模型额度耗尽不破坏既有获取关联。**阻塞关闭。**
- **S-1**：EvidenceCard 已复用 shadcn `Table`，滚动容器具备 `role="region"`、`tabIndex=0`、`aria-label="固定表格源行"`，键盘聚焦、横向滚动、多行换行、窄屏零溢出与固定下载全部实测通过。**收口达成。**
- 工程回归（672 pytest / ruff / mypy / OpenAPI 逐字节 / oxlint / 29 单测 / build）与首尾零漂移全部通过，环境干净收尾。

**建议：`M6/candidate-02` 可交人工审查。**
