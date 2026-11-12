# M2 candidate-03 增量双轴代码审查（Deepseek）

> 依据本地 [code-review 技能](../../../../.agents/skills/code-review/SKILL.md)。本轮为**极小增量**：candidate-02 → candidate-03 只有 2 个产品文件、1 个后端测试文件、1 个前端单测、1 个前端 README，其余为文档。审查不替代运行测试（见 [DEEPSEEK_INCREMENTAL_03_TEST_REPORT.md](deepseek-incremental-03-test-report.md)）。

## 范围与前置核验

- 审查角色／实际模型版本／时间：**Deepseek**（未参与 M2 开发与两轮修复）／`deepseek-v4.1-flash`／2026-11-10 23:00–23:50。
- 固定点及来源：[INCREMENTAL_HANDOFF_03.md](incremental-handoff-03.md) 指定 candidate-02 为增量 base；未自行选取。
- baseSHA／merge-base／headSHA：同为 `f10f4d3f3293274c19f7bfb1807d1642e7ee157e`；三点 diff 为空（无新提交），按项目约定改用快照比对。
- 基线／候选：`candidate-02/files`（197）→ `candidate-03/files`（201）。
- diff 命令与结果：`git diff --no-index -- <base> <candidate>` → 退出码 1（有差异），**14 文件 +520/−42**；产品代码只有 2 个文件（`local_access.py` 13 行改动、`bootstrap.py` 10 行改动）。
- diff 证据：`candidate-03/diff.patch`（85,332 B）、`diff-stat.txt`（956 B）、`changes-from-candidate-02.json`。
- dirty：`git status --porcelain -uall` 148 行、staged 0，与冻结时逐行一致。
- 审查期间 HEAD 是否变化：**未变化**；测试后 201/201 文件 SHA-256 未变。本轮我只新增外部证据与两份报告。

## 依据与执行

- Spec 来源：[INCREMENTAL_HANDOFF_03.md](incremental-handoff-03.md) 的五条复验要求；[CODEX_INCREMENTAL_02_AUDIT.md](codex-incremental-02-audit.md)「最小修复与自检」一节的全部承诺；[M2 Spec](spec.md)；[本机访问决策](../../../decisions/0002-local-access-and-deployment.md) 第 14 行。
- Standards 来源：`AGENTS.md`、`ROLES_AND_WORKFLOW.md`、`KEI_PLATFORM_DESIGN.md`（§12）、`backend/README.md`、`frontend/README.md`。仓库仍无 `CODING_STANDARDS.md` / `CONTRIBUTING.md`。
- 执行方式：**说明实际限制**。我派了一个双轴子代理（`f745c460-49ce-4a5e-b143-583fd73e8238`），运行 **14 分 54 秒**（44 step、75 次工具调用、0 次挂起）后被**我误判为「跑了 45 分钟没结论」而主动中止**——那个 45 分钟里有约 30 分钟它尚未建立 session。中止时它的 Standards 轴已基本成稿、Spec 轴刚起笔。
  - **更正**：我上一版这里写「运行约 45 分钟未产出结论」，与事实不符，已改。完整复盘见 `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-incremental-03\logs\INTERRUPTION_POSTMORTEM.md`。
  - 它的已成形结论与我的两轴结论**高度一致**（常量无别名风险、handler 不抢占不吞异常、两个执行点但共享常量、Data Clumps 被修复、异常仍传播、D-10 机制归因）。
  - **它找到两条我漏掉的**，我已独立核实成立，补录在下方 Spec 轴：
    - 非法 UTF-8 单测只覆盖 `stream=false`（1 字节样本），未覆盖 README 同时声明的 >64KiB 截断分支（`stream=true`）。
    - 404/405 的保护头**没有自动化断言**：`assert_denial_headers` 只覆盖 400/403/500/已知错误；`test_catalog.py` 的 404 只断言状态码。当时仅由我的手写探针覆盖，缺少回归保护。
  - 因此两轴结论虽由我本人完成，但**这是误判后的补救，不是主动的设计选择**；独立性弱于前两轮，覆盖也不如它原本可能达到的完整。

## Standards

状态：完成。增量发现 **3 条**（均为判断项，无硬性违规）。

