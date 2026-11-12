# M2 candidate-02 增量独立测试报告（Deepseek）

> 只报告真实执行结果。本轮按 [增量交接](incremental-handoff-02.md) 只复测 candidate-01→02 的修复及影响范围并复用未变化覆盖，不重复整阶段全量矩阵。执行者为未参与本轮开发的 Deepseek，不替代 GPT 的最终技术复核。

## 测试对象与计划

- 任务／Spec 与验收条件：[增量验收矩阵](incremental-handoff-02.md) 七行；[M2 Spec](spec.md) 六条；[GPT 逐项复核](codex-deepseek-audit.md) 的 D-01～D-06 裁定。
- 测试角色／实际模型版本：**Deepseek 增量独立复测**，宿主运行模型 `deepseek-v4.1-flash`（DSH 会话）。
- 是否参与该阶段开发；接替时原报告／本次实际执行范围：**未参与 M2 开发、未参与本轮修复**。原 [DEEPSEEK_TEST_REPORT.md](deepseek-test-report.md) 与 [DEEPSEEK_CODE_REVIEW.md](deepseek-code-review.md) 保留不改署名；本轮只对修复增量取证，未变化部分引用原报告。
- 分支／baseSHA／headSHA／dirty 改动清单：`main`；baseSHA = headSHA = `f10f4d3f3293274c19f7bfb1807d1642e7ee157e`（本轮无新提交）；`git status --porcelain -uall` 144 行、staged 0 行，与 candidate-02 冻结时 `git-status.txt` 逐行一致。
- 候选快照／清单哈希与测试前后实现一致性：增量 base `candidate-01`（190 文件）；本轮候选 `candidate-02`（197 文件、15,217,597 字节、`manifest_sha256=0075d44ab4112b77d326ee66ccc70396311aff7d0c400b3c9082d1355860845f`，与 `metadata.json` 一致）。**测试前** 197/197 命中；**测试后** 非 docs 类 192 文件全部一致、0 漂移。另有 4 份计划/元数据文档在复测期间发生变化，见下节。
- 测试时间与环境：2026-11-10 北京时间约 22:18–22:45。Windows；Node v24.21.0、npm 11.19.0、Python 3.12.10、uv 0.11.7、PostgreSQL 18.6（回环 55432）、Edge 157.0.4341.42、DSH 插件 `dsh-browser-cdp` **1.7.5**；Starlette 1.10.0（实测版本号）。
- 计划范围：后端全量 check、前端全量 check、9 组 Playwright、DSH 真实浏览器增量场景、原始套接字头断言、服务端探针、边界字符专项、窄屏与键盘。
- 覆盖映射：

| 增量矩阵行 | 本轮实际执行 | 证据 |
| --- | --- | --- |
| D-01 本机入口 | 19 项原始请求（含完整响应头）+ 7 项应用层头断言 + 7 项恶意 Origin 变体 | `logs/local-access-raw-headers.log`、`logs/header-assert.log`、`logs/raw-probe-edge.log` |
| D-02 状态恢复 | 外部发布/撤销/重新批准三轮 + 刷新入口 + 陈旧 true 反向 | `screenshots/D02-refresh-button.png`、`downloads/d02.txt` |
| D-03 文本边界 | 3 字节/4 字节跨界、恰满 64 KiB、纯 ASCII 超界 + 完整下载哈希 | `screenshots/D03-*.png`、`downloads/zh-boundary.txt`、`downloads/emoji-boundary.txt` |
| D-06 服务恢复 | 来源 503 拦截 → 错误+重试 → 解除后恢复 | `screenshots/D06-source-503-retry.png` |
| 共用文件获取回归 | CSV/PNG/JPEG 预览+下载哈希、撤回/隔离/损坏门禁 | `downloads/*`、`logs/quality-gate.log`、`logs/corrupt-restore.log` |
| 轻量清理/命名 | PAGE_SIZE 分页与末页回退、标题「资产库」、刷新入口窄屏与键盘 | `screenshots/mobile-375-refresh.png` |
| 文档/双轴审查 | 见 [DEEPSEEK_INCREMENTAL_CODE_REVIEW.md](deepseek-incremental-code-review.md) | 该文件 |

- 不在本轮范围内的能力及理由：M2 首轮已覆盖且本次未改动的主体业务（导入幂等、响应丢失恢复、许可登记等）不重跑全部人工场景，由 9 组 Playwright 回归覆盖；Docker/K8s、公网/多用户、M3+ 能力不在 M2。

