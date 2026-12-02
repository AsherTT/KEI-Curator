# M6.2/candidate-03 DeepSeek 独立增量复验报告

2026-12-02（UTC+08:00）。本报告为 `M6.2/candidate-03` 的**只读**独立复验记录，承接 [增量交接](../m6-2-handoff-03.md) 与 GPT 二轮技术复核（`E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review-02.md`，总体结论 `failed`）的收口条件。全部新证据落盘 `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-03\`；`deepseek-acceptance-01\` 与 `deepseek-acceptance-02\` 原始证据未改动。本报告是唯一写入仓库的文件。

## 1. 结论摘要

| 项 | 结果 |
| --- | --- |
| `candidate-03` 32 文件入场/收尾校验 | 32/32 匹配，缺失 0，漂移 0，清单 SHA-256 `ae522348777f614d908970aab24bae48a6118f76c077525785036fb032f86a3f` |
| 相对 `candidate-02` 差异 | 29 未变、3 修改（`CuratorPage.tsx`、`curator-session-guard.ts`、`curator-delivery.test.ts`）、0 新增、0 删除 |
| 后端 21 文件 | 21/21 匹配，0 漂移（清单 SHA-256 `c54f62e27f16f81dd177ff3dd1bf2fa39d034b1df50eb9b7496d8f35cac38533`） |
| 前端工程检查（独立复跑） | `oxlint` 87 文件 0 警告 0 错误；`node --test` **24/24 passed**；`tsc --noEmit && vite build` 退出码 0 |
| 真实浏览器 5 项竞态/恢复实测 | **5/5 通过**（3 项新竞态 + 2 项保留回归），截图 5 张逐张目视确认 |
| 清理与端口 | 全部临时进程已停；4174/4175/8000/8002/8012/55432/55433/59362 均无监听；生产库指纹与上一轮一致 |
| 本轮结论 | **通过（pass）** |

本轮未重跑 638 项后端 pytest，也未启动 `llama-server`：按派单要求沿用首轮已采纳的后端回归与二轮双入口计量/直接 M5 证据（见第 6 节）。

## 2. 候选身份与零漂移

- 实际分支 `codex/m3-processing`，HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`，入场与收尾 HEAD 相同。
- 入场校验 `entry-candidate-verify.json`（生成时间 `2026-12-02T02:22:15.183414+08:00`）：32 项全部匹配，`mismatch=[]`、`missing=[]`；对照 `candidate-02` 得 `unchanged=29`、`modified=3`、`added=[]`、`removed=[]`，与交接声明的 3 文件变化完全一致。
- 后端快照 `backend-candidate/SHA256SUMS` 21 项（20 个 `backend/` 文件 + `frontend/openapi.json`）全部匹配，与候选内 21 个路径逐字节一致。
- 收尾校验 `exit-candidate-verify.json`（生成时间 `2026-12-02T02:39:42.048794+08:00`）：32/32 与 21/21 均 0 mismatch，且与入场逐文件摘要比对 `drift_since_entry=[]`。
- 入场时 `git status --porcelain` 38 项（32 候选 + M6.2 交接/报告 + 清单外 `.codex/config.toml`），收尾同为 38 项。本轮未执行任何 `git commit / push / checkout / reset`。

## 3. 前端工程检查（独立复跑）

执行 `pwsh -NoProfile -File scripts/frontend.ps1 -Action check`，退出码 0，日志 `logs/frontend-check.log`：

- `oxlint src tests`：`Found 0 warnings and 0 errors`，`87 files`，96 rules。
- `node --experimental-strip-types --test tests/unit/*.test.ts`：`tests 24 / pass 24 / fail 0 / skipped 0`，124.10 ms。其中 4 项为本次新增的生产回调级用例：`活动任务自动轮询与手动刷新重叠时，丢弃旧回包但持续调度下一轮轮询`、`同一对话推进新轮次后，旧证据下载失败与回查不会覆盖新轮次`、`下载失败回查抢占手动刷新时，刷新与下载控件均正确恢复可用`、`executeCuratorRefresh 在新对话或取消后返回的旧响应均被丢弃且清理刷新态`。
- `tsc --noEmit && vite build`：`built in 266ms`，产物含 `dist/assets/CuratorPage-BlitKzb6.js 61.22 kB`，退出码 0。

## 4. 真实浏览器竞态与恢复实测

### 4.1 方法

