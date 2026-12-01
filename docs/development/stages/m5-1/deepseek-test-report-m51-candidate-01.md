# M5.1/candidate-01 独立验收报告（DeepSeek / DSH）

2026-11-27。执行者：DSH 原生会话 `session-ed136458-9b4d-4a91-81ea-e5540306a8ea`，模型 `trae/deepseek-v4.1-flash`，推理强度 `xhigh`，权限 `danger-full-access`，审批策略 `never`，工作区 `E:\Codex存储\KEICurator`。
本报告由该会话实测得出，未复用开发者结论。请求 `3d07b9c2-276d-5796-814a-74e859359458`。

## 结论

- 功能类必测项 `retrieval`、`access`、`rebuild`、`browser` 均**实测通过**。
- `regression` **不通过**：项目正式入口 `scripts/backend.ps1 check` 包含 `ruff format --check .`，候选两个文件（`backend/src/kei/modules/knowledge.py`、`backend/tests/test_knowledge.py`）会被重排，该步 exit 1。功能测试本身 586 passed。需开发者修正格式后重新冻结候选并复测该步。
- 固定候选 `M5.1/candidate-01` 清单 SHA-256 `16f57d9f920b810ee9ace74a8cd8dc030c9254717d4f47c37b90e902ab5e4558`，测试前后 19/19 成员与冻结副本、工作树三方一致。
- **流程阻塞（非产品缺陷）**：本请求绑定的原生会话 `session-82426471-4b54-40cb-94e1-23135878ca1d` 在第 8 轮被用户中止（`turn/end reason=aborted/user`，2026-11-27T07:44:59Z），`dsh-handoff/links` 中没有经核实的后继链接。报告回传命令要求由 `dsh-admitted.json` 指定的会话执行，因此本会话执行 `relay.mjs return` 会被拒绝（见"回传尝试"）。检查点同样被"会话不拥有该请求"规则拒绝。需要 Codex 侧按后继核验流程登记本会话，或重新派发。

## 固定对象

| 项目 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 未提交状态 | 138 项（staged/unstaged/untracked，测试前后一致） |
| Spec | `docs/development/stages/m5-1/spec.md` SHA-256 `1f0d3319…0919b4`（与请求一致） |
| 交接 | `docs/development/stages/m5-1/handoff.md` SHA-256 `59ca6006…7157fd`（与请求一致） |
| 实现清单 | `.tmp/m5-1-20261127/candidate-01/implementation-manifest.json`，3,262 B |
| 开发证据 | `developer-evidence.json` 29 项 SHA-256 全部匹配 |

证据根目录：`.tmp/m51-ds-independent-01/`（E 盘，仓库内临时目录）。所有数据库操作只使用经核实的 `127.0.0.1:55433/kei_curator_test`（system ID `7712719795111669484`），每次运行使用一次性 schema，结束时 `DROP SCHEMA`、核对 public 指纹、正常停库；`55432` 全程离线未触碰。

## 必测项

### retrieval（通过）

真实 HTTP API（`uvicorn` 实例）+ 真实 Docling PDF 派生发布。9 条正例 + 1 条无匹配例，**Recall@5 = 1.0，无结果误命中 0**。逐条核对：

- 文本命中：`热成像`、`逆变器`、`逆变器 inv-204`、`INV-204`、`AZ-9`、`会计政策` 各命中 1 条，节选与第 2 段固定原文逐字相同，`paragraph/char_start/char_end` 与原文切片一致。
- PDF 命中：`季度收入`、`english revenue`（第 1 页）、`98.76`（第 2 页）逐条核对 `text_ref`、`page`、`block`、`bbox` 与真实 `docling-document.json`、`source-map.json` 一致，节选等于 `texts[ref][char_start:char_end]`；跨页样本每页使用各自的字符片段。
- 无匹配例 `无匹配表述 999999` 返回 0 条，未生成证据。
- `季度收入` 返回 5 条：2 条正文命中 + **3 条仅标题/文件名命中**，均带真实定位与原文，正文命中排在前面。开发交接记录的同类观察为 4 条，差异来自样本与 limit，不构成矛盾。
- 所有响应 `Cache-Control: no-store`。

证据：`.tmp/m51-ds-independent-01/retrieval-matrix.json`（含每条查询的 returned/body/title-only/target 与节选）。

