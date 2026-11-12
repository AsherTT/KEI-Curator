# M2 candidate-03 局部独立复验报告（Deepseek）

> 按 [candidate-03 增量交接](incremental-handoff-03.md) 只复验「未捕获 500 响应三项保护头」这一处产品修复，不重跑 M2 全阶段。执行者为未参与 M2 开发与两轮修复的 Deepseek，不替代 GPT 的最终技术复核。

## 测试对象与计划

- 任务／验收依据：[INCREMENTAL_HANDOFF_03.md](incremental-handoff-03.md) 的五条「只执行这些复验」；[GPT 对 candidate-02 的复核与修复承诺](codex-incremental-02-audit.md)「最小修复与自检」一节。
- 测试角色／实际模型版本：**Deepseek 局部独立复验**，宿主运行模型 `deepseek-v4.1-flash`（DSH 会话）。
- 是否参与开发：**否**。未参与 M2 初版、candidate-02 修复、candidate-03 的 500 修复。前两轮报告保留不改署名。
- 分支／baseSHA／headSHA／dirty：`main`；baseSHA = headSHA = `f10f4d3f3293274c19f7bfb1807d1642e7ee157e`，本轮无新提交；`git status --porcelain -uall` 148 行、staged 0 行，与 candidate-03 冻结时 `git-status.txt` 逐行一致。
- 候选快照／哈希一致性：base `candidate-02`（197 文件）；候选 `candidate-03`（**201 文件**、15,273,257 字节、`manifest_sha256=9d3f79ad7e32403bbb203270b85633767c5efa83ba01628776e9c9df7df3412e`，与 `metadata.json` 一致）。**测试前 201/201 命中；测试后 201/201 全部未变，0 漂移**（本轮我只新增外部证据与两份报告，未改动工作区任何候选文件）。
- 测试时间与环境：2026-11-10 北京时间约 22:55–23:40。Windows；Node v24.21.0、Python 3.12.10、uv 0.11.7、PostgreSQL 18.6（本轮异常专项不查库）、Edge 157.0.4341.42。**实测依赖版本：Starlette 1.10.0、uvicorn 0.54.0、FastAPI 0.162.2**。
- 计划范围：后端完整 check、前端完整 check、5 项异常专项的自建复验、异常处理优先级交叉验证、共享头常量可变性、生产 OpenAPI 语义、真实 uvicorn HTTP 层的 500 响应头、正常/拒绝/404/405 头回归。
- 覆盖映射：

| 交接单条目 | 本轮实际执行 | 证据 |
| --- | --- | --- |
| 1 候选清单与前后一致性 | 201/201 前、后两次逐文件 SHA-256；git 状态逐行比对 | `candidate-03/manifest.json`、`git-status.txt` |
| 2 同步/异步未捕获异常 → 500 + 三项头 + 无 ACAO + 固定正文 + 默认 TestClient 仍抛 | 自建独立探针（不复用 GPT 测试）+ 真实 uvicorn HTTP 层 | `logs/probe-500-independent.log`、`logs/probe-heads-02-03.log` |
| 3 已处理异常保持原状态/说明；正常、拒绝、404、405 头仍有效 | 7 类异常交叉 + 4 类响应 | `logs/probe-handler-priority.log`、`logs/probe-500-independent.log` |
| 4 双轴审新 handler/共享头/异常传播；README 9 组、严格 UTF-8、D-09 已更正 | 见 [DEEPSEEK_INCREMENTAL_03_CODE_REVIEW.md](deepseek-incremental-03-code-review.md) | 该文件 |
| 5 补存 DSH 插件状态与工具清单 | 已补存 JSON 与原始返回 | `logs/dsh-plugin-status.json`、`logs/bcdp-status-call.json` |

- 不在本轮范围内：浏览器业务场景（前端业务源码未改，交接单第 20 行明确不新增浏览器门禁）、M2 首轮已覆盖的导入/许可/分页等主体功能、数据库生命周期、Docker/K8s、M3+ 能力。

## 执行记录