- **真实浏览器**：`dsh-browser-cdp`（ego-browser，Chrome 158.0.8127.89），通过 CDP 直连页面目标驱动，视口由 `Emulation.setDeviceMetricsOverride` 固定为 1440×900。
- **真实前端产物**：`vite build` 后用 `vite preview`（`:4175`）加载编译后的 `CuratorPage`；页面执行真实 `fetch`、`AbortController`、`setTimeout` 定时器与真实 DOM 点击/输入。
- **隔离可控响应**：`/api/v1/curator/*` 由本地隔离桩 `scripts/stub_api.cjs`（`:8012`，经 Vite `KEI_API_TARGET` 代理）提供，可在服务端精确挂起/放行指定请求、指定响应体与状态码，并记录毫秒级事件日志（`logs/stub-api.log`）。
- **可见性判定**：页面滚动容器使用 `content-visibility: auto`，`innerText` 对未渲染条目会漏报。本报告所有“可见”断言均先用 `scrollIntoView` 将目标滚入视口，再用 `checkVisibility({contentVisibilityAuto:true})` 且宽高 > 0 复核，避免把“已渲染但未滚入”误判为缺失（该误判在首轮脚本调试中出现过，已在最终脚本中修正）。
- **脚本缺陷修正**：GPT 二轮指出的“把字符串 `release_error` 当成有 `.message` 的对象”问题，本轮统一以 `String(res.error || res)` 记录字符串结果，`release_outcome_is_string=true` 显式断言。
- 脚本：`scripts/race_verify_03.cjs`；证据：`race-c03-verification.json`（含逐用例时间线、断言、视口与截图指纹）、`race-c03-case-1..5.json`、`ui-measurements-03.json`。

### 4.2 新用例 1 — 活动轮询与手动刷新重叠不终止轮询（通过）

任务处于 `queued_check`。时间线（相对用例起点）：

| 偏移 | 事件 |
| ---: | --- |
| +1231 ms | 载入 `queued_check`，已发出 1 次 GET |
| +2401 ms | 自动轮询 GET #1 被桩挂起（`pending_n=161`） |
| +2403 ms | 点击「刷新任务进度」，按钮进入「正在刷新…」且 `disabled=true` |
| +2404 ms | 手动 GET 被挂起（`pending_n=162`，点击后 3 ms） |
| +2407 ms | 放行手动 GET，返回**完全相同**的 `id/step_id/status/phase`（`queued_check`） |
| +2666 ms | 放行早先挂起的自动 GET #1，返回带「旧轮询响应（不应显示）」标记的旧体 |
| +3070 ms | 旧体被丢弃：`stale_marker_visible=false`，阶段文案仍为「已排队检查上游」；GET 累计 3 次 |
| +4688 ms | 服务端推进为 `discovered`，页面在 **1617 ms** 后自动显示「已发现固定版本」，期间无人工干预 |
| +6731 ms | 触发一次 `visibilitychange`，可见性刷新 GET 被挂起并放行 |
| +9656 ms | 复核轮询仍存活：观察窗口内 GET 由 5 次增至 6 次 |

- 断言：`auto_poll_held=true`、`manual_refresh_held=true`、`stale_marker_visible=false`、`auto_poll_continued=true`、`polling_alive_after_visibility=true`、`phase_rendered_after_all=true`。
- 自动轮询间隔实测 **2009 ms**（期望 2000 ms），说明丢弃旧回包后仍按计划调度下一轮，未被手动/可见性刷新终止。
- 截图 `shots/01-poll-survives-manual-refresh-1440.png`（1440×900，横向溢出 0）目视确认：右侧「当前需求 / 获取任务」均显示「已发现固定版本」，进度卡阶段徽标为「已发现固定版本」，四段进度条点亮至「2. 检查获取」，说明页面确实推进到新阶段。

### 4.3 新用例 2 — 同对话新轮次后旧下载失败不覆盖新轮次（通过）

| 偏移 | 事件 |
| ---: | --- |
| +1221 ms | 载入 Turn 1（`step_id=A`，`published_deliverable`，含有效 `evidence_url`） |
| +1226 ms | 点击「下载固定证据」，按钮变为「校验下载中…」且 `disabled=true` |
| +1227 ms | 证据下载请求被桩挂起（`pending_n=173`） |
| +1241 ms | 下载挂起期间在同一输入框提交新消息；`POST /api/v1/curator/tasks` 返回同任务 `step_id=B` 的新轮次（页面 6 ms 内渲染 Turn 2） |
| +1244 ms | 放行旧下载，桩返回 **409** |

