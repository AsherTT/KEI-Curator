# M6.2/candidate-04 DeepSeek 独立反向时序精准复验报告

2026-12-02（UTC+08:00）。本报告为 `M6.2/candidate-04` 的**只读**独立复验记录，承接 [四轮交接](m6-2-handoff-04.md) 与 GPT 三轮技术复核（`E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review-03.md`，总体结论 `failed`）给出的两条收口条件。全部新证据落盘 `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-04\`；`deepseek-acceptance-01/02/03` 原始证据与全部候选冻结目录均未改动（最近写入时间分别停留在 22:43:38、01:53:29、02:42:29）。本报告是唯一写入仓库的文件。

## 1. 结论摘要

| 项 | 结果 |
| --- | --- |
| `candidate-04` 32 文件入场/收尾校验 | 32/32 匹配，缺失 0，漂移 0，清单 SHA-256 `e9177558e4f44cc9686b921b831d35fdb36c7e6fe8f401c431f1e5c876101c73`（与派单声明一致） |
| 相对 `candidate-03` 差异 | 29 未变、**3 修改**（`CuratorPage.tsx`、`curator-session-guard.ts`、`curator-delivery.test.ts`）、0 新增、0 删除 |
| 后端 21 文件 | 21/21 匹配，0 漂移（清单 SHA-256 `c54f62e27f16f81dd177ff3dd1bf2fa39d034b1df50eb9b7496d8f35cac38533`） |
| 前端工程检查（独立复跑） | `oxlint` 87 文件 0 警告 0 错误；`node --test` **26/26 passed**、0 跳过；`tsc --noEmit && vite build` 退出码 0 |
| 真实浏览器 4 项精准复验 | **4/4 通过**：反向 P1-A、反向 P1-B（手动 + 可见性双入口）、正向续排存活、回查抢占后按钮恢复 |
| 清理与端口 | 全部临时进程已停；4174/4175/4176/8000/8002/8012/55432/55433/59362 均无监听；生产库指纹与上一轮一致，55433 维持 `shut down` |
| 本轮结论 | **通过（pass）** |

GPT 三轮提出的两条收口条件在本候选均已在**真实浏览器 + 真实构建产物**上复现为“不再发生”：
(1) 写请求挂起期间旧轮次「下载固定证据」不可启动，B 轮落地后两个按钮可用且无错误残留；
(2) 早发手动/可见性刷新晚于较新轮询返回时，界面保持 `published_deliverable`，绝不退回 `pending_quality_review`，刷新按钮恢复可用，且无泄漏定时器。

## 2. 候选身份与零漂移

- 实际分支 `codex/m3-processing`，HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`，入场与收尾 HEAD 相同（`head_unchanged_since_entry=true`）。
- 入场 `entry-candidate-verify.json`（`2026-12-02T02:59:49.670566+08:00`）：32 项全部匹配，`mismatch=[]`、`missing=[]`；`candidate-04/SHA256SUMS` 原始字节 SHA-256 复算等于派单声明的 `e9177558…101c73`。对照 `candidate-03` 得 `unchanged=29`、`modified=3`、`added=[]`、`removed=[]`，`modified_matches_expectation=true`。
- 后端快照 `backend-candidate/SHA256SUMS` 21 项（20 个 `backend/` 文件 + `frontend/openapi.json`）全部匹配，与候选内 21 个路径逐字节一致，`backend_zero_drift=true`。
- 收尾 `exit-candidate-verify.json`：32/32 与 21/21 均 0 mismatch，与入场逐文件摘要比对 `drift_since_entry=[]`。
- 入场 `git status --porcelain` 40 项（32 候选 + M6.2 交接/历史报告 + 清单外 `.codex/`），收尾为 41 项，唯一新增为本报告。本轮未执行任何 `git commit / push / checkout / reset`。

## 3. 前端工程检查（独立复跑）

执行 `pwsh -NoProfile -File scripts/frontend.ps1 -Action check`，退出码 0，日志 `logs/frontend-check.log`（`02:59:54.889` → `02:59:59.545`）：

- `oxlint src tests`：`Found 0 warnings and 0 errors`，`87 files`，96 rules，20 threads。
- `node --experimental-strip-types --test tests/unit/*.test.ts`：`tests 26 / pass 26 / fail 0 / cancelled 0 / skipped 0`，102.81 ms。其中 2 项为本候选新增的反向时序用例：`早发手动/可见性刷新晚于较新轮询返回时，不得把已发布界面退回待质检`、`写请求挂起期间阻止旧轮次下载启动，且先刷新-回查-再刷新三段重叠不提前清空刷新态`。
- `tsc --noEmit && vite build`：`✓ built in 246ms`，产物含 `dist/assets/CuratorPage-Bk5ELn-d.js 62.07 kB`，`EXITCODE=0`。