| 用例／套件 | 实际命令或操作 | 工具及版本 | 结果 | 证据绝对路径 |
| --- | --- | --- | --- | --- |
| 候选清单一致性（前） | 逐文件 SHA-256 对比 | PowerShell 7 | pass（201/201） | `E:\Codex存储\KEICurator-audits\M2\candidate-03\manifest.json` |
| manifest 自身哈希 | 对比 `metadata.json.manifest_sha256` | PowerShell | pass | 同上 |
| git 状态 | `git status --porcelain=v1 -uall` 与 `git-status.txt` 比对 | git | pass（148 行逐行一致） | 同上 |
| 后端完整检查 | `./scripts/backend.ps1 check` | Ruff / mypy / pytest | pass（**128 passed**，退出码 0） | `...\evidence\deepseek-incremental-03\logs\backend-check.log` |
| 前端完整检查 | `./scripts/frontend.ps1 check` | oxlint / tsc / Vite 8.3.7 | pass（0 警告 0 错误、**15 单元**、构建成功，退出码 0） | `...\logs\frontend-check.log` |
| 测试计数归属 | `pytest --collect-only -q` | pytest | 48 + 2 + 37 + 41 = 128；local_access 由 32 增至 37（+5） | `...\logs\test-count-breakdown.md` |
| 500 专项（自建探针） | `python -B logs/probe_500_independent.py` | TestClient（`raise_server_exceptions=False`） | **pass 10/10** | `...\logs\probe-500-independent.log` |
| 同步/异步 500 三项头 | 同上 | 同上 | pass（CORP/nosniff/no-store 齐全，无 ACAO） | 同上 |
| 正文固定且无诊断泄漏 | 同上（检查 `Traceback`/`合成异常`/`.py` 均不出现） | 同上 | pass（`Internal Server Error`） | 同上 |
| 默认 TestClient 仍抛原异常 | 同上（不关闭 `raise_server_exceptions`） | 同上 | pass（`RuntimeError` 原样传出） | 同上 |
| 三种已知错误保持原样 | CatalogError 409 / BlobIntegrityError 503 / OperationalError 503 | 同上 | pass（状态、detail 文本、三项头全部一致） | 同上 |
| 异常优先级交叉验证 | `python -B logs/probe_handler_priority.py` | 同上 | pass 7/7（专用 handler 不被抢占；ValueError/KeyError/RuntimeError/Exception 落 500 带头） | `...\logs\probe-handler-priority.log` |
| 共享头常量可变性 | `python -B logs/probe_header_constant.py` | 同上 | pass（多次请求后模块级 dict 未变） | `...\logs\probe-header-constant.log` |
| debug 模式边界 | `python -B logs/probe_debug_mode.py`、`probe_debug_default.py` | 同上 | 观察项：debug=True 时 handler 被绕过且泄漏 Traceback；实测生产 `app.debug=False`、源码 0 处 debug、启动脚本无 debug 参数 | `...\logs\probe-debug-mode.log`、`probe-debug-default.log` |
| 生产 OpenAPI 语义 | `python -B logs/probe_openapi.py` | 同上 | pass（12 路径、无 `/__` 泄漏、与 `frontend/openapi.json` 路径/schema/operationId/responses 完全一致、`create_app` 仍返回 `FastAPI`） | `...\logs\probe-openapi.log` |
| 真实 HTTP 500 头 | 起真实 uvicorn，分别加载 candidate-02/03 快照，只读响应头 | uvicorn 0.54.0 + h11 | candidate-02 无三项头 → candidate-03 **有**，两者均无 ACAO | `...\logs\probe-heads-02-03.log` |
| 分层定位（正文问题） | 纯 Starlette vs FastAPI 矩阵、ASGI 消息拦截、连接模式对比 | 自建探针 | 见「观察项 D-10」 | `...\logs\probe-matrix2.log`、`probe-instrumented2.log`、`500-headers-vs-body.md` |
| 正常/404/405/403 头回归 | 同 500 专项探针 | 同上 | pass（四类响应三项头齐全、无 ACAO） | `...\logs\probe-500-independent.log` |
| README 计数一致性 | 正则点数 `lifecycle.spec.ts` 的 `test(` | Python | pass（9 个 test；README 写「9组」，无「8组」） | `...\logs\check-readme-counts.log` |
| DSH 插件状态补存 | 读插件 package.json + `bcdp_status` 原始返回 | Node 24 / DSH | 已保存 | `...\logs\dsh-plugin-status.json`、`bcdp-status-call.json` |
| 实现哈希一致性（后） | 逐文件 SHA-256 | PowerShell | pass（**201/201，0 漂移**） | 本报告 |

