# M6/candidate-04 大阶段增量验收报告（DeepSeek / dsh 独立只读复验）

- **日期**：2026-12-02
- **验收角色**：DeepSeek（`dsh`）独立只读测试与真实浏览器验收
- **交接基线**：[m6-major-handoff-04.md](m6-major-handoff-04.md)
- **冻结候选**：`M6/candidate-04`（`E:\Codex存储\KEICurator-m6-major\candidate-04\SHA256SUMS`，40 文件）
- **上一轮裁定**：[m6-major-gpt-tech-review-03.md](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-03.md)（`needs_fix_before_human_review`）
- **本轮证据目录**：`E:\Codex存储\KEICurator-m6-major\deepseek-major-04\`
- **本报告未改动**：[m6-major-acceptance-report-02.md](m6-major-acceptance-report-02.md)（31,451 字节，SHA-256 `6ace1d52428b0905494536548534452750634be4ab17bf748f37ec4070c8edc5`）与 [m6-major-acceptance-report-03.md](m6-major-acceptance-report-03.md)（20,729 字节，SHA-256 `ca8369ea071b3bae4cbf163061fc8c0107aa1ef6a353acfa04d02baf2a20258e`）均保持原样

## 0. 结论摘要

| 验收项 | 结果 |
|---|---|
| 入场 `candidate-04` 40 文件复算 | **40/40 ok，0 mismatch，0 missing**；清单 SHA-256 `6f169f01b2667ff2aed35aaff0f4c607dd5376c674fdd07e97c0a407e87e1980`（与交接预期一致） |
| 相对 `candidate-03` 差异 | **新增 0、修改 2、未变 38、移除 0**（与交接声明完全一致） |
| 独立 `frontend.ps1 -Action check` | **退出码 0**：oxlint 87 文件 0 warning / 0 error；`node --test` **30/30 passed，0 failed，0 skipped**；`tsc --noEmit && vite build` 成功（2,395 模块，255 ms） |
| 单一任务 (a)→(h) 同摘要追问序列 | **通过**：8 个断点全部落在期望锚点，确认前追问不再抢占调查卡 |
| 最终帧 `read_image` 回执 | **4/4**，逐张原生回执与磁盘 PNG 的 SHA-256、字节数、尺寸三方一致 |
| 收尾复算 | **40/40 ok，0 mismatch**；4273/4328 已关闭，55432/55433 全程未监听、未触碰 |
| 收尾顺序 | 先停服务并确认端口清空 → 生成 `cleanup-verify.json` → **最后一步**生成 `exit-candidate-verify.json`；此后未再启动任何服务、未补拍 |

**继承声明（不重跑）**：`candidate-04` 相对 `candidate-03` 仅 2 个前端文件变更，其余 38 文件（含 100% 后端源码与测试、迁移 `0009`/`0010`、`frontend/openapi.json`、`frontend/src/api/generated/schema.ts`、`CuratorPage.tsx`、`EvidenceCard.tsx`、`frontend/src/components/ui/table.tsx`、`executeCuratorSubmit`/`executeCuratorCancel`）逐字节未变。据此**完整继承** `candidate-02`/`candidate-03` 已由 GPT 复核通过的结论：后端 672 项 pytest 全量（0 failed/errors/skipped）、Ruff/format/mypy、SPX-1 与 SPX-2 后端 HTTP 探针、Qwen3-4B 真实模型计量、晚到追问与取消竞态、S-1 真实键盘滚动与多行换行。本轮**未启动 55433 数据库、未运行后端 pytest、未访问 55432**。

## 1. 入场零漂移与相对 candidate-03 精确差异

### 1.1 入场复算（`entry-candidate-verify.json`）

- 清单文件：`E:\Codex存储\KEICurator-m6-major\candidate-04\SHA256SUMS`
- 清单 SHA-256：`6f169f01b2667ff2aed35aaff0f4c607dd5376c674fdd07e97c0a407e87e1980`
- `manifest.json` SHA-256：`a9ae50ba132780f41dc514dcff1d047cb640204099b043486d2d0d629f92ab52`
- 行数 40、唯一路径 40、重复 0；逐行对**仓库工作树**复算 **ok=40 / mismatch=0 / missing=0**
- 复核方式说明：清单中的路径是仓库相对路径，冻结目录只存放 `SHA256SUMS` 与 `manifest.json`，故逐行比对对象为 `E:\通用Agent工作区\projects\KEICurator` 下的同名文件

### 1.2 相对 candidate-03（`candidate-diff-vs-03.json`）

| 类别 | 数量 | 明细 |
|---|---|---|
| 新增 | **0** | — |
| 修改 | **2** | `frontend/src/features/curator/curator-session-guard.ts`、`frontend/tests/unit/curator-delivery.test.ts` |
| 未变 | **38** | 含 100% 后端源码与测试、迁移 `0009`/`0010`、`frontend/openapi.json`、`CuratorPage.tsx`、`EvidenceCard.tsx`、`table.tsx` |
| 移除 | **0** | — |

对照基线 `candidate-03/SHA256SUMS`（SHA-256 `40c444fff96a6f64fe91c371891667456679c34bf710e2e7816baab6490c7070`）逐键比对得出，与交接 §1 声明**逐项吻合**。

### 1.3 修复的代码位置（只读复核，未改动）

`curator-session-guard.ts` 第 169–220 行新增 `PROPOSAL_TURN_STATUSES = {'needs_authorization', 'partial', 'no_results'}`，并在 `investigationAnchorIndex` 的摘要匹配分支与兜底分支同时限定该集合；而 `_followup` 回显的 `AcquisitionPhase`（如 `awaiting_admission`、`failed`）与该集合**零交集**。这与后端 `_finish` 只写 `ResultStatus`、`_followup` 只写阶段名的事实一致，从类型层面切断同摘要追问抢占锚点的路径。

## 2. 独立前端工程检查

命令：`pwsh -NoProfile -ExecutionPolicy Bypass -File scripts/frontend.ps1 -Action check`
日志：`deepseek-major-04/logs/frontend-check.log`

| 步骤 | 结果 |
|---|---|
| `oxlint src tests` | `Found 0 warnings and 0 errors`，**87 文件**，96 rules，9 ms |
| `node --experimental-strip-types --test tests/unit/*.test.ts` | `tests 30 / pass 30 / fail 0 / cancelled 0 / skipped 0 / todo 0`，106.71 ms |
| `tsc --noEmit && vite build` | 成功，**2,395 modules transformed**，`built in 255ms` |
| 整体退出码 | **0** |

新增回归用例在日志中可见：`模型额度用尽但已绑定获取时仍允许状态追问，且确认后真实不同 step_id 下调查锚点与失败摘要均正确`（对应本轮修复的待准入同摘要追问序列）。

## 3. 单一任务 `bcdp_*` 实测：确认前同摘要追问 + 准入/获取/刷新 + 范围变更同序列

### 3.1 测试台与合规

- **构建产物**：`frontend/dist`（由 §2 的 `vite build` 产出）。
- **临时预览**：以 vite JS API 启动 `preview`，`root=frontend`、`127.0.0.1:4273`、`strictPort`、`configFile=false`，`/api` 反向代理到 `127.0.0.1:4328`。启动器 `deepseek-major-04/stubs/preview-04.mjs`。
- **本地隔离可控桩**：`deepseek-major-04/stubs/curator-stub-04.mjs`（Node 原生 `http`，无外部依赖），按冻结后端 `_present`/`_followup`/`_settle_followup` 的真实响应形状构造：待准入时 `acquisition.phase='awaiting_admission'` 且 `status_detail=investigation.summary`；进度追问写入 `status='awaiting_admission'` 且 `summary` 与 `investigation.summary` **逐字相同**，`task.step_id` 保持不变。
- **工具合规**：全部导航、点击、文本输入、`page.reload()`、视口设置与截图**均通过 `dsh-browser-cdp` 插件原生工具**（`bcdp_script`/`bcdp_js`/`bcdp_screenshot`/`bcdp_space`/`bcdp_navigate`/`bcdp_cdp`）完成，`direct_websocket_cdp_used=false`。截图前隐藏插件光标遮罩 `#ego-agent-cursor-overlay`，不改变应用 DOM 语义。
- **单一任务铁律**：(a)→(h) 全序列在**同一条任务 ID `27750c03-1b0d-4389-80dc-d2a1af8f7954`** 与同一次浏览器会话内一气呵成，4 张截图均出自该次运行，无跨运行混拼。
- **结构化证据**：`deepseek-major-04/probes/preadmit-anchor-04.json`。

### 3.2 完整实测表

读取对象：最近一层 `[data-slot="message-scroller-item"]` 的 `data-turn-step-id`、`data-turn-index`、`data-message-id`，并核对调查卡 `[aria-label="外部候选来源比较"]` 是否落在该容器内。

| 步骤 | 动作 | `task.step_id` | 新增轮次 | 锚点 `index` | 锚点 `step_id` | 锚点 `message_id` | 提案摘要 | 期望 | 判定 |
|---|---|---|---:|---|---|---|---|---|---|
| (a) | 初始待准入 | `bb843ad7…` | `turns[0]` message / `needs_authorization` / summary=`已找到可供人工确认的受控来源。请先核对候选的覆盖和许可。` | **0** | `bb843ad7-a746-4cd0-8513-4c2ea20e7e36` | `bb843ad7-…:message:0` | `482f2dc736fb` | 0 / S0 | ✅ |
| (b) | 准入前真实发送「现在到哪一步了」 | `bb843ad7…`（**未变**） | `turns[1]` message / `awaiting_admission` / summary **逐字等于** `investigation.summary` | **0** | `bb843ad7-…` | `bb843ad7-…:message:0` | `482f2dc736fb` | 0 / S0 | ✅ |
| (c) | 真实点击「核对来源与许可」→「确认来源准入」 | `d7532c41…` | `turns[2]` admit / `source_admitted` | **0** | `bb843ad7-…` | `bb843ad7-…:message:0` | `482f2dc736fb` | 0 / S0（**绝不移至 1**） | ✅ |
| (d) | 真实点击「提交获取任务」 | `864ce309…` | `turns[3]` acquire / `queued_check` | **0** | `bb843ad7-…` | `bb843ad7-…:message:0` | `482f2dc736fb` | 0 / S0 | ✅ |
| (e) | 真实 `page.reload()` | `864ce309…` | —（恢复后 4 轮） | **0** | `bb843ad7-…` | `bb843ad7-…:message:0` | `482f2dc736fb` | 0 / S0 | ✅ |
| (f) | 真实发送「改找 2026-09 月表，仍然只用于内部分析。」 | `f3531ff0…` | `turns[4]` message / `needs_authorization` / 新 proposal 与新 summary | **4** | `f3531ff0-6a20-4efe-bf54-23793ed866ef` | `f3531ff0-…:message:4` | `c924ad4057bd`（原 `482f2dc736fb`） | 切换至 4 / S4 | ✅ |
| (g) | 新提案准入前真实再次发送「现在到哪一步了」 | `f3531ff0…`（**未变**） | `turns[5]` message / `awaiting_admission` / summary **逐字等于**新 `investigation.summary` | **4** | `f3531ff0-…` | `f3531ff0-…:message:4` | `c924ad4057bd` | 仍为 4 / S4 | ✅ |
| (h1) | 新提案真实点击准入（S6） | `4648c4d7…` | `turns[6]` admit / `source_admitted` | **4** | `f3531ff0-…` | `f3531ff0-…:message:4` | `c924ad4057bd` | 4 / S4 | ✅ |
| (h2) | 新提案真实点击提交获取（S7） | `d3577ff3…` | `turns[7]` acquire / `queued_check` | **4** | `f3531ff0-…` | `f3531ff0-…:message:4` | `c924ad4057bd` | 4 / S4 | ✅ |
| (h3) | 新提案真实 `page.reload()` | `d3577ff3…` | —（恢复后 8 轮） | **4** | `f3531ff0-…` | `f3531ff0-…:message:4` | `c924ad4057bd` | 4 / S4（**绝不移至 5**） | ✅ |

**结论**：8 个断点（a–h）与 10 次读取全部命中期望锚点，`drifted_to_1=false`、`drifted_to_5=false`。修复前 GPT 复现的「准入后 0→1」「新提案准入后 4→5」两处漂移在本候选上**不再出现**。

### 3.3 桩侧轮次事实（交叉核对）

`GET /__ctl/state` 返回该任务 8 条轮次，与浏览器 DOM 读取逐条一致：

| index | step_id | action | status |
|---:|---|---|---|
| 0 | `bb843ad7-a746-4cd0-8513-4c2ea20e7e36` | message | needs_authorization |
| 1 | `7909a3f8-e08c-4d04-93d4-aed725b52e92` | message | awaiting_admission |
| 2 | `d7532c41-87ee-4e9c-bdd9-21f1839a19f8` | admit | source_admitted |
| 3 | `864ce309-ffec-4e5f-a1f9-335404573c96` | acquire | queued_check |
| 4 | `f3531ff0-6a20-4efe-bf54-23793ed866ef` | message | needs_authorization |
| 5 | `6f644605-6ddc-4df4-adde-edc9db51cb54` | message | awaiting_admission |
| 6 | `4648c4d7-390d-4812-a6a7-aa0a61c8acb5` | admit | source_admitted |
| 7 | `d3577ff3-48c2-4312-b47d-7c236409e3be` | acquire | queued_check |

轮次 1 与轮次 5 的 `summary` 分别与两版 `investigation.summary` 逐字相同，这正是修复前触发漂移的输入形状；本候选下锚点仍分别停在 0 与 4。

## 4. 最终帧 `read_image` 回执清单（`shot-manifest-04.json`）

4 张最终帧均为 **1440×900**（`cdp('Emulation.setDeviceMetricsOverride', {width:1440,height:900,deviceScaleFactor:1})`），逐张调用 `read_image` 目视核对，原生回执与磁盘文件三方一致。

| # | 文件 | 字节 | SHA-256 | 原生回执 | 目视要点 |
|---:|---|---:|---|---|---|
| 01 | `01-preadmit-after-admit-anchor0.png` | 191,317 | `6f0545356c261ba60645f13cd86edcffd9480a0f295b3105c1be8de3bd06239f` | `sha256:6f054535…6239f` ✅ | 确认准入后画面停在第 0 轮：原需求气泡 + Curator 摘要 + 调查卡（提案摘要 `482f2dc736fb`），卡片标签「来源已准入，待提交受控获取」；右栏「获取任务」为「来源已准入，待提交获取 27750c03」 |
| 02 | `02-preadmit-after-acquire-reload-anchor0.png` | 189,115 | `876d020cad36ec55206200b73ee9e129e621aab0dbe9b6e0195c2eb8688c6992` | `sha256:876d020c…c6992` ✅ | 真实刷新后仍在第 0 轮：调查卡标签「已排队检查上游」，右栏「已排队检查上游 27750c03 / 受控检查已排队。」 |
| 03 | `03-scope-preadmit-after-admit-anchor4.png` | 191,577 | `f51354c774e8b97697780516b4369756ab801dbe8153063277379c6206e49e58` | `sha256:f51354c7…49e58` ✅ | 范围变更后锚点切至第 4 轮：气泡「改找 2026-09 月表，仍然只用于内部分析。」+ 新调查卡（提案摘要 `c924ad4057bd`，v2），标签「来源已准入，待提交受控获取」 |
| 04 | `04-scope-preadmit-after-reload-anchor4.png` | 189,387 | `1d9f8462a793002db51f1a82182f031241f120d1efd7613319575fad112075d4` | `sha256:1d9f8462…075d4` ✅ | 新提案获取后真实刷新，仍稳定在第 4 轮：新调查卡标签「已排队检查上游」，右栏「已排队检查上游 27750c03」 |

**回执合计 4/4**，全部为 1440×900，未混入任何其它运行或其它任务的帧。

## 5. candidate-03 两条任务轨迹的归属更正表

> 本节**只做归属更正**，不修改 [m6-major-acceptance-report-03.md](m6-major-acceptance-report-03.md) 原文，也不改动 `deepseek-major-03/shots/` 下任何原图。更正依据为 GPT 复核 §2 的原生序号记录与本轮重新核对的原图内容。

| 任务 ID | 原生动作与 DOM 事实 | 应归属的最终帧 |
|---|---|---|
| `6cefbffd-8057-4320-8fab-eaaf2609fd99` | seq 1581。初始、正常追问、失败追问与**真实 `page.reload()`** 后均为 `03bda225… / index 0 / 8208dda19931`；范围变更产生 `e0eb2951… / index 5 / 1c7c7d922b01` | **图 01–06**，其中**图 05** 对应此次真实刷新、**图 06** 为范围变更后 `1c7c7d922b01` |
| `fce20a95-6374-4c5c-847e-f6e519e66bf6` | seq 1851。初始与两次追问为 `675a1c74… / index 0 / e0c3d5e2b765`；改范围后真实点击准入、获取与追问为 `f7ba5cd5… / index 5 / c9ef7e3742df`；**此段没有执行失败后刷新** | **图 06b**（最终 1440×900 帧生成于 seq 1865） |

**更正要点**：`m6-major-acceptance-report-03.md` §3.1、§5、结构化场景与图录把第一条轨迹的刷新帧与图片接到了第二条轨迹，导致图 05/06 的归属错位。图 06 与 06b 上的提案摘要（`1c7c7d922b01` 与 `c9ef7e3742df`）可直接印证该错配。编制人工复核材料时，须按上表分列任务、step、提案摘要、截图与序号，并保留原图与旧报告不动。

## 6. 收尾与合规

| 项目 | 结果 |
|---|---|
| 收尾顺序 | ①关闭浏览器任务空间 `m6-candidate-04-preadmit-anchor`；②停止 `vite preview 4273` 与桩 `4328`；③复查 4273/4328/4173/4318/5173/55432/55433 全部无监听；④生成 `cleanup-verify.json`（9:25:34）；⑤**最后一步**生成 `exit-candidate-verify.json`（9:25:35，晚于 cleanup）。此后未再启动任何服务、未补拍截图 |
| 退出复算 | 40/40 ok，0 mismatch，0 missing；清单 SHA-256 仍为 `6f169f01b2667ff2aed35aaff0f4c607dd5376c674fdd07e97c0a407e87e1980` |
| 端口 | 4273 / 4328 / 4173 / 4318 / 5173 均无监听；**55432 / 55433 全程无监听、未触碰** |
| 数据库与 demo | 未连接 `55432`、未启动 `55433`、未触碰 `KEICurator-demo` |
| 写入范围 | 仅 `docs/development/stages/m6/m6-major-acceptance-report-04.md` 与 `E:\Codex存储\KEICurator-m6-major\deepseek-major-04\`；未向 C 盘写入任何文件 |
| Git | 未执行 `commit / push / merge / checkout` |
| 旧报告 | `m6-major-acceptance-report-02.md`（`6ace1d52…`）与 `m6-major-acceptance-report-03.md`（`ca8369ea…`）逐字节未变 |

## 7. 证据索引

| 证据 | 路径 |
|---|---|
| 入场复算 | `deepseek-major-04/entry-candidate-verify.json` |
| 相对 candidate-03 差异 | `deepseek-major-04/candidate-diff-vs-03.json` |
| 前端检查日志 | `deepseek-major-04/logs/frontend-check.log` |
| 单一任务 (a)→(h) 实测记录 | `deepseek-major-04/probes/preadmit-anchor-04.json` |
| 最终帧与原生回执 | `deepseek-major-04/shot-manifest-04.json`、`deepseek-major-04/shots/` |
| 隔离桩与预览启动器 | `deepseek-major-04/stubs/curator-stub-04.mjs`、`deepseek-major-04/stubs/preview-04.mjs` |
| 收尾与退出复算 | `deepseek-major-04/cleanup-verify.json`、`deepseek-major-04/exit-candidate-verify.json` |