## 4. 真实浏览器 4 项场景实测

### 4.1 方法

- **真实浏览器**：`dsh-browser-cdp` 持有的 ego-browser（Chrome，CDP `:62293`），通过 CDP 直连页面目标驱动；视口由 `Emulation.setDeviceMetricsOverride` 固定为 1440×900。
- **真实前端产物**：`vite build` 后用 `vite preview`（`:4176`）加载编译产物 `/portal/curator`；页面执行真实 `fetch`、`AbortController`、`setTimeout` 定时器与真实 DOM 输入/点击。
- **隔离可控响应**：`/api/v1/curator/*` 由本地隔离桩 `scripts/stub_api_04.cjs`（`:8012`，经 Vite `KEI_API_TARGET` 代理）提供。桩支持：按请求号定向挂起/放行（`holdGet`/`holdPost`/`holdEvidence`）、按请求号定向返回体（`responseByN`）、证据 200/409 模式，并记录毫秒级事件到 `logs/stub-api.log`（单次跑完 4 场景，日志保留全量）。
- **可见性判定**：页面滚动容器使用 `content-visibility: auto`，`innerText` 对未渲染条目会漏报；所有“可见”断言均先 `scrollIntoView` 再用 `checkVisibility({contentVisibilityAuto:true})` 且宽高 > 0 复核。
- **可见性入口说明**：ego-browser 会把被测标签页置于后台（`document.visibilityState === "hidden"`），生产监听器只在 `visible` 时刷新。该入口用例先 `Page.bringToFront`，再在页面内以 `defineProperty` 把 `document.visibilityState` 固定为 `visible` 后派发 `visibilitychange`；其余仍走**生产监听器与生产刷新回调**，未替换任何页面逻辑。该处理已写入 `race-c04-verification.json` 的 `visibility_note`。
- **证据路径说明**：4 个场景使用旧式无摘要证据路径（页面按 base 路径请求，桩回填真实字节摘要），使下载能正常完成、不制造与断言无关的错误条；`?sha256=` pin 校验路径由既有单测覆盖（`curatorEvidencePath` / `curatorEvidenceBlob` 各 2 项）。该处理已写入 `evidence_url_note`。
- 脚本：`scripts/race_verify_04.cjs`；证据：`race-c04-verification.json`（总记录，生成 `2026-12-02T03:12:46+08:00`，结束 `03:13:14`）、`race-c04-case-1..4.json`、`ui-measurements-04.json`。时间线内 `at` 为 UTC，下表换算为相对用例起点的毫秒偏移。

### 4.2 反向 P1-A — 先提交 B 轮再尝试点击旧 A 轮下载（通过）

任务 A 轮已发布（`published_deliverable`，含 `evidence_url`）。时间线（相对用例起点）：

| 偏移 | 事件 |
| ---: | --- |
| +1429 ms | 载入 A 轮，`下载固定证据` 为 `{exists:true, disabled:false, text:"下载固定证据"}` |
| +1489 ms | 输入 B 轮消息并提交；`POST /api/v1/curator/tasks` 被桩挂起（`pending_n=3`） |
| +2470 ms | **POST 挂起期间**：`下载固定证据` 变为 `disabled=true`（文案仍为「下载固定证据」，未进入「校验下载中…」）；`发送` 为「发送中…」且 `disabled=true`；输入框 `readOnly=true`；脚本强行 `click()` + 派发 `MouseEvent("click")` 后，桩端 `evidence:start` 计数增量 **0**，页面网络探针 `/evidence/` 请求数 **0** |
| +2481 ms | 放行 POST，返回 B 轮可交付快照（`step_id=b222…`、`published_deliverable`） |
| +3775 ms | 真正点击 B 轮下载并由桩放行，下载完成后两控件恢复 |

