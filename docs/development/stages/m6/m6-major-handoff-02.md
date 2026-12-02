# M6 大阶段增量复验交接 · M6/candidate-02

- **日期**：2026-12-02
- **分支与基线**：`codex/m3-processing`（HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`，未提交增量改动）
- **上一轮裁定**：[m6-major-gpt-tech-review.md](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review.md) 裁定 `M6/candidate-01` 为 `needs_fix_before_human_review`，阻塞项为 **SPX-1**（未知许可默认 `verified`）与 **SPX-2**（进度追问清空已授权获取关联），并建议顺带收口 **S-1**（`EvidenceCard` 复用 shadcn `Table`）及修正 4 处报告口径。
- **冻结候选身份（`M6/candidate-02`）**：
  - 清单路径：`E:\Codex存储\KEICurator-m6-major\candidate-02\SHA256SUMS`（40 文件）
  - 清单 SHA-256：`582aef70f1610b1cd5a6828939510e8b5696f7e5267e9316c9d33a8810aaf0cc`
  - 差异清单：`E:\Codex存储\KEICurator-m6-major\candidate-02\manifest.json`
  - 相对 `M6/candidate-01`（38 文件）：**新增 2 文件，修改 10 文件，未变 28 文件**（含 `frontend/openapi.json` 逐字节不变、迁移 `0010_curator_acquisition.py` 未变）。

## 1. 相对 M6/candidate-01 的精确变更清单

| 类别 | 路径 | 职责与修复项 |
|---|---|---|
| 后端修改 | `backend/src/kei/modules/curator_investigation.py` | **SPX-1**：显式许可白名单与别名规范化；未知/缺失/受限/冲突产生候选阻断原因；内部授权匹配已批准目录来源。 |
| 后端修改 | `backend/src/kei/modules/curator_acquisition.py` | **SPX-1**：准入、获取、M4 衔接与交付进度全链路重验原提案、候选依据、已批准来源及持久化旧记录。 |
| 后端修改 | `backend/src/kei/modules/curator_tasks.py` | **SPX-2**：绑定获取后区分状态追问与真实范围变更；进度追问保留授权 step/link/need/交付身份并走实时进度；解析失败保留关联并记入末条 turn 失败摘要。 |
| 后端修改 | `backend/src/kei/modules/curator_model.py` | **SPX-2**：纯状态追问明确约定空需求更新。 |
| 后端修改 | `backend/src/kei/agents/curator_tools.py` | **SPX-2**：父 Agent `request_data` 收到 M4 获取进度后返回并复用同一任务读取后续状态。 |
| 后端修改 | `backend/tests/test_curator_acquisition.py` | **SPX-1 + SPX-2**：补齐许可门禁、旧记录重验、双入口进度追问、固定字节、预算、重启、并发与范围变更回归（后端全量升至 672 passed）。 |
| 后端新增 | `backend/tests/test_huggingface_acquisition.py` | **SPX-1**：本地 HTTP 夹具支持有许可、缺许可与自定义上游标签。 |
| 前端新增 | `frontend/src/components/ui/table.tsx` | **S-1**：为 shadcn `Table` 增加可选向后兼容的 `containerProps`，允许将可聚焦无障碍属性直接落在真实滚动容器上。 |
| 前端修改 | `frontend/src/features/curator/EvidenceCard.tsx` | **S-1**：改用 shadcn `Table` 系列组件，同时保留 `role="region"`、`tabIndex={0}`、`aria-label="固定表格源行"`、多行换行与窄屏零溢出。 |
| 前端修改 | `frontend/src/features/curator/curator-session-guard.ts` | **SPX-2**：新增 `isCuratorMessageLimited`、`isCuratorModelBudgetExhaustedOnBoundTask`、`failedFollowupSummary`、`investigationAnchorIndex` 纯函数。 |
| 前端修改 | `frontend/src/features/curator/CuratorPage.tsx` | **SPX-2**：绑定获取且模型额度用尽时允许状态追问（仅轮次用尽时禁用）；末条失败追问摘要在 `LiveReply` 中以告警展示并保留当前获取卡与固定下载；`InvestigationPanel` 锚定原授权消息轮次。 |
| 前端修改 | `frontend/tests/unit/curator-delivery.test.ts` | **SPX-2**：新增模型额度用尽/失败摘要/调查锚点单测，以及同一授权 step 进度追问 POST 与较旧 GET 交叠续排与固定下载单测（前端单测升至 29/29）。 |

## 2. 开发方自检证据
- **GPT 后端自检**：[backend-self-check.md](file:///E:/Codex存储/KEICurator-m6-major/backend-fix-02/backend-self-check.md) — 隔离 `55433/kei_curator_test` 下 `ruff check` / `ruff format --check`（124 文件）/ `mypy`（61 源文件）/ 定向 172 passed / 全量 **672 passed (0 failed, 0 skipped)**；`openapi.json` 与 `create_app().openapi()` 逐字节一致（SHA-256 `3d20b25b538c223fa9501d3826cd1a41c36adc824c157820ace8603f94ba0a45`）；`55433` 已停回 `shut down`，`55432` 未受影响。
- **Gemini 前端自检**：`scripts/frontend.ps1 -Action check` 退出码 0 — `oxlint` 87 文件 0 warning / 0 error，`node --test` **29/29 passed**，`tsc --noEmit && vite build` 2395 模块 249ms 构建通过。

## 3. 独立增量复验范围（DeepSeek `dsh`，严格只读）
1. **入场/收尾零漂移**：逐项复算 `E:\Codex存储\KEICurator-m6-major\candidate-02\SHA256SUMS`（40 文件，0 mismatch），确认相对 `candidate-01` 仅 2 新增 + 10 修改 + 28 未变。
2. **隔离工程回归**：
   - `127.0.0.1:55433/kei_curator_test` 独立复跑 `ruff check`、`ruff format --check`、`mypy`、以及定向/全量 `pytest`（记录实际通过数与 JUnit，迁移无变更无需重跑迁移往返）；校验 `openapi.json` 逐字节一致。
   - 独立复跑 `scripts/frontend.ps1 -Action check`（验证 `oxlint`、29/29 `node --test`、`tsc + vite build`）。
3. **SPX-1 真实入口增量复验**：
   - 经由真实隔离 API 覆盖缺失许可、陌生许可（`TBD`/`custom`）、受限许可、上游/目录冲突、人工改名绕过尝试、旧提案 409、已持久化旧记录重验阻断（派发与交付均拒绝），断言 409 且来源批准状态与业务表无变化；覆盖正向 GOV.UK OGL、HF CC0、RF 固定响应与准入后撤权（无 RF key 保留现场 `not run`）。
4. **SPX-2 双入口 + 真实父 Agent 定向追问复验**：
   - 同一任务经 Portal 与父 Agent `request_data`，分别在 `queued_check`（含检查完成、M4 衔接前）、`pending_quality_review`、`published_deliverable` 下追问「任务进度怎么样」，核对原 `step_id`/`check_id`/`subscription_id` 保留、M4 调度衔接继续、发布前无证据、发布后原固定 URL 与字节一致；验证刷新/重启回查与重复并发不重复建单；验证改月份旧提案 409、改 `external`/撤权/撤回/取消不可借旧链接交付；验证解析失败或模型额度用尽不破坏既有获取关联。
   - **真实父 Agent（本机 Qwen3-4B）定向追问一次**：单列本次调用的调用次数、耗时与费用，不与历史 M6.2 二轮计量混淆。
5. **受影响 UI 真实插件（`bcdp_*`）复验与 100% 截图目视回执**：
   - 必须使用 `dsh-browser-cdp` 插件工具（禁止直连 WebSocket CDP），验证：
     - SPX-1 陌生/受限许可阻断展示与准入不可用；
     - SPX-2 进度追问（含失败追问摘要或模型额度用尽提示）保留进展卡、调查锚点与固定下载；
     - S-1 `EvidenceCard` shadcn `Table` 在 M6.1 与 HF 表格上的键盘聚焦滚动（`div[data-slot="table-container"]` 具备 `role="region"`、`tabIndex=0`、`aria-label="固定表格源行"`）、源行、换行、窄屏 `390×844` 零溢出与下载；
   - 对本轮全部最终截图逐张调用 `read_image`，并补读 `candidate-01` 未变截图 `02b-m6-2-acquire-confirm-1440.png` 与 `04b-m6-narrow-390x844-expanded.png`，确保 100% 最终帧具原生 `read_image` 回执。
6. **四项口径校正与干净收尾**：
   - 报告 `docs/development/stages/m6/m6-major-acceptance-report-02.md` 与证据目录 `E:\Codex存储\KEICurator-m6-major\deepseek-major-02\` 须严守口径：M6.1 证据为响应头+字节二值一致（URL 无 SHA 钉扎），M6.2 HF 交付为 URL+头+字节三值一致；不同任务 ID 单独列示不混拼；真实模型计量分列本轮定向单次与 M6.2 二轮继承数据；收尾确认 `55433` `shut down`、`55432` 未变、临时端口清空。