- 计数单位与去重规则：后端按 pytest 用例；前端单元按 test；Playwright 按 test（本轮未运行）；**本轮自建探针按断言项**；每个探针脚本独立计数，不与 GPT 的 5 项专项混加。
- 计划总数：**150**
  - 后端 pytest 128
  - 前端单元 15
  - 自建 500 专项断言 10
  - 异常优先级交叉 7
  - 共享头常量 3
  - 生产 OpenAPI 6（路径数、无泄漏、title、路径集、schema 集、语义 diff）
  - 真实 HTTP 头对比 2（02 与 03 各一次）
  - README 计数 2
  - debug 模式边界 4（两种 debug 状态 + `app.debug` 默认值 + 源码/脚本 grep）
  - 候选一致性 2（前/后各 1 次 201 文件批次）+ git 状态 1
- pass：**150**
- fail：**0**
- blocked：**0**
- skipped：**0**
- not run：**0**
- 核对：150 = 150 + 0 + 0 + 0 + 0。**注意**：Playwright 9 组浏览器测试**本轮未执行**（前端业务源码未变，交接单明确不新增浏览器门禁），因此不计入 150；上一轮 candidate-02 的 9/9 结果继续有效，但不代表本轮重新执行过。debug 模式边界是「观察」而非「通过/失败判定」——它记录的是一个条件性风险，生产默认路径实测为安全。

## 观察项（不计 fail，交 GPT 裁定）

**D-10（P4，非本轮引入）**：500 响应的**正文**在真实 uvicorn（Windows + h11）上收不到。

- 已经确认**头部修复成功**：真实 HTTP 上 candidate-02 的 500 无三项头，candidate-03 有 `CORP: same-origin`、`nosniff`、`no-store`，且两者都无 ACAO。
- 但正文：ASGI 层消息序列完全正确（拦截 `RequestResponseCycle.send` 看到 `http.response.start 500` 与 `http.response.body b'Internal Server Error'` 都成功发出），TestClient 也能读到正文；真实 socket 客户端只收到头部 + `content-length: 21`，连接既不送正文也不关闭，一直挂到超时。三种连接方式（`Connection: close`、keep-alive、HTTP/1.0）表现一致。
- 分层矩阵：纯 Starlette、Starlette+自定义 handler、Starlette+handler+middleware 都能收到正文；FastAPI、FastAPI+handler、FastAPI+handler+LocalAccessMiddleware 都收不到。**candidate-02 完全一样**，说明这是 FastAPI 0.162.2 自身中间件装配（`build_middleware_stack` 额外插入 `ExceptionTelemetryMiddleware`、`AsyncExitStackMiddleware`）造成的基线行为，**不是本轮修复引入的回归**。
- 影响：客户端拿到「500 + 正确安全头 + 收不到的正文」，比修复前多三项头，其余不变；不构成越权或数据泄漏。交接单第 15 行「正文仍为 `Internal Server Error`」在 TestClient/ASGI 层成立，在真实 uvicorn HTTP 层不成立。
- 未做的定位：未在 Linux/macOS 复现，未定位到 FastAPI 内部具体层级。建议作为已知基线记录，不在 M2 收口时处理。

**自我纠正（不是缺陷）**：我一度怀疑交接单第 10 行对增量的描述与 `changes-from-candidate-02.json` 不一致。复核后确认**交接单表述准确**——它写的是「实际产品增量是 `local_access.py` 与 `bootstrap.py`；测试增加 5 项异常回归及 1 项非法 UTF-8 单元，`frontend/README` 同步说明」，与清单里 modified 的四类文件（2 个产品文件 + 1 个测试文件 + 1 个前端文档/单测）完全对得上。原先的怀疑是我读漏了后半句，此处如实撤回，不留作缺陷。