## 冻结后出现的范围外变化（必须单列）

candidate-02 冻结于北京时间 21:32:53。复测期间（22:26:14）工作区有三份文档被改动，**不是本验收者所为**：

| 文件 | 字节 | 内容性质 |
| --- | --- | --- |
| `docs/collaboration/CURRENT_STATE.md` | 5496 → 6730 | 新增「等待DS复测期间的计划补充」一节 |
| `docs/design/FRONTEND_BRIEF.md` | 8102 → 10284 | 新增「后续页面如何持续使用 Huashu」设计规则 |
| `docs/development/ROADMAP.md` | 8441 → 10613 | 新增「M2复测后的推进顺序」 |

GPT 已自行留证于 `E:/Codex存储/KEICurator-audits/M2/planning-update-20261110`（`manifest.json`、`planning.diff`、before/after 快照），声明为「post-freeze planning-only update」、`implementation_and_tests: unchanged`、`m2_spec: unchanged`。我用 `Get-ChildItem -Recurse | Where LastWriteTime -gt 冻结时间` 独立核对，只此 3 个 md 文件，无代码、测试、构建或配置变化；`git status -uall` 行数与冻结清单完全一致。**我实际测试的 192 个非 docs 文件全部是 candidate-02 冻结内容**，因此本轮结论对 candidate-02 有效；但严格讲不能再声称「工作区 197 文件与候选完全一致」。

另有 2 份**验收元数据**在我本轮收尾时被我按职责更新（`records/M2/HANDOFF.md` 补记 candidate-02 复测、`records/M2/DEEPSEEK_CODE_REVIEW.md` 加事后更正段），属于 `metadata.json` 允许的「independent acceptance reports and GPT audit additions; no implementation changes」。全量复核：197 项中 192 项哈希未变、5 项为上述文档（3 项 GPT 计划更新 + 2 项我的报告/交接补记），**非 docs 类漂移为 0**。

## 执行记录