- 关键断言：`evidence_requests_during_post_zero=true`、`evidence_requests_total_zero=true`（整例 A 轮下载请求数恒为 0）、`turn_b_visible=true`、`turn_b_rendered=true`（`rect.top=261, h=41`）、`download_btn_final={exists:true, disabled:false, text:"下载固定证据"}`、`new_chat_btn_final={exists:true, disabled:false, text:"新对话"}`、`alert_final=null`（表单错误条）、`all_alerts_final=[]`、`no_old_download_error=true`（无「固定证据当前不可下载」残留）、下载完成后 `download_btn_after_b_download.disabled=false`、`new_chat_btn_after_b_download.disabled=false`、`alert_after_b_download=null`。
- 这直接对照 GPT 三轮的 P1-A 复现（“先提交 B 再下载 A → B 的下载仍显示『校验下载中…』、『新对话』仍禁用”）：本候选下该顺序的下载请求根本不会发出。
- 截图 `shots/01-submit-blocks-old-download-1440.png`（1440×900，横向溢出 0）目视确认：会话为 B 轮「补充：请给出 2025 年的版本。」+「已正式发布，可交付证据 / 受控获取 · cand-uk-2」，四段进度条点亮至「4. 固定交付」，右上「新对话」为可用态，下方「下载固定证据」为可用态，**页面无任何红色错误条**。

### 4.3 反向 P1-B — 早发手动/可见性刷新晚于较新轮询返回（通过，双入口各测一次）

任务处于 `queued_check`。**关键是先挂起全部 GET 再触发早发刷新**，从而保证刷新 GET 的发起时刻早于页面 2000 ms 自动轮询。

**手动刷新入口**

| 偏移 | 事件 |
| ---: | --- |
| +1428 ms | 载入 `queued_check`（「已排队检查上游」） |
| +1488 ms | 点击「刷新任务进度」→ 早发刷新 GET **被挂起**（`pending_n=9`，载入后 **59 ms**） |
| +2375 ms | 页面 2000 ms 自动轮询到期 → 更晚发出的自动 GET 被挂起（`pending_n=10`） |
| +3085 ms | 先放行**较新**自动 GET → `published_deliverable`；页面显示「已正式发布，可交付证据」且「下载固定证据」`disabled=false` |
| +4000 ms | 再放行**更早**的刷新 GET → 返回旧 `pending_quality_review`（无 `evidence_url`） |
| +6516 ms | 2.5 s 观察窗结束：GET 计数 3 → 3（**无泄漏定时器**） |

- 断言：`published_text=true`、`pending_text=false`（「原件已取回，待质量核对发布」**从未出现**）、`download={exists:true, disabled:false, text:"下载固定证据"}`、`refresh={exists:true, disabled:false, text:"刷新任务进度"}`、`refresh_busy={exists:false}`（未卡在「正在刷新…」）、`alert=null`、`evidence_url_in_dom=true`、`leaked_poll_gets=0`、`still_published_after_window=true`。

**可见性刷新入口**（同一顺序，`visibilitychange` 触发）

| 偏移 | 事件 |
| ---: | --- |
| +8335 ms | 载入 `queued_check`；`visibility_state_before=visible` |
| +8396 ms | 派发 `visibilitychange` → 可见性刷新 GET **被挂起**（`pending_n=15`，载入后 **60 ms**） |
| +9283 ms | 自动轮询 GET 被挂起（`pending_n=16`，`poll_issued_after_early=true`） |
| +9998 ms | 先放行较新轮询 → `published_deliverable` |
| +10916 ms | 再放行更早的可见性刷新 → 旧 `pending_quality_review` |
| +13420 ms | 2.5 s 观察窗：GET 3 → 3 |

- 断言与手动入口完全一致：`published_text=true`、`pending_text=false`、两控件均 `disabled=false`、`alert=null`、`leaked_poll_gets=0`。
- 这直接对照 GPT 三轮的 P1-B 复现（“放行旧刷新后最终为 `pending_quality_review`、证据 URL 消失、总任务 GET 3 次”）：本候选下旧刷新被单调读序列无条件丢弃，界面保持已发布。
- 截图 `shots/02-late-refresh-does-not-revert-published-1440.png` 目视确认：「已正式发布，可交付证据」徽标、四段进度条点亮至「4. 固定交付」、「刷新任务进度」为可用态、下方「下载固定证据」为可用态，右侧「获取任务」显示「已正式发布，可交付证据」，**未见「待质量核对发布」**。

### 4.4 正向保留 — 先轮询后手动刷新仍续排存活（通过）

| 偏移 | 事件 |
| ---: | --- |
| +1413 ms | 载入 `queued_check` |
| +2397 ms | 自动轮询 GET #1 被挂起（`pending_n=21`） |
| +2398 ms 起 | 点击「刷新任务进度」→ 手动 GET 发出并被挂起（`pending_n=22`），随即放行并返回**相同** `queued_check`（记录于 +2402 ms） |
| +2664 ms | 放行早先挂起的自动 GET #1，返回带「旧轮询响应（不应显示）」标记的旧体 |
| +4732 ms | 服务端推进为 `discovered`，页面在 **1555 ms** 后自动显示「已发现固定版本 v2026-11」 |