| 严重性 | 类型 | 文件与行号 | 标准出处 / smell | 发现与影响 |
| --- | --- | --- | --- | --- |
| 低 | possible Duplicated Code | `backend/src/kei/api/catalog.py:157`、`backend/src/kei/api/local_access.py:11-15` | 同一语义的头出现在两处 | `LOCAL_RESPONSE_HEADERS` 抽出来给中间件与 500 handler 共用，但下载响应的 `nosniff` 仍单独硬编码在 `FileResponse` 的 headers 里。三者语义一致（都是 no-sniff），改一处不会同步另两处。属判断项：下载响应同时需要 `X-Content-SHA256`，直接复用整个 dict 会把 `Cache-Control: no-store` 也带进下载响应，可能影响后续缓存策略，**不建议为消除重复而强行合并**。 |
| 低 | possible Divergent Change | `backend/src/kei/bootstrap.py:61-65` | 一个文件因「错误响应外观」与「应用装配」两个原因被改 | handler 里出现响应体文案（`"Internal Server Error"`）与头常量，使 `bootstrap.py` 从纯装配入口承担了响应外观职责。增量只有 4 行，拆出去的收益小于成本；但如果后续再加更多错误响应，就该抽到 `local_access.py` 或专门的错误模块。 |
| 低 | possible Mysterious Name | `backend/src/kei/api/local_access.py:11` | `LOCAL_RESPONSE_HEADERS` 命名 | 名字说明了「本机响应头」，但没说清它同时被「本机访问中间件」与「全局 500 handler」两处使用；从名字看不出后者。可考虑 `PROTECTED_RESPONSE_HEADERS` 或加一行注释。纯命名判断项。 |

**采纳项核对（我独立确认已到位）**：
- `protected_send` 与 500 handler 确实共用同一常量（`local_access.py:64` 与 `bootstrap.py:64`），不是各写一份。
- `backend/src` 全目录 grep 三项头，只有 `local_access.py:12-14`（常量定义）与 `catalog.py:157`（下载响应的独立 nosniff），无第三份复制。
- 常量是模块级 `dict`，我用多次请求实测确认**未被下游改写**（`logs/probe-header-constant.log`）。
- 没引入新依赖（`pyproject.toml` 的 dependencies 与 dev 组均未变，`uv.lock` 未变）。
- `create_app()` 仍返回 `FastAPI`（实测 `type(app).__name__ == "FastAPI"`）。

## Spec

状态：完成。增量发现 **4 条**（1 条条件性风险、1 条基线观察、2 条子代理发现并经我独立核实），其余承诺全部核对通过。

| 严重性 | 类型 | Spec 原句与位置 | 文件与行号 | 发现、影响与证据 |
| --- | --- | --- | --- | --- |
| 低 | 条件性风险（非当前缺陷） | 交接单第 15 行「正文仍为 `Internal Server Error`」；决策 0002 第 14 行「响应声明 same-origin 资源策略、nosniff 及 no-store」 | `backend/src/kei/bootstrap.py:61-65`；框架 `ServerErrorMiddleware` | `debug=True` 时 Starlette 先走 `debug_response()`，**绕过注册的 handler**：实测 500 无三项头且吐完整 Traceback。当前 `app.debug` 实测为 False、`backend/src` grep `debug` 0 处、`scripts/backend.ps1` 无 `--reload`/debug 参数，故现在不触发。建议在 README 或启动处写明「本机访问方案假设 debug 关闭」。证据：`logs/probe-debug-mode.log`、`logs/probe-debug-default.log`、`logs/debug-mode-risk.md`。 |
| 低 | 观察（基线行为，非本轮引入） | 同上 | 框架层（FastAPI 0.162.2 中间件装配） | 500 的**正文**在真实 uvicorn（Windows + h11）上收不到：头部到达、`content-length: 21` 已声明、连接既不送正文也不关闭。ASGI 消息层与 TestClient 层都正常。分层矩阵证明纯 Starlette 能发、FastAPI 不能，**candidate-02 完全一样**。详见测试报告 D-10。 |
| 低 | 测试覆盖不足（原由子代理发现，我已独立核实） | `frontend/README.md:42` 同时声明「按字节限制读取、舍弃被边界切断的尾字符」与「真正非法的 UTF-8 字节触发预览读取错误」 | `frontend/tests/unit/text-preview.test.ts:22-24` | 新增用例构造 `new Uint8Array([0xff])`，**blob 仅 1 字节**，`stream: blob.size > TEXT_PREVIEW_BYTES` 为 `false`，只覆盖了小文件分支。README 声明的 >64 KiB 截断分支（`stream=true`）上的非法字节行为没有用例覆盖。不影响运行时正确性（我实测该分支抛 `TypeError` 并被 `.catch()` 接住），但**文案覆盖与测试覆盖不对齐**。证据：`logs/verify-finding-stream.log`。 |
| 低 | 回归保护缺口（原由子代理发现，我已独立核实） | 交接单第 3 条「正常、本机拒绝、404 和 405 响应保护头仍有效」 | `backend/tests/test_local_access.py`（`assert_denial_headers` 调用点 68/82/102/115/128/143/152/181/217）、`backend/tests/test_catalog.py:128,323` | `assert_denial_headers` **只断言 400/403/500 与三种已知错误状态**；`test_catalog.py` 的 404 只断言状态码，`test_catalog.py` 中含 CORP 断言的行数为 **0**。404/405 的保护头当时仅由我的手写探针 `probe_500_independent.py` 覆盖，**没有自动化回归保护**——将来若有人改动发送路径，404/405 丢头不会被测试发现。建议补两条断言。证据：`logs/verify-404-coverage.log`、`logs/verify-header-assert-scope.log`。 |