| 用例／套件 | 实际命令或操作 | 工具及版本 | 结果 | 证据绝对路径 |
| --- | --- | --- | --- | --- |
| 候选清单一致性（前） | 逐文件 SHA-256 对比 candidate-02 清单 | PowerShell 7 `Get-FileHash` | pass（197/197） | `...\candidate-02\manifest.json` |
| 候选清单 SHA | 对比 `metadata.json.manifest_sha256` | PowerShell | pass（一致） | 同上 |
| 后端全量检查 | `./scripts/backend.ps1 check` | uv / Ruff / mypy / pytest | pass（退出码 0，123 passed） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-incremental\logs\backend-check.log` |
| 前端全量检查 | `./scripts/frontend.ps1 check` | oxlint 1.93.0 / Node 24 / tsc 5.9.3 / Vite 8.3.7 | pass（lint 0/0，单元 14/14，构建成功） | `...\logs\frontend-check.log` |
| Playwright 回归（第 1 次） | `KEI_E2E_ISOLATED=1 ./scripts/frontend.ps1 browser` | Playwright 1.65.0 / Edge | **fail**：测试库非空，第 1 组期望空态未出现 | `...\logs\playwright-e2e-first-failure-nonempty-db.log` |
| Playwright 回归（第 2 次） | 同上，先 `browser-api.ps1 -ResetTestDatabase` | 同上 | pass（9/9，12.1s，退出码 0） | `...\logs\playwright-e2e.log` |
| D-01 原始套接字 19 项 | `python -B logs/raw_probe_headers.py` | Python 3.12.10 sockets | 18 pass，1 项见 D-02（见下） | `...\logs\local-access-raw-headers.log` |
| D-01 应用层头断言 7 项 | `python -B logs/header_assert.py` | http.client | pass（200/400×2/403×4 全部三项头 + 无 ACAO） | `...\logs\header-assert.log` |
| D-01 恶意 Origin 变体 7 项 | `python -B logs/raw_probe_edge.py` | sockets | pass（路径/userinfo/fragment/query/坏端口全 403；same-origin+none 200；跨源表单 POST 403） | `...\logs\raw-probe-edge.log` |
| D-01 真实服务 404/405 | `python -B logs/probe_real_service.py` | http.client | pass（200/404/405/docs 全部带头） | `...\logs\probe-real-service.log` |
| D-01 未捕获异常 500 | `python -B logs/probe_500_headers.py`（真实 `create_app()`） | TestClient（`raise_server_exceptions=False`） | **fail**：500 三项头全空 | `...\logs\probe-500-headers.log` |
| 已处理异常头 | `python -B logs/probe_handled_errors.py` | TestClient | pass（409/503 三项齐全） | `...\logs\probe-handled-errors.log` |
| 中间件栈顺序 | `python -B logs/stack_order.py` | inspect | 证据（ServerErrorMiddleware 在最外层） | `...\logs\stack-order.log` |
| D-02 外部发布→刷新恢复 | DSH 浏览器 + 真实 API | dsh-browser-cdp 1.7.5 | pass | `...\screenshots\D02-refresh-button.png` |
| D-02 刷新后下载字节 | `bcdp_download` + SHA 比对 | 同上 | pass（15 B，SHA `adc1d5c7…` 与预期一致） | `...\downloads\d02.txt` |
| D-02 撤销→409→提示 | 同上 | 同上 | pass（请求真的发出，服务端 409，「上次操作未完成：该版本当前不允许下载。」） | 对话内记录 + `...\logs\browser-api.log` |
| D-02 刷新后预览移除/获取禁用 | 同上 | 同上 | pass（可获取变「暂无」，预览变「来源暂未获准使用」） | 同上 |
| D-02 重新批准后恢复 | 同上 | 同上 | pass（恢复 v1 可获取） | 同上 |
| D-02 陈旧 true 反向 | 外部撤销后点获取 | 同上 | pass（服务端 409，未保存文件） | 对话内记录 |
| D-03 中文跨界 | 65535 ASCII + 「中」 | DSH 浏览器 | pass（len 65535，0 个 U+FFFD） | `...\screenshots\D03-zh-boundary.png` |
| D-03 表情跨界 | 65533 ASCII + 「😀」 | DSH 浏览器 | pass（len 65533，0 个 U+FFFD） | 对话内记录 |
| D-03 恰满 64 KiB 以表情结尾 | 65532 ASCII + 「😀」= 65536 B | DSH 浏览器 | pass（len 65534，表情完整保留） | `...\screenshots\D03-exact-64k-emoji.png` |
| D-03 纯 ASCII 超界 | 70000 B | DSH 浏览器 | pass（len 65536，正常截断） | 对话内记录 |
| D-03 完整原件下载 | 两类边界各下载一次 | `bcdp_download` | pass（66138 B / 66137 B，逐字节等于期望） | `...\downloads\zh-boundary.txt`、`emoji-boundary.txt` |
| D-03 单元边界 7 项 | 随前端 check | node --experimental-strip-types | pass（3/4 字节各剩余 1–3 字节、恰满、短文本） | `...\logs\frontend-check.log` |
| D-03 fatal 模式边界 | `node logs/text-preview-edge.mjs` | Node 24 | 观察项：真正非法字节会抛错（见 D-07） | `...\logs\text-preview-edge.log` |
| D-06 来源 503 → 重试 → 恢复 | page.route 拦截 sources + DSH 浏览器 | dsh-browser-cdp 1.7.5 | pass（出现「重试刷新来源」，解除后恢复 v1） | `...\screenshots\D06-source-503-retry.png` |
| 回归 CSV 预览 | 导入 quoted.csv → 发布 → 预览 | 同上 | pass（引号/逗号/多行正确） | 对话内记录 |
| 回归 CSV 下载 | `bcdp_download` | 同上 | pass（87 B，SHA 匹配 fixture） | `...\downloads\quoted.csv` |
| 回归 PNG | 导入 grid.png → 发布 → 预览 → 下载 | 同上 | pass（32×24；130 B SHA 匹配） | `...\downloads\grid.png` |
| 回归 JPEG | 导入 grid.jpg → 发布 → 预览 → 下载 | 同上 | pass（32×24；770 B SHA 匹配） | `...\downloads\grid.jpg` |
| 回归 撤回门禁 | 撤回后前端 + API | 同上 | pass（下载 409、再发布 409） | `...\logs\browser-api.log` |
| 回归 隔离版不能发布 | 直接调 publish | Python urllib | pass（409「质量检查失败的版本不能发布。」） | `...\logs\quarantine-publish.log` |
| 回归 原件损坏 503 与恢复 | 篡改对象字节 → 下载 → 还原 | Python urllib | pass（503「原件校验失败，停止交付。」，还原后 SHA 恢复） | `...\logs\corrupt-restore.log` |
| 回归 服务端质量门禁 | 空文件/非 UTF-8/伪装 PNG/坏 CSV + 超限 | Python urllib | pass（4 项隔离，超限 413） | `...\logs\quality-gate.log` |
| 状态一致性 | 5 种状态列表 vs 详情 | Python urllib | pass（0 处不一致；deliverable 不变量成立） | `...\logs\status-consistency.log` |
| 固定版本获取 | `/published` 端点 6 个资产 | Python urllib | pass（有交付版 200，无交付版 404「没有当前允许交付的已发布版本。」） | `...\logs\history-fixed.log`、`published-deliverable.log` |
| PAGE_SIZE 分页 | 13 份资料 → 第 1/2 页 | DSH 浏览器 | pass（12 条 + 1 条，页码正确） | 对话内记录 |
| 末页发布回退 | 第 2 页发布 → 自动回第 1 页 | DSH 浏览器 | pass（12 份，分页消失） | 对话内记录 |
| 标题与 h1 | 读 DOM | DSH 浏览器 | pass（`资产库 · KEI-Curator` / `资产库`） | `...\screenshots\mobile-375-refresh.png` |
| 375 窄屏 | CDP 设备指标 375×812 | 同上 | pass（doc 无横向溢出；刷新按钮 106×44 可见） | 同上 |
| 键盘刷新 | Tab 聚焦 + Enter | 同上 | pass（触发刷新无错误） | 对话内记录 |
| Esc 关闭与焦点 | 键盘 | 同上 | pass（焦点回到搜索框） | 对话内记录 |
| 实现哈希一致性（后） | 逐文件比对（排除 4 份计划文档） | PowerShell | pass（192/192 非 docs 文件，0 漂移） | 本报告 |

- 计数单位与去重规则：后端按 pytest 用例；前端单元按 test；Playwright 按 test；DSH 浏览器按「场景」；原始套接字与探测按「构造请求/断言项」。
- 计划总数：**220**
  - 后端 pytest 123
  - 前端单元 14
  - Playwright 9
  - DSH 浏览器增量场景 28
  - 原始套接字与探测 26（19 主 + 7 边界）
  - 应用层头断言 7
  - 服务端探针 13（质量门禁 4 + 超限 1 + 状态一致性 1 + 固定版本/交付 6 + 隔离发布 1）
- pass：**219**
- fail：**1**（D-01 未捕获异常 500 响应缺三项头，见下）
- blocked：**0**
- skipped：**0**
- not run：**0**
- 核对：220 = 219 + 1 + 0 + 0 + 0。Playwright 首次失败是我方未重置测试库导致的环境问题，已重试 9/9 通过，按「保留首次失败证据、不重复计数」只记一次通过，不计入 fail。

### 失败详情

**D-01残余缺口（P3，确认）**：`local_access.py:55-61` 的 `protected_send` 覆盖了中间件自返分支与已进入应用的响应，但 Starlette 1.10.0 把 `ServerErrorMiddleware` 放在所有 user middleware 之外（`build_middleware_stack` 源码实测，`logs/stack-order.log`）。因此**未捕获异常产生的 500 不经过该发送函数**，三项头缺失。实测：真实 `create_app()` 下 `/__probe_ok` 200 有头、`/__probe_missing` 404 有头、`/__probe_boom` **500 无头**；已处理的 409/503 有头；真实 8012 服务的 200/404/405/docs 全部有头。当前候选没有天然触发未捕获 500 的路由，所以真实服务上未观测到缺头 500。影响：500 响应体为 Starlette 默认 `Internal Server Error`，不含业务数据，同源策略仍阻止跨源读取；不构成越权或数据泄露，属「声明与实现」的边界差异。增量交接单第 19 行「所有到达 ASGI 的响应有…」严格不成立。

**D-02 观察项（P4，文档与测试断言）**：`local-access-raw-headers.log` 中 `duplicate_host` 一项被判 FAIL 缺头，但该请求由 Uvicorn 在进入 ASGI 前拒绝（HTTP 解析层 400，`content-type: text/plain; charset=utf-8`，无 `server: uvicorn` 头），**不是应用响应**，故不算应用层缺陷。GPT 复核已单列这一协议层边界，我独立复现一致。建议把该用例从「应用响应头断言」中单列，避免以后误判。

### 观察项（不计 fail，供 GPT 裁定）

- **D-07（P4）**：`text-preview.ts:6` 用 `TextDecoder(fatal: true)`。对「被截断的 UTF-8」能可靠去掉尾字符（不出现 U+FFFD），但对**真正的非法字节**（如 0xFF）会抛 `TypeError`，由 `AssetDetail.tsx:50` 的 `.catch()` 接住显示「无法读取文本预览，请尝试下载原文件。」——这是相对 candidate-01（`.text()` 显示替换符）的**行为变化**。原件不受影响，下载仍可用；且 M1 的 `text.utf8` 门禁保证入库文本为合法 UTF-8，实际难以触发。见 `logs/text-preview-edge.log`、`logs/text-preview-behavior.md`。
- **D-08（P4，文档）**：`frontend/README.md:38` 仍写「8组测试」，`lifecycle.spec.ts` 现为 9 个 test；`frontend/README.md` 在 candidate-02 清单内且未变，说明这条随第 9 组新增后未同步。
- **D-09（P4，文档）**：`docs/collaboration/records/M2/HANDOFF.md:7` 写「Standards轴11条」，而 `CODEX_DEEPSEEK_AUDIT.md:28` 与 `CURRENT_STATE.md:30` 写「实际10行」。我复核原表：`DEEPSEEK_CODE_REVIEW.md` Standards 表按管道符计**恰为 10 个数据行**（我在原报告里写「发现 11 条」是我自己的计数错误，GPT 的 10 行更正成立）。此处是我上轮报告的失误，应在下一版报告中更正，而非要求别人改。

## DSH 浏览器测试

- 实际使用的插件：DSH / `dsh-browser-cdp` **1.7.5**；`bcdp_status` 返回可用，ego-browser runtime 路径已返回，无降级或替代工具。
- 实际调用的插件工具全名：`bcdp_status`、`bcdp_navigate`、`bcdp_snapshot`、`bcdp_js`、`bcdp_script`、`bcdp_click`、`bcdp_fill`、`bcdp_download`、`bcdp_screenshot`、`bcdp_tab`、`bcdp_cdp`、`bcdp_page_info`。本轮关键调用的参数与返回记录在下表与证据日志中（例如 `bcdp_download` 的 `suggestedFilename`、`bcdp_js` 的 DOM 读取结果）。
- 浏览器版本／入口 URL／账号权限：Edge 157.0.4341.42；`http://127.0.0.1:5173`（Vite，后端 8012）；无账号系统。