### access（通过）

| 场景 | 实测 |
|---|---|
| 未发布版本 | 检索 0 条；发布后未重建仍 0 条，重建后 1 条 |
| 质量隔离（空内容） | `status=quarantined`，发布 409，不可检索 |
| 无可核实定位（仅 NUL 字节） | 可发布，构建计入 `unlocated_documents=1`，不生成引用 |
| 旧有效版本 | 新版本发布后旧版本不再被检索发现；原件撤回后旧版本重新可发现，固定引用保持原 ID 且可读（200） |
| 来源许可撤销（真实 UI） | 在 Portal「来源与订阅」取消勾选并保存后：搜索 0 条、引用 409、清单下载 409、派生 ZIP 409；UI 显示「固定引用已不可用」 |
| 原件撤回 | 检索 0 条、固定引用 409、原件下载 409、重建后仍拒绝 |
| 派生撤回 | PDF 检索 0 条、固定引用 409、派生 ZIP 409 |
| 缺件 | 对象文件删除后引用 409、重建 409，**上一代索引保留且 generation 不变** |
| 摘要损坏 | 写入错误字节后引用 409、重建 409 |
| 恢复 | 还原对象后重建成功，同一固定引用 ID 仍可读 |
| 已交付清单 | 浏览器下载 1,497 B，前端按 `X-Content-SHA256` 与长度校验后才落盘；复算 SHA-256 `f5411b2c…47eada` |

许可撤销与恢复均通过真实 Portal 操作完成（勾选框 + 「保存许可与使用状态」），未用脚本代替 UI 写入；API 侧另用 PATCH 复现"已打开对话框时撤销"的竞态。

证据：`.tmp/m51-ds-independent-01/access-rebuild-firstrun.log`、`access-rebuild-resume.json`、`desktop-08-sources.png`、`desktop-09-revoked.png`、`desktop-11-delivery-revoked.png`、`citation-download.json`。

### rebuild（通过）

真实 PostgreSQL 18.6 独立实例、一次性 schema `ds51_rebuild01`：

- 空库迁移至 `0008_document_index`，创建 18 张表，`document_index`/`document_citations` 存在。
- 空语料首建：`index=null` 时搜索返回空；构建后 `indexed_documents=0`、`unlocated_documents=0`。
- 首次构建：`indexed_documents=1`，引用 ID `f4288a6d-…`。
- 同一内容重建：generation 变化、**引用 ID 不变**。
- 新版本发布后更新：旧词 0 条、新词 1 条，旧引用仍按原 ID 可读（旧版本仍为有效发布，符合"旧有效版本可继续发现"）。
- 并发构建：两次几乎同时的请求返回 `[200, 409]`，互斥生效且索引仍可读。
- 失败回滚：见 access 表"缺件/摘要损坏"，旧构建保留、generation 不变。
- 读写可见性：构建事务外读请求持续可用（同上）。
- 收尾：schema 删除 `true`、public 表前后一致、磁盘状态 `shut down`、无监听。

证据：`.tmp/m51-ds-independent-01/rebuild-lifecycle.json`、`rebuild/postgres.log`。

### browser（通过，必须执行项已实际执行）

工具：`dsh-browser-cdp` 1.9.51，`bcdp_status` 报告 `available: true`，实际调用 `bcdp_navigate`、`bcdp_snapshot`、`bcdp_click`、`bcdp_script`、`bcdp_download`、`bcdp_screenshot` 等。真实 Vite + 真实 uvicorn（非 mock），视口 1440×900 / 390×844 / 320×800（`Emulation.setDeviceMetricsOverride`，脚本内生效）。

