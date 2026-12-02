# M6.2 独立只读复验报告 · 第五轮（`M6.2/candidate-05`）

2026-12-02。复验对象为 `M6.2/candidate-05`（[五轮交接](m6-2-handoff-05.md)），承接 GPT 四轮只读技术复核 `failed` 的两项收口条件：修复「旧轮询先返 401/404、较新刷新随后成功时丢失任务 ID」的回归，以及必须由独立测试者**实际调用指定 `dsh-browser-cdp` 插件（`bcdp_*`）**完成真实浏览器取证。本轮为 READ-ONLY 复验：不修改产品代码、测试代码、配置或既有 `deepseek-acceptance-01..04` 证据，唯一写入仓库的文件是本报告。

## 0. 结论

**通过。** 16 项行为断言全部成立：候选与后端清单零漂移、前端工程检查独立复跑一致、四项浏览器场景（含两项反向 P1 回归）在真实 Vite preview + 本地隔离可控桩上全部符合预期，且全部取证由 `bcdp_*` 插件工具完成（直连 WebSocket CDP 脚本 0 次）。清理后全部跟踪端口无监听、`55432` 未连接且指纹与上轮一致、`55433` 维持 `shut down`。

## 1. `bcdp_*` 插件调用清单（本轮强制项）

本轮所有浏览器导航、DOM 交互、时序控制、断言与截图**全部**通过 `dsh-browser-cdp` 插件执行，未写任何独立 Node 脚本直连 Chrome CDP 端口：

| 工具 | 本轮实际用途 | 使用次数（约） |
| --- | --- | --- |
| `bcdp_status` | 复验开始前确认插件就绪（`available: true`，`toolFace.live = 24`，`exitCode: 0`） | 1 |
| `bcdp_help` | 读取插件工具索引（overview / tools / observe / navigate / script / wait / network）以确认可用工具面 | 6 |
| `bcdp_navigate` | 打开 `http://127.0.0.1:4177/portal/curator`（`reused: false`，标题 `KEI-Curator`） | 1 |
| `bcdp_page_info` | 读取页面 URL/标题/视口/滚动与人机验证状态（`humanCheck.detected = false`） | 3 |
| `bcdp_js` | 读取 `innerWidth/innerHeight/devicePixelRatio/scrollWidth/clientWidth` 用于视口校准与溢出测量 | 4 |
| `bcdp_cdp` | `Emulation.setDeviceMetricsOverride`、`Emulation.clearDeviceMetricsOverride`、`Target.getTargets`（仅度量，不承载业务交互） | 5 |
| `bcdp_script` | 全部 4 项场景的驱动脚本：`page.goto`、`page.getByRole('button', {name}).click()`、`page.locator('#curator-message').fill()`、`page.evaluate` 断言、`fetch.server` 控制隔离桩并读取桩日志、`ego` 光标控制 | 约 16 次执行（含调试与截图态复跑） |
| `bcdp_screenshot` | 4 张 1440×900 证据截图（`hideCursor: true`，路径直指 `deepseek-acceptance-05/shots/`） | 约 8（含校准与重拍） |

插件内 `cdp()` 仅用于**视口/窗口度量**（`Emulation.*`、`Target.getTargets`、`Browser.setWindowBounds`），未用于任何页面导航、接口请求或断言；所有业务交互与断言均走 `page.*` 与 `fetch.server`。

## 2. 入场与收尾零漂移校验