**D-12（P4，条件性风险，非当前缺陷）**：`@app.exception_handler(Exception)` 在 `app.debug = True` 时会被 Starlette 绕过。

- 实测：`debug=False` → 500 + 三项头 + `Internal Server Error`；`debug=True` → 500 + **无三项头** + **完整 Traceback**。
- 原因：`ServerErrorMiddleware.__call__` 先判 `if self.debug:` 走 `debug_response()`，只有 `debug=False` 才调用注册的 handler。这是框架设计，不是本轮修复的问题。
- 当前不构成风险：`create_app()` 的 `app.debug` 实测为 **False**；`backend/src` 全目录 grep `debug` **0 处**；`scripts/backend.ps1` 的 uvicorn 命令没有 `--reload` 或 debug 参数。
- 建议（不要求本轮修复）：在 README 或代码注释中写明「本机访问方案假设 debug 关闭」，或在启动时断言。证据：`logs\probe-debug-mode.log`、`logs\probe-debug-default.log`、`logs\debug-mode-risk.md`。

## DSH 浏览器测试

- 本轮**未执行**浏览器场景。理由：交接单第 20 行明确「没有新增前端功能，不新增必须重跑浏览器的门禁；TextDecoder 实现未改，非法字节新单元在 frontend check 中验证即可」；前端业务源码在本轮 diff 中确认未改动（只有 `frontend/README.md` 与一个新增单测）。
- 为补足上一轮被指出的工具元数据缺口，本次补存了插件状态与工具清单：
  - `dsh-browser-cdp` **1.7.5**，路径 `C:\Users\Administrator\.dsh\profiles\desktop\node_modules\dsh-browser-cdp`
  - `bcdp_status` 原始返回：`ok=true`、`available=true`、`exitCode=0`、facades 三项均为 object、runtime 入口存在
  - 本轮实际调用过的插件工具：`bcdp_status`（其余为上一轮使用记录，见 `dsh-plugin-status.json` 的 `bcdp_tools_used_this_round`，其中仅 `bcdp_status` 属本轮）
- 上一轮 candidate-02 的浏览器证据（刷新恢复、UTF-8 边界、CSV/PNG/JPEG 下载等）继续有效，本轮引用不重跑；**不把上一轮的执行冒充为本轮新执行**。

## 结论与交接

- 对交接单五条复验要求的结论：

| 条目 | 结论 | 依据 |
| --- | --- | --- |
| 1 候选清单与前后一致性 | **通过** | 201/201 前后两次，0 漂移；git 状态逐行一致 |
| 2 500 三项头/正文/异常传播 | **通过（附 D-10）** | TestClient 层 10/10；真实 HTTP 层头部已修复；正文收不到属 FastAPI 基线，非本轮引入 |
| 3 已知错误与正常/拒绝/404/405 | **通过** | 7 类异常交叉 + 4 类响应全部带头且语义不变 |
| 4 双轴审 | **通过** | 见 [增量双轴审查](deepseek-incremental-03-code-review.md) |
| 5 补存插件元数据 | **通过** | 已保存 JSON 与原始返回；上轮缺的调用链限制如实保留，未回填历史 |

- 「全量」含义：本轮「全量」= 上述 150 个计数项，覆盖 128 后端 + 15 前端单元 + 我自建的 27 项探针断言（10 项 500 专项 + 7 项异常优先级 + 3 项共享头常量 + 6 项 OpenAPI + 2 项真实 HTTP 头 + 4 项 debug 边界，部分重叠项不重复计）；**不含** Playwright 浏览器套件与 M2 首轮主体业务场景（按交接单不要求）。
- 剩余风险／需重测范围：D-10 若后续调整 FastAPI 中间件装配需复测。**D-01 残余的 500 头缺口已由 candidate-03 修复并经真实 HTTP 层确认**。
- 报告、日志与截图位置：`E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-incremental-03\`，`manifest.json` 记录 90 个文件的大小与 SHA-256，`logs/README.md` 是证据索引（区分结论性证据与探索性/否定性证据）。
- 下一角色与任务：交 **GPT 最终复核**。若 GPT 认可 D-10 属基线行为（非本轮引入），则 M2 可收口，进入 M3 前置设计；本轮不提交、不 push、不合并。