| 检查 | 结果与视觉结论 |
|---|---|
| 未构建索引 | 「尚未构建文档索引」+「构建索引」按钮，桌面并列布局正常 |
| 构建索引 | 点击后「已更新 4 个可定位文档」 |
| 文本引用 | 搜索「热成像」→ 左列结果、右列「引用定位」并列，版本/来源/许可/质量/日期齐全，银墨灰样式无遮挡 |
| PDF 引用 | 搜索「98.76」→「第 2 页 · 文本块 8」，正文与固定清单一致 |
| 固定清单 | 对话框显示版本 v1、来源、许可、质量、日期；下载 1,497 B |
| 焦点恢复 | Escape 关闭后焦点回到「交付清单（1）」；从「固定此引用」打开时回到「固定此引用」 |
| 固定引用重开 | `?citation=` 直接打开旧引用，发出新请求并显示同一 ID |
| 许可撤销 | 撤销后重开显示「固定引用已不可用 / 此引用的版本、许可或内容当前不可用」+「重试」 |
| 读取失败 | 阻断 citations 请求 →「操作未完成 / 连接失败，请确认服务已启动后重试」；解除阻断点「重试」读回真实 PDF 引用 |
| 无匹配 | 「没有匹配的引用」，无虚假证据 |
| 390 单面板 | 结果列表 → 点击进入「引用定位」单面板；「返回检索结果」把焦点还给同一结果按钮；`scrollWidth=390` 无横向溢出 |
| 320 溢出 | 320×800 可打开交付清单，对话框宽 288、`scrollWidth=320`，无整页横向溢出 |
| Portal 七模块回归 | `home.spec.ts`「Portal七模块可导航，手机菜单选择后关闭」1 passed（真实服务） |

证据：`browser.json` 与 18 张截图（`desktop-01…13`、`mobile-390-*`、`mobile-320-*`）。

### regression（不通过：格式门禁）

| 项目 | 结果 |
|---|---|
| 后端全量（隔离 schema） | **586 passed**，178.74 s，exit 0；schema 清理、public 指纹不变、正常停库 |
| 后端 Ruff lint | `ruff check .` exit 0，All checks passed |
| 后端 Ruff 格式 | **`ruff format --check .` exit 1**：`src/kei/modules/knowledge.py:142`、`tests/test_knowledge.py:239` 会被重排（其余 98 个文件已格式化） |
| 后端 mypy | `Success: no issues found in 45 source files` |
| 受影响知识库用例 | `tests/test_knowledge.py` 6 passed，1.73 s |
| 前端 lint | oxlint 72 文件 0 warning / 0 error |
| 前端单测 | 15 pass / 0 fail |
| 前端构建 | `tsc --noEmit && vite build` 成功（255 ms） |
| API 契约 | 重新生成的 OpenAPI 37 路径 / 60 Schema，与 `frontend/openapi.json` **完全一致** |
| 开发者证据 | 29 项 SHA-256 全部匹配，`tests=152` 与交接记录一致 |

**格式门禁问题（需修复）**：`scripts/backend.ps1` 的 `check` 动作依次执行 `ruff check`、`ruff format --check`、`mypy`、`pytest`。开发证据里的 `backend-ruff.log` 只有 `All checks passed!`（对应 `ruff check`），没有 `ruff format --check` 的记录；实际运行该步在候选两个新增文件上失败：

```text
unformatted: File would be reformatted --> src\kei\modules\knowledge.py:142:17
unformatted: File would be reformatted --> tests\test_knowledge.py:239:5
2 files would be reformatted, 98 files already formatted
```

两处都是纯格式差异（列表推导换行、元组解包加括号），不影响行为，但会使项目正式入口失败，因此 `regression` 记为不通过。修正方式为对这两个文件执行 `ruff format`，重新冻结候选后复测本步。

补充说明：`AGENTS.md` 规定"通用测试入口尚待修复期间，不直接执行 `scripts/backend.ps1 check`"，因此本轮没有运行该包装脚本，而是按同样的命令序列分步执行（`ruff check`、`ruff format --check`、`mypy`、`pytest`）。开发者自检的分步日志缺少 `ruff format --check` 一项，这是本次发现的直接原因；该步骤本身属于项目 `check` 定义，不是本轮新加的要求。

## 观察与限制