**逐条核对交接单五条要求**：

| 要求 | 结论 |
| --- | --- |
| 1 候选清单与前后一致性 | **通过**。201/201 前后两次；git 状态逐行一致。 |
| 2 同步/异步 500 + 三项头 + 无 ACAO + 固定正文 + 默认 TestClient 仍抛 | **通过**。自建独立探针 10/10；真实 HTTP 层确认头部已修复（candidate-02 无 → 03 有）；正文在 TestClient/ASGI 层正确，真实 HTTP 层见 D-10。 |
| 3 已处理异常保持原状态/说明；正常/拒绝/404/405 头仍有效 | **通过（附 1 条回归保护缺口）**。7 类异常交叉验证：CatalogError 409、BlobIntegrityError 503、OperationalError 503 均保持原 detail；ValueError/KeyError/RuntimeError/Exception 落 500 且带头。200/404/405/403 三项头齐全、无 ACAO——但 404/405 只在手工探针里验过，**无自动化断言**，见上方第 4 条发现。 |
| 4 双轴审新 handler / 共享头 / 异常传播；README 9 组、严格 UTF-8、D-09 已更正 | **通过（附本轴 2 条观察）**。handler 只注册 `Exception`（不捕 `BaseException`）；`user_middleware` 仍只有 `LocalAccessMiddleware`，未改框架栈；README 实测为「9组」且与 `lifecycle.spec.ts` 的 9 个 test 一致；严格 UTF-8 说明已补；D-09 已在上轮收尾时更正为 10 行。 |
| 5 补存 DSH 插件状态与工具清单 | **通过**。`logs/dsh-plugin-status.json`、`logs/bcdp-status-call.json`；上轮缺的调用链限制如实保留，未回填。 |

**承诺兑现核查（对照 GPT 在 `CODEX_INCREMENTAL_02_AUDIT.md` 的自述）**：

- 「保留 `create_app() -> FastAPI`」——实测通过。
- 「保留现有错误处理顺序，不包装应用返回值、不重写框架栈」——`user_middleware` 仍只有 `LocalAccessMiddleware`；未 monkey-patch；handler 注册在 `create_app` 内部，与其他三个 handler 同级。
- 「不增加依赖」——`pyproject.toml`、`uv.lock` 未变。
- 「通用 handler 不向浏览器输出异常细节」——实测正文恒为 `Internal Server Error`，不含 `Traceback`/异常消息/`.py` 路径。
- 「Starlette 发送后仍抛出原异常」——默认 TestClient 仍抛 `RuntimeError`，实测通过。
- 「已开始响应后的异常继续由框架处理，不试图发送第二份响应」——**已补测**：构造一个先 `yield b"partial-body"` 再抛 `RuntimeError` 的 `StreamingResponse`。结果：状态 200、三项头齐全、正文 `partial-body`、**没有第二份响应**（`logs\probe-partial-response.log`）。客户端不会收到「200 又变成 500」的错乱。

**范围蔓延甄别**：未发现。`frontend/src` 业务代码 0 改动（diff 只有 README 与一个新增单测）；API 契约、OpenAPI 12 条路径、schema 名、operationId、responses 全部未变；许可/入库/发布规则未动；未新增探针路由到生产源码（`app.openapi()` 的 paths 中无 `/__` 前缀）。

## 分轴结论与交接

- Standards：**3 条**（全部低等级判断项，无硬性违规），最严重为「`nosniff` 在下载响应中的第三份副本」——但我判断**不应强行合并**（会连带 `Cache-Control: no-store` 进下载响应）；限制：单轴由我本人完成，非独立子代理（原因见「依据与执行」）。
- Spec：**4 条**（1 条件性风险 + 1 基线观察 + 2 条子代理发现并经我独立核实），无阻断项；D-01 残余的 500 头缺口**已修复并经真实 HTTP 层确认**；「已开始响应后再抛异常」已补测，框架不发第二份响应、客户端看到完整 200。
- 测试证据引用：[DEEPSEEK_INCREMENTAL_03_TEST_REPORT.md](deepseek-incremental-03-test-report.md) 与 `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-incremental-03\manifest.json`。
- 需修复项／下一角色／复审固定范围：**无必须修复项**。建议（均不阻断）：① README 写明 debug 关闭前提；② 补 404/405 的保护头断言（当前无回归保护）；③ 非法 UTF-8 单测补一条 >64 KiB 的 `stream=true` 用例。下一角色 **GPT 最终复核**。复审固定范围：`local_access.py` 发送路径 + `bootstrap.py` 的 Exception handler（若后续调整）；其余 201 文件已核未变，可复用本次结论。