- 关键断言：`gets_after_failure=0`、`no_recheck_get=true`（旧轮次下载失败后**未发起**回查 GET）；`still_turn2=true`、`turn2_rendered=true`、`turn1_still_listed=true`（Turn 1 作为历史保留、Turn 2 完整呈现）；`no_old_turn_rollback=true`（页面未出现「固定证据当前不可访问」的兜底回退）；`download_btn_final` 为 `{exists:true, disabled:false, text:"下载固定证据"}`、`error_alert_absent=true`（下载按钮不卡死、未污染错误提示）。
- 页面内网络探针记录到唯一一次 `POST /api/v1/curator/tasks`（`step=b222…`、`turns=2`、`phase=published_deliverable`），此后无任何 GET。
- 截图 `shots/02-old-download-fail-keeps-new-turn-1440.png` 目视确认：会话中显示「补充：请给出 2025 年的版本。」与 Turn 2 的「已正式发布，可交付证据 / 受控获取 · cand-uk-2」，右下「下载固定证据」按钮为可用态，无红色错误条。

### 4.4 新用例 3 — 下载失败回查抢占手动刷新后两控件恢复（通过）

桩事件顺序（毫秒级，UTC）：

| 时间 | 事件 |
| --- | --- |
| 18:35:26.326 | GET #1 载入 `published_deliverable` |
| 18:35:27.211 | 点击「刷新任务进度」→ 手动 GET #2 **被挂起**，按钮显示「正在刷新…」且 `disabled=true` |
| 18:35:27.216 | 点击「下载固定证据」→ 证据 GET 立即返回 **409** |
| 18:35:27.219 | 下载失败回查 GET #3 发出（3 ms 后），中止挂起的手动 GET #2，返回 `quality_blocked` /「派生发布已撤回，待重新质检」 |

- 回查完成后断言：`refresh_after_recheck` 为 `{exists:true, disabled:false, text:"刷新任务进度"}`——按钮**恢复可用且文案回到「刷新任务进度」**，不再卡在「正在刷新…」；`download_after_recheck` 为 `{exists:true, disabled:false, text:"下载固定证据"}`；`blocked_text_visible=true`；错误提示清晰展示（阻断说明「派生发布已撤回：质量门禁未通过」与「固定证据当前不可下载：该轮次已失效。」）。
- 截图 `shots/03-preempted-refresh-button-recovers-1440.png` 目视确认：红色「质量或授权门禁阻断」徽标、阻断说明卡片、四段进度条停在「3. 质检发布」，底部两个按钮均为可点击态，未见「正在刷新…」。

### 4.5 保留回归 P1-A — 慢刷新 vs 新对话（通过）

- 载入 `pending_quality_review` → 点击「刷新任务进度」并挂起手动 GET（`pending_n=186`）→ 点击「新对话」→ 放行慢 GET。
- 放行结果按字符串记录（`release_outcome_is_string=true`），未再取 `.message`。
- 断言：`storage=null`、`welcome=true`、`welcome_rendered=true`、`revived=false`、`cancel_button=false`、`refresh_button=false`。
- 截图 `shots/04-race-refresh-vs-reset-1440.png` 目视确认：干净欢迎空态「需要查找什么数据？」与三条快捷示例，右侧「当前需求」全为「待补充」、「获取任务」为「暂无获取任务」，无旧任务复活。

### 4.6 保留回归 P1-B — 慢刷新 vs 取消任务（通过）

- 载入 `pending_quality_review` → 点击「刷新任务进度」并挂起（`pending_n=190`）→ 点击「取消任务」（桩返回 `status=cancelled`、`phase=cancelled`，记录 `server_task_before_stale_release` 为 cancelled）→ 放行慢 GET，该 GET 返回**取消前**的旧任务体（`stale_body_phase=pending_quality_review`）。
- 断言：`final.cancelled_text=true`、`cancelled_rendered=true`、`cancel_button=false`、`pending_text=false`——旧响应未能把页面覆盖回待质检态。
- 截图 `shots/05-race-refresh-vs-cancel-1440.png` 目视确认：「本轮取数已取消。」与「已取消」徽标，进度卡不再显示「待质量核对发布」，取消按钮已消失。

### 4.7 视口与截图

5 张截图均为 1440×900（PNG 头校验），逐张目视核对布局与文案一致；每用例页面内 `overflowX = document.documentElement.scrollWidth - innerWidth` 均为 **0**。截图 SHA-256 见 `ui-measurements-03.json`。

## 5. 清理、端口与零漂移