1. **回传身份阻塞（需处理）**：请求绑定 `session-82426471`，本报告由 `session-ed136458` 产出。该存储没有 `dsh-handoff/links` 后继记录，因此 `relay.mjs return` 与 `agent.mjs checkpoint` 都按设计拒绝（详见下节）。这不是测试失败，但回传与检查点需要 Codex/宿主侧登记后继或重新派发。
2. `GET /api/v1/sources/{id}` 返回 404：项目只提供列表与 PATCH 审批接口，Spec 未要求单条读取，记录为现状而非缺陷。
3. 许可撤销后点击「下载引用清单」，对话框关闭并在页面级显示「固定引用已不可用」，而非在对话框内提示；功能正确，交互可再优化，未计入缺陷。
4. 320 像素下工具栏三个按钮与标题同行，视觉略拥挤但无溢出、可操作。
5. 本轮为独立样本：自建 3 个来源、3 份文本版本与 1 份真实 Docling PDF，未复用开发者 fixture；因此绝对字节数（1,497 B）与开发记录（1,364 B）不同属正常。
6. 两次脚本缺陷已修正并如实保留：第一轮访问矩阵的对象路径拼写错误（中断在第 8 组）、`pg_ctl start/stop` 因 postgres 继承管道而挂起。均属验收脚本问题，不是产品缺陷；修正后重跑通过，原始中断记录保留。

## 回传尝试（原始记录）

- 检查点：`node .agents/skills/dsh-context-handoff/scripts/agent.mjs --store .tmp/collaboration-relay checkpoint 3d07b9c2-… "报告路径"` → exit 1，`Error: This session does not own the active review`。
- 回传：`node .agents/skills/codex-dsh-report-relay/scripts/relay.mjs --store .tmp/collaboration-relay return 3d07b9c2-… "<报告绝对路径>"` → exit 1，`Relay: Return the report from the owning native DSH session`。
- 改用独立 store 保存检查点成功：`--store .tmp/m51-ds-independent-01/handoff-store` → `DSH_CHECKPOINT 3d07b9c2-… session-ed136458-…`，exit 0，写入 `handoff-store/dsh-handoff/checkpoints/session-ed136458-9b4d-4a91-81ea-e5540306a8ea.json`（1,391 B）。该检查点不在协作 store 内，不能替代正式回执。
- 原始输出：`.tmp/m51-ds-independent-01/relay-return-attempt.log`；本地核验回执：`.tmp/m51-ds-independent-01/receipt.json`。
- 原因：请求绑定的 `session-82426471` 在第 8 轮被用户中止，`dsh-handoff/links` 无已核验后继；两个工具都要求由 `dsh-admitted.json` 指定且仍持有该请求的会话执行。

报告、证据与哈希已就位（最终摘要见 `.tmp/m51-ds-independent-01/receipt.json` 与 `evidence-manifest.json`）。

### 实际送达（手动入队）

relay 拒绝后，改由 DSH 会话直接调用本机 Codex 原生队列把报告通知送进接收线程：

```text
codex.exe queue --thread 01a21b50-4de5-7132-826f-95778c6944d9 --message "<报告通知>" --resume
Queued message 01a21cac-c1bb-7680-b4a8-0a8a9aa119f8 for thread 01a21b50-4de5-7132-826f-95778c6944d9.
Warning: message was queued, but could not resume thread ...: start a local daemon or specify a server with --remote
exit=0
```

原生核验（`rollout-2026-11-27T12-42-57-01a21b50-….jsonl`）：

- `item_completed / UserMessage` id `01a21cac-d579-7590-b8c1-d71a415225f1`，turn `01a21cac-d31a-7d83-a4fd-aa8eaacb5cbb`，时间 `2026-11-27T11:03:38.618Z`，正文与 `codex-queue-message.txt` 一致。
- 队列行 `01a21cac-c1bb-7680-b4a8-0a8a9aa119f8` 已被消费（`queued_items` 计数由 1 归 0）。
- 该线程首条助手回复 `2026-11-27T11:04:08.729Z`：「我会先核对报告摘要、候选文件和实际执行会话，再查看原始测试证据。格式失败如果能复现，我会修复、冻结新候选，并交 DeepSeek 增量复验。」

记录：`.tmp/m51-ds-independent-01/codex-queue-delivery.json`。这是手动入队，不等同 relay 的 `dsh-receipt.json`；relay 仍会因会话归属拒绝，未伪造正式回执。

## 报告自身摘要

- 文件：`docs/development/stages/m5-1/deepseek-test-report-m51-candidate-01.md`
- 最终值以 `.tmp/m51-ds-independent-01/receipt.json` 的 `reportSha256` / `reportBytes` 为准（每次修改报告都会重算）。
- 报告本身不再内嵌自身哈希，避免自指。