- 断言：`auto_poll_1_held=true`、`manual_refresh_held=true`、`after_manual.queued_text=true`、`stale_marker_visible=false`（旧轮询体未覆盖界面）、`queued_text_after_stale=true`、`auto_poll_continued=true`、`phase_rendered=true`。
- **续排间隔实测 2008 ms**（旧轮询体放行后重新计时，期望 2000 ms），说明单调读序列没有把“先轮询后刷新”的正向路径误杀。
- 截图 `shots/03-poll-still-survives-refresh-1440.png` 目视确认：「已发现固定版本 v2026-11」、进度条点亮至「2. 检查获取」、「刷新任务进度」与「取消任务」均为可用态。

### 4.5 正向保留 — 下载回查抢占手动刷新后按钮恢复（通过）

| 偏移 | 事件 |
| ---: | --- |
| +1419 ms | 载入 `published_deliverable`（两按钮均存在） |
| +1425 ms | 点击「刷新任务进度」→ 手动 GET **被挂起**（`pending_n=29`），按钮显示「正在刷新…」且 `disabled=true` |
| +1430 ms | 点击「下载固定证据」→ 证据 GET 立即返回 **409** |
| +1430 → +3244 ms | 下载失败后立即发起回查 GET（`recheck_get_delta=1`），返回 `quality_blocked`；至 +3244 ms 观测，「刷新任务进度」已恢复 `{exists:true, disabled:false, text:"刷新任务进度"}` |
| +3246 ms | 最后放行仍挂起的旧手动 GET，界面不回退 |

- 断言：`refresh_after_recheck.disabled=false` 且文案为「刷新任务进度」（未卡在「正在刷新…」）、`refresh_busy_after={exists:false}`、`download_after_recheck.disabled=false`、`blocked_text_visible=true`、`after_old_release.refresh.disabled=false`、`after_old_release.blocked_text=true`。
- 错误提示：表单错误条为「固定证据当前不可下载：该轮次已失效。」（下载失败），另有阻断说明卡内的「当前阻断说明 / 派生发布已撤回：质量门禁未通过」（阶段说明，非错误条）。脚本以 `form [role=alert]` 与全量 `[role=alert]` 两个断言区分二者，避免把阶段说明误判为残留错误。
- 截图 `shots/04-preempted-refresh-recovers-1440.png` 目视确认：红色「质量或授权门禁阻断」徽标、阻断说明卡片、四段进度条停在「3. 质检发布」，底部「刷新任务进度」为可用态，红色提示为下载失败的说明文案。

### 4.6 视口与截图一致性

4 张截图均为 1440×900（PNG 头校验），逐张目视核对布局与文案与断言一致；每用例页面内 `overflowX = document.documentElement.scrollWidth - innerWidth` 均为 **0**。`ui-measurements-04.json` 的 `manifest_consistency` 复核：`total_json_cases=4`、`shots_on_disk=4`、`every_case_has_shot=true`、`every_shot_in_total_json=true`、`extra_names_in_manifest=[]`、`missing_from_disk=[]`——**清单中不存在任何磁盘上没有的图名**（对照三轮清单曾残留 `_probe-case2.png`）。

## 5. 清理、端口与零漂移