- 本轮只启动 `vite preview`（4175）与隔离桩（8012），**未启动**后端（8002）、`llama-server`（8000）或 55433 测试库，因此无临时 schema 需销毁、无 `pg_ctl` 停止动作。
- `cleanup-verify.json`（`2026-12-02T02:40:28.127544+08:00`）：`project_ports_all_free=true`，4174/4175/8000/8002/8012/55432/55433/59362 全部无监听；`production_55432` 为 `{listening:false, connected_this_round:false}`。
- 生产库 `E:\Codex存储\KEICurator-data\postgres`：system ID `7705865858197347132`、`cluster_state=in production`、`pg_control` SHA-256 `90d30b87…5ac7896`、`postmaster.pid` SHA-256 `b66234ff…b7b201a1`，与上一轮 `deepseek-acceptance-02/cleanup-verify.json` 的 `production_after` 完全一致（`production_unchanged_vs_previous_round=true`）。
- 测试库 `.tmp/m5-1-20261127/isolated-postgresql/data` 保持 `cluster_state=shut down`、无 `postmaster.pid`。
- `exit-candidate-verify.json`：32 文件与 21 后端文件均 0 mismatch，入场后无漂移。
- DSH 的 ego-browser（Chrome 158）由 DSH 工具持有，非项目服务，复验后保留在工具会话中。

## 6. 继承证据（本轮未重跑）

- **后端全量**：首轮 `deepseek-acceptance-01/runs/7610adbb8158` 六项退出码 0，JUnit 638 通过、0 失败/错误/跳过（含 13 个 Curator 获取用例），GPT 二轮已采纳；本轮 21 个后端文件零漂移，故该结论继续适用。
- **双入口计量**：父 Agent 10 次调用 / 33,618.38 ms / 32,327 + 3,567 tokens；Portal Curator 规划器 1 次 / 3,796 ms / 529 + 385 tokens；两次场景合计 11 次 / 37,414.38 ms / 32,856 + 3,952 tokens（`deepseek-acceptance-02/entrypoints/*`，GPT 已复算采纳）。
- **直接 M5 5 次计时**：384.648 / 375.257 / 379.778 / 389.618 / 427.504 ms，中位数 384.648 ms，五次结果均为固定表格 12 行（`entrypoints-comparison-02.json`）。
- **未执行项**：Roboflow 带凭据现场测试与 Hugging Face 真实远端仍为 `not run`（沿用首轮结论，由 GOV.UK 真实受控来源满足“至少一个真实来源”的阶段要求）。

## 7. 证据清单

`E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-03\`：

- `entry-candidate-verify.json`、`exit-candidate-verify.json`、`cleanup-verify.json`
- `race-c03-verification.json`（总记录 + 5 用例时间线/断言）、`race-c03-case-1..5.json`
- `ui-measurements-03.json`（截图字节、SHA-256、像素尺寸）、`stub-control.json`
- `shots/01..05-*.png`（5 张 1440×900）
- `logs/`：`frontend-check.log`、`stub-api.log`、`race-run-*.log`、`vite-preview.log`
- `scripts/`：`entry_verify_03.py`、`exit_verify_03.py`、`cleanup_verify_03.py`、`shots_manifest_03.py`、`directory_stats_03.py`、`stub_api.cjs`、`race_verify_03.cjs`
- `directory-stats-03.json`（目录文件数与精确字节数，见下）

### 7.1 精确目录统计

在所有其它证据写完后由脚本实测，并迭代至固定点（统计文件自身也计入）：

| 范围 | 文件数 | 字节数 |
| --- | ---: | ---: |
| 目录合计 | **44** | **1,040,858** |
| 根目录 | 13 | 87,957 |
| `logs/` | 19 | 46,698 |
| `scripts/` | 7 | 56,851 |
| `shots/` | 5 | 849,352 |

其中 PNG 截图 5 张、849,352 字节。统计脚本 `scripts/directory_stats_03.py` 落盘后会重新枚举目录校验，`file_count` 与 `total_bytes` 与 PowerShell `Get-ChildItem -Recurse -File` 的独立实测值完全一致。

## 8. 剩余门禁

本候选已闭环 GPT 二轮提出的 3 项前端缺陷（活动轮询停住、旧下载失败覆盖新轮次、读请求抢占后刷新按钮卡住），原 P1-A / P1-B 回归亦复跑通过。按流程仍需 GPT 只读技术复核与 Gemini 终审；协作账本（`docs/collaboration/current-state.md`）仍为 M6.1 口径，须由协调方对账。