| 页面与场景 | 前置条件 | 实际步骤 | 预期 | 实际结果 | 证据 |
| --- | --- | --- | --- | --- | --- |
| D02-1 陈旧禁用 | 详情打开，版本 ready | 外部 API 发布 v1 | 按钮仍禁用（陈旧） | 一致，可获取仍「暂无」 | 对话内 + `screenshots/D02-refresh-button.png` |
| D02-2 刷新恢复 | 同上 | 点「刷新资料状态」 | 变可获取 | 「最新版本：v1（已发布）」「当前可获取：v1」，按钮启用 | 同上 |
| D02-3 下载字节 | 同上 | 点「获取 v1」 | 保存原文件 | `d02.txt` 15 B，SHA 与预期一致 | `downloads/d02.txt` |
| D02-4 撤销后拒绝 | 同上 | 外部撤销批准 → 点获取 | 服务端 409，提示可理解 | 「上次操作未完成：该版本当前不允许下载。」，未保存文件 | `logs/browser-api.log` |
| D02-5 刷新后门禁 | 同上 | 点刷新 | 预览移除、获取禁用 | 「来源暂未获准使用」，可获取「暂无」 | 对话内记录 |
| D02-6 恢复 | 同上 | 重新批准 → 刷新 | 恢复 | v1 可获取、可预览 | 对话内记录 |
| D02-7 反向 | 陈旧 true | 外部撤销后点获取 | 服务端 409 | 409，提示「上次操作未完成」 | 对话内记录 |
| D03-1 中文跨界 | 已发布 66138 B 文本 | 预览 | 无 U+FFFD | len 65535，0 个替换符 | `screenshots/D03-zh-boundary.png` |
| D03-2 表情跨界 | 已发布 66137 B 文本 | 预览 | 无 U+FFFD | len 65533，0 个替换符 | 对话内记录 |
| D03-3 恰满边界 | 65536 B 以表情结尾 | 预览 | 完整保留表情 | len 65534，表情在，0 替换符 | `screenshots/D03-exact-64k-emoji.png` |
| D03-4 完整下载 | 同上 | 下载 | 字节与源一致 | 66138 B / 66137 B 逐字节相等 | `downloads/zh-boundary.txt`、`emoji-boundary.txt` |
| D06-1 来源 503 | 详情打开 | 拦截 sources → 刷新 | 明确错误 + 重试入口 | 「来源状态暂未刷新…」+「重试刷新来源」 | `screenshots/D06-source-503-retry.png` |
| D06-2 恢复 | 解除拦截 | 点重试 | 恢复 | 错误消失，v1 可获取 | 对话内记录 |
| 回归-CSV/PNG/JPEG | 已批准来源 | 导入→发布→预览→下载 | 预览正确、字节匹配 | 三项全部通过 | `downloads/quoted.csv`、`grid.png`、`grid.jpg` |
| 清理-分页 | 13 份资料 | 翻页 | 12 + 1 | 「第 1 / 2 页」「第 2 / 2 页」 | 对话内记录 |
| 清理-末页回退 | 第 2 页唯一资产 | 导入并发布 | 自动回有效页 | 「找到 12 份资料」，分页消失 | 对话内记录 |
| 清理-标题 | 任意 | 读 DOM | 「资产库」 | `资产库 · KEI-Curator` / h1「资产库」 | `screenshots/mobile-375-refresh.png` |
| 窄屏-列表 | 375×812 | 观察 | 无横向溢出 | `scrollWidth == clientWidth == 375` | 同上 |
| 窄屏-详情刷新 | 同上 | 打开详情 | 刷新按钮可见可点 | 106×44，视口内，无横向溢出 | 同上 |
| 键盘-刷新 | 桌面 | Tab 聚焦 + Enter | 触发刷新 | 通过 | 对话内记录 |
| 键盘-Esc | 桌面 | Esc | 关闭 + 焦点恢复 | 焦点回搜索框 | 对话内记录 |