- 本轮只启动 `vite preview`（4176）与隔离桩（8012），**未启动**后端（8002）、`llama-server`（8000）或 55433 测试库，因此无临时 schema 需销毁、无 `pg_ctl` 停止动作。
- `cleanup-verify.json`（`2026-12-02T03:15:36.913773+08:00`）：`project_ports_all_free=true`，4174/4175/4176/8000/8002/8012/55432/55433/59362 全部无监听；`production_55432={listening:false, connected_this_round:false}`。
- 生产库 `E:\Codex存储\KEICurator-data\postgres`：system ID `7705865858197347132`、`cluster_state=in production`、`pg_control` SHA-256 `90d30b87…5ac7896`、`postmaster.pid` SHA-256 `b66234ff…b7b201a1`，与 `deepseek-acceptance-03/cleanup-verify.json` 完全一致（`production_unchanged_vs_previous_round=true`）。本轮未连接、未启停该实例。
- 测试库 `.tmp/m5-1-20261127/isolated-postgresql/data`：`cluster_state=shut down`、无 `postmaster.pid`、`pg_control` SHA-256 `7a76af29…09a01468`，与上一轮一致（`test_cluster_unchanged_vs_previous_round=true`）。
- `exit-candidate-verify.json`（`2026-12-02T03:17:43.249149+08:00`）：32 文件与 21 后端文件均 0 mismatch，`drift_since_entry=[]`、`head_unchanged_since_entry=true`。
- DSH 的 ego-browser 由 DSH 工具持有，非项目服务，复验后保留在工具会话中。
- 隔离纪律：未触碰 `55432` 数据库、`KEICurator-demo` 工作树与任何候选冻结目录；临时脚本、日志、证据 JSON、截图全部写在 `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-04\` 内。运行期一度由 `Start-Process` 把桩的 stdout/stderr 重定向到系统 TEMP（`C:\Users\Administrator\AppData\Local\Temp\stub04.*.log`，共 27 字节），已即时删除并改写到证据目录 `logs/stub-api.out.log` / `logs/stub-api.err.log`，最终 C 盘无本任务残留文件。

## 6. 继承证据（本轮未重跑，按派单要求沿用）

- **后端全量**：首轮 `deepseek-acceptance-01/runs/7610adbb8158` 六项退出码 0，JUnit 638 通过、0 失败/错误/跳过（含 13 个 Curator 获取用例），GPT 二轮/三轮已采纳；本轮 21 个后端文件零漂移，该结论继续适用。
- **双入口计量**：父 Agent 10 次调用 / 33,618.38 ms / 32,327 + 3,567 tokens；Portal Curator 规划器 1 次 / 3,796 ms / 529 + 385 tokens；两次场景合计 11 次 / 37,414.38 ms / 32,856 + 3,952 tokens（`deepseek-acceptance-02/entrypoints/*`）。
- **直接 M5 5 次计时**：384.648 / 375.257 / 379.778 / 389.618 / 427.504 ms，中位数 384.648 ms，五次均为固定表格 12 行。
- **未执行项**：Roboflow 带凭据现场测试与 Hugging Face 真实远端仍为 `not run`（沿用首轮结论，由 GOV.UK 真实受控来源满足“至少一个真实来源”的阶段要求）；本轮按派单未启动 `llama-server` 与 55433 测试库。

## 7. 证据清单

`E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-04\`：

- `entry-candidate-verify.json`（`02:59:49`）、`exit-candidate-verify.json`（`03:17:43`）、`cleanup-verify.json`（`03:15:36`）
- `race-c04-verification.json`（总记录 + 4 用例时间线/断言 + 方法说明）、`race-c04-case-1..4.json`
- `ui-measurements-04.json`（截图字节、SHA-256、像素尺寸、清单一致性）、`stub-control.json`
- `shots/01-submit-blocks-old-download-1440.png`、`shots/02-late-refresh-does-not-revert-published-1440.png`、`shots/03-poll-still-survives-refresh-1440.png`、`shots/04-preempted-refresh-recovers-1440.png`（4 张 1440×900）
- `logs/`：`frontend-check.log`、`stub-api.log`（单次跑完 4 场景全量 39 条）、`stub-api.out.log`、`stub-api.err.log`、`stub-api.pid`、`vite-preview.log`、`vite-preview.err.log`、`race-run-01-all.log`
- `scripts/`：`entry_verify_04.py`、`exit_verify_04.py`、`cleanup_verify_04.py`、`shots_manifest_04.py`、`directory_stats_04.py`、`stub_api_04.cjs`、`race_verify_04.cjs`
- `directory-stats-04.json`（见下）

### 7.1 精确目录统计

在所有其它证据写完后由脚本实测，并迭代至固定点（统计文件自身也计入）：

| 范围 | 文件数 | 字节数 |
| --- | ---: | ---: |
| 目录合计 | **30** | **858,686** |
| 根目录 | 11 | 87,601 |
| `logs/` | 8 | 17,883 |
| `scripts/` | 7 | 66,143 |
| `shots/` | 4 | 687,059 |

其中 PNG 截图 4 张、687,059 字节。`file_count` 与 `total_bytes` 由脚本在落盘后重新枚举目录复核至数字稳定（`stabilized_after_writes=1`），与 PowerShell `Get-ChildItem -Recurse -File` 的独立实测值一致；清单不含任何不存在的残留图名。

## 8. 剩余门禁与说明

- 本候选已闭环 GPT 三轮提出的两项反向时序 P1，并保留三轮原有的“续排存活”与“回查抢占后按钮恢复”两项正向行为。
- 按流程仍需 GPT 只读技术复核（四轮）与后续终审；协作账本（`docs/collaboration/current-state.md`）仍为 M6.1 口径，须由协调方对账。
- 按派单只读边界，本报告是本轮唯一写入仓库的文件，未同步文档索引；索引与引用更新留给协调方。