| 校验项 | 结果 |
| --- | --- |
| `candidate-05/SHA256SUMS` | **32 文件 / 0 mismatch**，清单 SHA-256 `2c56b58f7c5b5aef107e9690519e8bddffa795a4fbe0fb41abeb1b3dc33c2869`（与交接声明一致） |
| `backend-candidate/SHA256SUMS` | **21 文件 / 0 mismatch**，清单 SHA-256 `c54f62e27f16f81dd177ff3dd1bf2fa39d034b1df50eb9b7496d8f35cac38533` |
| 相对 `candidate-04` 差异 | 29 未变、**3 修改**（`CuratorPage.tsx`、`curator-session-guard.ts`、`curator-delivery.test.ts`）、0 新增、0 删除 —— 与交接声明逐项一致 |
| 收尾复算 | 32 + 21 文件仍 0 mismatch，变化集合仍为同一 3 文件 |
| Git | 分支 `codex/m3-processing`，HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`；收尾校验时 `git status --porcelain` 42 项，写入本报告后为 43 项（相对四轮 41 项仅新增本报告这一项，其余未变动） |

证据：`deepseek-acceptance-05/entry-candidate-verify.json`、`exit-candidate-verify.json`（均为真实动态时间戳）。

## 3. 前端工程检查（独立复跑）

`pwsh -NoProfile -File scripts/frontend.ps1 -Action check`，退出码 **0**（日志 `logs/frontend-check.log`）：

- `oxlint src tests`：**0 warnings, 0 errors**，87 files（96 rules, 20 threads）
- `node --experimental-strip-types --test tests/unit/*.test.ts`：**27 passed / 0 failed / 0 skipped**（`duration_ms 106.9`），其中包含本轮新增用例「旧轮询先返 401/404 而较新刷新随后成功时，不丢失任务 ID 且继续轮询；单独有效 401/404 正常清理会话」
- `tsc --noEmit && vite build`：退出码 0，`✓ 2395 modules transformed`，`✓ built in 264ms`

与四轮（26/26）相比单测数由 26 增至 27，与交接声明的补齐用例一致。

## 4. 浏览器实测（`bcdp_*` 插件，1440×900）

环境：Vite preview `http://127.0.0.1:4177`（`KEI_API_TARGET=http://127.0.0.1:8013`）+ 本地隔离可控桩 `http://127.0.0.1:8013`（纯内存，无数据库连接，日志直写 E 盘）。未启动 `llama-server`、后端 API 或 `55433` 测试库。视口经 `Emulation.setDeviceMetricsOverride` + `Browser.setWindowBounds` 校准，页面实测 `innerWidth=1440, innerHeight=900, devicePixelRatio=1`，`overflowX = scrollWidth - clientWidth = 0`。

### 4.1 场景 1 — 旧轮询先返 401 / 404，较新手动刷新随后返回 `200 discovered`

任务 `T1 = 7a1c0d10-1111-4c2b-9a51-0000000000a1`，`queued_check` 载入后开启桩端挂起，等 2000ms 定时轮询 GET #1 在途，再点「刷新任务进度」触发较新 GET #2 在途。

| 子轮 | GET#1（较早轮询） | GET#2（较新刷新） | 会话存储 | 错误条 | 续排轮询 | 后续消息归属 |
| --- | --- | --- | --- | --- | --- | --- |
| 401 | 先放行 → `401` | 后放行 → `200 discovered` | `T1` 完整保留 | 无 | 1955ms 后发出（`next_poll_issued = true`） | `POST /curator/tasks` 1 次，`task_id = T1` |
| 404 | 先放行 → `404` | 后放行 → `200 discovered` | `T1` 完整保留 | 无 | 1969ms 后发出 | `POST /curator/tasks` 1 次，`task_id = T1` |

两轮共同满足：页面显示「已发现固定版本」，无 `role="alert"` 错误条；`sessionStorage.getItem('kei.curator.task.v1') === T1`；较新刷新后按钮恢复（`新对话|E`、`刷新任务进度|E`、`下载固定证据|E`）；提交后续消息时 `POST /api/v1/curator/session` 调用数 **0**，`POST /api/v1/curator/tasks` 请求体 `task_id === T1`。桩日志中 GET#1 的 `get:error` 记录（401/404）先于 GET#2 的 `get:ok … phase=discovered`，时序与断言一致。

**目视核对**（`read_image`）：`shots/01-stale-401-404-refresh-keeps-task-1440.png` 显示对话区「已发现固定版本 v2026-11，可提交受控获取。」、进度卡徽标「已发现固定版本」、右侧「获取任务」徽标同为已发现固定版本并显示任务短 ID `7a1c0d10`，底部无红色错误条，「下载固定证据」按钮可见且可用。

### 4.2 场景 2 — 无更新读在途时，单独收到有效 401 / 404 正常清理

任务 `T2 = 3f5a7b90-2222-4c3d-9e64-0000000000b2`，只挂起一次自动轮询，不点任何手动刷新（该读即最新在途读）。

| 子轮 | 单独错误 | `sessionStorage` | 错误提示 | 2.5s 内新增 GET | 待处理请求 |
| --- | --- | --- | --- | --- | --- |
| 404 | `404` | `null`（已清空） | 「任务不存在或已失效。」 | **0** | 0 |
| 401 | `401` | `null`（已清空） | 「会话已失效，请重新开始对话。」 | **0** | 0 |

**目视核对**：`shots/02-valid-404-clears-session-1440.png` 显示会话已回到空态（「需要查找什么数据？」+ 三条快捷提示），右侧「当前需求」全部为「待补充」、「获取任务」为「暂无获取任务」，输入框上方红色错误条「任务不存在或已失效。」清晰可见，发送按钮禁用。

### 4.3 场景 3 — 反向 P1-A：先提交 B，挂起 POST 期间旧 A 下载禁用且请求 0

任务 `T3 = c4e6f8a2-3333-4d5e-8b76-0000000000c3`，A 轮为 `published_deliverable` 且带 `evidence_url`（下载按钮可用）。输入后续消息提交 B 轮，桩端挂起该 POST。

| 时点 | 按钮状态 | 桩端 evidence 请求 | 错误条 |
| --- | --- | --- | --- |
| 提交前 | `下载固定证据|E`、`新对话|E` | 0 | 无 |
| POST 挂起中 | `下载固定证据|D`、`新对话|D`、`发送中…|D` | 强制点击后仍为 **0**（增量 0） | 无 |
| B 轮落地后 | `下载固定证据|E`、`新对话|E` | — | 无 |

挂起期间以 `page.evaluate` 强制点击旧下载按钮，按钮 `disabled=true`，桩端未记录任何 `evidence` 请求。放行 POST 返回 B 轮后两按钮恢复可用，无错误条。**目视核对**：`shots/03-submit-blocks-old-download-1440.png` 显示 A 轮已发布内容、输入框保留待发送文本、「发送中…」按钮与灰化的「新对话」、灰化的「下载固定证据」，无错误条。

### 4.4 场景 4 — 反向 P1-B：早发手动刷新晚于后发轮询返回 `pending_quality_review` 不退回待质检

任务 `T4 = f7a1b2c3-4444-4e5f-9a08-0000000000d4`，起点 `discovered`（活动阶段持续 2000ms 轮询）。桩端挂起 GET 后：先点「刷新任务进度」→ 手动刷新请求序号 **289**（较早）；随后定时器发出自动轮询 → 序号 **290**（较新）。

1. 先放行 #290 → `published_deliverable`，页面切到「已正式发布，可交付证据。」
2. 再放行 #289 → `pending_quality_review`（必须被丢弃）

结果：界面**保持** `published_deliverable`（`still_published = true`，`reverted_to_pending_review = false`），「刷新任务进度」与「下载固定证据」均可用，无错误条；随后 2.5s 窗口内新增 GET **0**（无泄漏）。桩日志显示 #290 先 `get:ok phase=published_deliverable`，#289 后 `get:ok phase=pending_quality_review`，页面未采纳后者。**目视核对**：`shots/04-late-refresh-keeps-published-1440.png` 显示「已正式发布，可交付证据。」、四段进度徽标（固定交付高亮）、右侧获取任务徽标「已正式发布，可交付证据」与任务短 ID `f7a1b2c3`、下载按钮可用、无错误条。

### 4.5 截图与清单 1 对 1

| 文件 | 尺寸 | 字节 | SHA-256 |
| --- | --- | ---: | --- |
| `01-stale-401-404-refresh-keeps-task-1440.png` | 1440×900 | 183,638 | `f6f3dbdbd6e74bca40d25a063b10f9a97e3c6e5c569565433edbf7e88b0e2c37` |
| `02-valid-404-clears-session-1440.png` | 1440×900 | 166,403 | `466bb1e0c53a36c7f52cdbf23e284f4ee32a13fed3a2b9a7981beca554047d0f` |
| `03-submit-blocks-old-download-1440.png` | 1440×900 | 170,257 | `003b2e3db26e85309241085e8390512ab549d136e3fa02acfd83002e207553a0` |
| `04-late-refresh-keeps-published-1440.png` | 1440×900 | 170,771 | `060ed99794f4e182c56bfd418208207e05356104fabe09706459e684ce64e6a8` |

四张截图由 `bcdp_screenshot` 保存，逐张以 `read_image` 目视核对；`ui-measurements-05.json` 的清单与磁盘 4 图**严格 1 对 1 匹配**（文件名、字节数、SHA-256、1440×900、`overflow_x = 0` 全部一致，复算 `ALL_MATCH True`）。

## 5. 请求归属与桩日志断言

- 场景 1：两轮各 1 次 `POST /api/v1/curator/tasks`，`task_id` 均为 `T1`；`POST /api/v1/curator/session` 增量 **0/0**。
- 场景 2：会话清空后 2.5s 内 GET 增量 **0**，桩端 `pending` 为 0。
- 场景 3：POST 挂起期间 `evidence` 请求增量 **0**；该 POST 的 `task_id = T3`。
- 场景 4：#289/#290 为同一任务的两次 GET，#290 先返回、#289 后返回；界面采纳较新者，2.5s 内 GET 增量 **0**。
- 桩日志 `logs/stub-api.log` 共 **398** 行，SHA-256 记录于 `race-c05-verification.json`；各场景的日志窗口按请求序号切片随记录落盘。

## 6. 清理与隔离

`cleanup-verify.json`（真实动态时间戳 `2026-12-02T03:51:29+08:00`）判定 **pass**：

- 临时服务已停止：Vite preview `:4177`、隔离桩 `:8013`（均 `stopped: true`）。
- 跟踪端口 4173/4174/4175/4176/4177/5173/8000/8002/8012/8013/55432/55433/59362 全部无监听。
- `55432` 生产集群：未连接；`global/pg_control` SHA-256 `90d30b87672fcc015ad99de74c0688da7e6d912fa89c4293074daab2c5ac7896`、`postmaster.pid` SHA-256 `b66234ff81446b353a74e845c81a01c4c57604256a6e00791b650d63b7b201a1`、system_id `7705865858197347132`、状态 `in production`，与四轮清理原件逐项一致。
- `55433` 测试集群：无 PID 文件、`pg_control` SHA-256 `7a76af298da459d32894f4b2c6cb2b020d66c8f315dad7b4f910c08809a01468`、状态 **`shut down`**，与上轮一致。
- 本轮全部临时脚本、日志、证据 JSON、截图均写入 `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-05\`；已复查 C 盘 TEMP 无 `stub-api*`/`vite-preview*`/`race-c05*` 等本轮日志残留。

## 7. 目录统计（迭代至固定点）

`directory-stats-05.json`：证据目录共 **37 文件 / 959,236 字节**，其中 `shots` 4 文件 691,069 字节、`logs` 7 文件 66,343 字节、`scripts` 13 文件 80,814 字节，其余为根级验证 JSON；项目侧同时记录 `frontend/src`、`frontend/tests`、`backend/src`、`backend/tests`、`docs/development/stages/m6` 的文件数/目录数/字节数与扩展名分布，并记录两份冻结清单的 SHA-256。

## 8. 证据索引

| 文件 | 内容 |
| --- | --- |
| `entry-candidate-verify.json` / `exit-candidate-verify.json` | 32 + 21 文件逐项摘要、相对 `candidate-04` 差异、Git 身份 |
| `logs/frontend-check.log` | 独立复跑的 lint / 单测 / 构建完整输出 |
| `logs/stub-api.log` | 隔离桩 398 行请求与响应时间线 |
| `race-c05-case1-full.json` / `race-c05-case1.json` | 场景 1 断言全量 / 截图时刻状态 |
| `race-c05-case2-full.json` / `race-c05-case2-shot.json` | 场景 2 断言全量 / 截图时刻状态 |
| `race-c05-case3.json` / `race-c05-case3-held.json` | 场景 3 全流程 / POST 挂起时刻状态 |
| `race-c05-case4.json` | 场景 4 全流程与序号对照 |
| `race-c05-verification.json` | 总时间线、桩日志窗口、请求归属、16 项断言（`all_assertions_passed: true`） |
| `ui-measurements-05.json` | 4 张截图的尺寸/字节/SHA-256/溢出与视口 |
| `cleanup-verify.json` / `directory-stats-05.json` | 清理核验 / 固定点目录统计 |
| `scripts/` | 本轮使用的隔离桩、验证脚本与 `bcdp_script` 脚本体（只读留档） |

## 9. 范围与限制

1. 本轮以本地隔离可控桩替代真实后端，验证的是前端会话状态机在指定返回顺序下的行为，不覆盖后端 `/api/v1/curator/*` 的真实实现；后端 638 项与双入口计量沿用第三轮复核记录。
2. 场景 3 的 B 轮落地响应由桩直接给定（`published_deliverable`），页面下载按钮接线由本轮 DOM 断言（`disabled` 状态与桩端 `evidence` 请求计数）核实，未真实触发文件下载。
3. 场景 4 通过手动刷新入口构造「早发读」，未额外派发 `visibilitychange` 入口；两个入口共用 `executeCuratorRefresh` 与同一 `latestRefreshSeq` 水位，四轮已单独覆盖可见性入口。
4. 本轮未运行 `scripts/backend.ps1 check`，未连接 `55432`，未启动 `55433`。