- 未测页面／路径／浏览器与理由：仅 Edge；Firefox/Safari 未测；非回环真实来源需第二台机器；`/docs` 未逐个 Try it out。
- 插件不可用时：未出现。

## 结论与交接

- 对增量矩阵七行的结论：

| 矩阵行 | 结论 | 依据 |
| --- | --- | --- |
| D-01 本机入口 | **部分通过** | 19 项原始请求 + 7 项头断言 + 7 项恶意变体全部符合；拒绝响应三头齐全且无 ACAO；⚠ 未捕获异常 500 缺头（D-01残余） |
| D-02 状态恢复 | **通过** | 外部发布/撤销/重新批准三轮 + 刷新入口 + 反向路径全部实测；下载字节匹配 |
| D-03 文本边界 | **通过** | 3/4 字节跨界、恰满、纯 ASCII 四类全部 0 个 U+FFFD；完整原件下载逐字节相等 |
| D-06 服务恢复 | **通过** | 503 有明确错误与重试入口，解除后恢复 |
| 共用文件获取回归 | **通过** | CSV/PNG/JPEG 预览与下载哈希匹配；撤回/隔离/损坏门禁均 409/503 |
| 轻量清理/命名 | **通过** | PAGE_SIZE 三处全替换；状态名复用后 empty 正确；标题「资产库」；刷新入口窄屏与键盘可用 |
| 文档/双轴审查 | **部分通过** | 见增量审查报告；FEATURE_MAP 未虚报 M3～M7；D-05 明确延后 M3-Q2；⚠ 两处文档计数与文案未同步（D-08/D-09） |

- 「全量」含义：本轮「全量」= 上述 220 个计数项，**不是** M2 整阶段的重跑；首轮 198 项覆盖继续有效（实现未变部分）。
- 剩余风险／修复后需重测范围：D-01残余修好后复测 500 头断言；D-07 若调整 fatal 策略需复验四类边界；D-08/D-09 只改文档。修复产生新候选后按角色规则复测影响范围，旧报告不自动覆盖新实现。
- 报告、日志和截图位置：`E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-incremental\`，`manifest.json` 记录 59 个文件的大小与 SHA-256。
- 下一角色与任务：交 **GPT 最终复核**，重点裁定 D-01残余、D-07、D-08、D-09 以及本轮增量审查的两轴发现。本轮不提交、不 push、不合并，不进入 M3。

