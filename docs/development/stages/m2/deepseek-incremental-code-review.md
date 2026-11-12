# M2 candidate-02 增量双轴代码审查（Deepseek）

> 依据本地 [code-review 技能](../../../../.agents/skills/code-review/SKILL.md)。本轮为「未提交快照的增量审查」：只审 candidate-01→02 的差异，不重复审未变化代码；上一轮已由 GPT 裁定且未变化的判断项不再重复。审查不替代运行测试（见 [DEEPSEEK_INCREMENTAL_TEST_REPORT.md](deepseek-incremental-test-report.md)）。

## 范围与前置核验

- 审查角色／实际模型版本／时间：**Deepseek**（未参与 M2 开发、未参与本轮修复）／`deepseek-v4.1-flash`／2026-11-10 22:20–22:28。
- 是否参与该阶段开发；接替时原审查／本次实际审查范围：否。原 [DEEPSEEK_CODE_REVIEW.md](deepseek-code-review.md) 保留不改署名；本次只覆盖增量。
- 任务／分支／工作目录：M2 修复增量／`main`／`E:\Codex存储\KEICurator`。
- 固定点及来源：[增量交接](incremental-handoff-02.md) 指定的 candidate-01 为增量 base；未自行选取。
- baseSHA／merge-base／headSHA：三者同为 `f10f4d3f3293274c19f7bfb1807d1642e7ee157e`；三点 diff 为空（本轮无提交），按约定改用快照比对。
- 基线／候选路径与 diff 命令：
  - base `E:/Codex存储/KEICurator-audits/M2/candidate-01/files`
  - 候选 `E:/Codex存储/KEICurator-audits/M2/candidate-02/files`
  - `git diff --no-index -- <base> <candidate>` → 退出码 1（有差异），21 文件 +574/−56。
- 提交列表：`git log f10f4d3..HEAD --oneline` → 空。
- diff 证据路径／是否非空：`candidate-02/diff.patch`（111 355 B）、`diff-stat.txt`（1 382 B）；两个子代理各自导出完整文本。**非空**。
- dirty 文件：`git status --porcelain -uall` 144 行、staged 0，与候选冻结时的 `git-status.txt` 逐行一致。
- 审查期间 HEAD 是否变化：未变化。**但复测期间工作区有 3 份计划文档被改动**（`CURRENT_STATE.md`、`FRONTEND_BRIEF.md`、`ROADMAP.md`，22:26:14，非本审查者所为；GPT 留证于 `M2/planning-update-20261110`）。实现/测试/Spec 193 文件 SHA-256 未变，故本审查对 candidate-02 实现仍成立；涉及这 3 份文档的结论按「复测期间新版本」单独标注。

## 依据与执行

- Spec 来源：[增量验收矩阵](incremental-handoff-02.md) 七行、[GPT 逐项裁定](codex-deepseek-audit.md)、[M2 Spec](spec.md) 六条、[本机访问决策](../../../decisions/0002-local-access-and-deployment.md)、[平台功能地图](../../feature-map.md)、[路线图](../../roadmap.md)。
- Standards 来源：`AGENTS.md`、`ROLES_AND_WORKFLOW.md`、`KEI_PLATFORM_DESIGN.md`（§12）、`backend/README.md`、`frontend/README.md`、`COMMIT_CONVENTION.md`。仓库仍无 `CODING_STANDARDS.md` / `CONTRIBUTING.md`。
- Standards 子代理：`65d0c547-dddf-4424-8067-3ff281994343`；提供了增量 diff 命令、变更文件清单、上一轮 10 条裁定摘要与 smell baseline 全文。
- Spec 子代理：`d8be9f40-390f-44b9-9502-622dd85554cc`；提供了 diff 命令、七行矩阵、D-01～D-06 裁定与全部 Spec/决策/路线图路径。
- 是否并行独立：**是**，两个独立上下文并行执行；两轴结论均为静态阅读，关键项由我用实机探针复核（500 头、text-preview 边界、拒绝头），并在下方标注哪些是实测。

## Standards

状态：完成。增量发现 **7 条**（硬性 1、判断项 6），无新增高等级违规。

| 严重性 | 类型 | 文件与行号 | 标准出处 / smell | 发现与影响 |
| --- | --- | --- | --- | --- |
| 中 | 明确违规 | `docs/collaboration/records/M2/HANDOFF.md:7` | `ROLES_AND_WORKFLOW.md:87`「每个结论对应实际执行版本、范围与证据」；`KEI_PLATFORM_DESIGN.md:265`「避免文档保留多个同时生效的结论」 | 写「Standards轴11条」，与 `CODEX_DEEPSEEK_AUDIT.md:28`、`CURRENT_STATE.md:30` 的「实际10行」冲突。**我用管道符重数原表：确为 10 行**，即我上轮报告里的「11 条」是计数错误，GPT 的更正成立。影响：下一验收者可能按 11 条找不存在的项。正确做法是改 HANDOFF 那句与我上轮报告的汇总句，而非改 GPT 的更正。 |
| 中 | possible Duplicated Code | `frontend/src/features/catalog/AssetDetail.tsx:152-156`（对比 `:85-90`、`App.tsx:64`） | 查询键字面量三处重复 | `refresh` 自己拼 `['catalog']`；键名漂移会静默漏刷。属判断项，成本低但不紧急。 |
| 低 | 部分采纳 | `AssetDetail.tsx:74`、`frontend/README.md:40` | 幻数清理只做了一半 | 判断已改用 `TEXT_PREVIEW_BYTES`，同句文案「仅预览前 64 KiB」与 README 仍硬编码。改常量后文案会失真。 |
| 低 | 判断项 | `frontend/tests/browser/lifecycle.spec.ts:337`、`:277,283,289` | Duplicated Code（测试内幻数） | 测试用 `64 * 1024` 与 13/12，未引用常量。与生产代码不同，测试内硬编码可接受，但会与常量漂移。 |
| 低 | 文档不同步 | `frontend/README.md:38` | 报告真实性 | 仍写「8组测试」，现为 9 个 test。该文件在候选清单内且未变。 |
| 低 | 判断项 | `AssetDetail.tsx:68,168,180`（及`:50`） | Duplicated Code | 四处同形「错误行 + 重试按钮」，本轮新增第 4 例。上轮已裁定不为条数扩封装，仅记录。 |
| 低 | 判断项 | `frontend/tests/browser/lifecycle.spec.ts:334-380` | Divergent Change | 单个用例混装刷新恢复、UTF-8 边界、下载字节校验、来源 503 重试。失败定位会变慢，但保持了串行状态依赖。 |

**采纳项核对（我独立确认已到位）**：`App.tsx:49,53,96` 三处页大小全部替换为 `PAGE_SIZE`，grep 无残留 `12`；`statusNames` 展开后 `empty` 仍进入筛选下拉，与后端 `CatalogStatus` 一致；`TEXT_PREVIEW_BYTES` 是生产代码唯一来源；`local_access.py:55-61` 全部自返分支共用 `protected_send`；`client.ts:66` 的硬短路已删除。
**上一轮已裁定且未变化，不再重复**：最新状态 SQL/Python 双写、前端 `sourceAllowed` 与后端许可、四个标量子查询、`TestClient` 重复、`preview: fileBlob`。

## Spec

状态：完成。增量发现 **7 条**（部分实现 3、范围辨析 2、实现冲突 2），最严重为 D-01 未覆盖未捕获异常的 500。

| 严重性 | 类型 | Spec 原句与位置 | 文件与行号 | 发现、影响与证据 |
| --- | --- | --- | --- | --- |
| 中 | 部分实现 | 交接单第 19 行「所有到达 ASGI 的响应有 CORP same-origin、nosniff、no-store 且无跨源放行」 | `backend/src/kei/api/local_access.py:55-61`；Starlette 1.10.0 `build_middleware_stack` | `ServerErrorMiddleware` 在所有 user middleware 之外，未捕获异常的 500 不经过 `protected_send`。**我已用真实 `create_app()` 实测确认**：200/404 有头，500 三项全空；已处理的 409/503 有头；真实 8012 服务的 200/404/405/docs 有头。声明因此严格不成立，但 500 体是默认 `Internal Server Error`、不含业务数据、同源策略仍生效，属边界差异，非越权。建议注册 500/Exception handler 或把 ServerErrorMiddleware 纳入统一发送，并补一条 500 头断言。 |
| 中 | 部分实现 | 交接单第 24 行「刷新入口桌面/手机和键盘可操作、无横向溢出」 | `frontend/tests/browser/lifecycle.spec.ts:97`（375 用例未碰刷新）、`:334-380`（新用例只在 1440 跑） | 该矩阵行**没有自动化覆盖**，此前只有 GPT 人工截图。**我已用 DSH 在 375×812 实测补齐**：刷新按钮 106×44 可见可点、无横向溢出、Tab+Enter 与 Esc 均正常。缺口在测试层面而非产品层面，建议把该断言并入 375 用例。 |
| 中 | 文档冲突 | 交接单「增量矩阵」要求核对文档一致性 | `HANDOFF.md:7` vs `CODEX_DEEPSEEK_AUDIT.md:28` / `CURRENT_STATE.md:30` | 「11 条」与「10 行」并存。**我重数确为 10 行**，错在我上轮汇总；需更正 HANDOFF 与我上轮报告的汇总句。 |
| 低 | 范围辨析（判合规） | SPEC:9 / :16「不加演示数据、不虚报能力」 | `FEATURE_MAP.md:14,:21` | 未把 M3～M7 写成已完成；M4「当前未实现」；无新增事件 API/契约；D-05 明确延后 M3-Q2（`ROADMAP.md:25`）。仅一处口径不对称：`:14` 把 Dagster 写成既定、`:18` 对 Agent 写「M6 验证」——观察项，不判违规。 |
| 低 | 范围辨析（判合规） | 同上 | `App.tsx:74,96`、全仓「资料」文案 | 「资产库」只改到标题与 h1，跳转链接与分页 aria-label 仍是「资料」。改动面没有扩大（合规），但也未收尾，术语会短期并存。 |
| 低 | 实现冲突 | SPEC:25「预览内容作为数据渲染」的可读性 | `AssetDetail.tsx:74`、`text-preview.ts:1` | 常量提取后文案仍写死「64 KiB」，改常量会与文案失真。 |
| 低 | 实现冲突 | 交接单「文本边界」承诺「舍弃不完整尾字符」 | `text-preview.ts:6`、`AssetDetail.tsx:50`、`tests/unit/text-preview.test.ts:15` | `fatal: true` 对真正非法字节会抛错（我实测 `TypeError`），退回「无法读取文本预览」；candidate-01 是显示替换符。单元里名为「原文替换字符均保留」只测合法 U+FFFD，未覆盖非法字节。影响低（M1 `text.utf8` 门禁保证入库文本合法），但行为确有变化，需在文档里说明。 |

**正向排除（我担心过、实测没问题）**：`protected_send` 提前后 200/404 正确带头且拒绝响应无 ACAO，未修成跨源放行；`statusNames` 展开保留 `empty`；`PAGE_SIZE` 无残留 12；14 单元 / 9 组浏览器与 `CURRENT_STATE.md:45` 的计数一致，未虚报。

## 分轴结论与交接

- Standards：**7 条**（硬性 1、判断项 6），最严重为交接单与 GPT 复核记录对 Standards 条数给出 11 / 10 两个互相矛盾的说法；限制：全部静态比对，未运行套件。
- Spec：**7 条**（部分实现 3、范围辨析 2、实现冲突 2），最严重为 D-01 未覆盖未捕获异常的 500 响应；限制：子代理为静态阅读，其中 500 头、text-preview 边界、拒绝头三项已由我用实机探针复核。
- 测试证据引用：[DEEPSEEK_INCREMENTAL_TEST_REPORT.md](deepseek-incremental-test-report.md) 与 `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-incremental\manifest.json`（59 项）。
- 需修复项／下一角色／复审固定范围：建议修复 500 头（产品）、HANDOFF 与我上轮报告的 11→10（文档）、`AssetDetail.tsx:74` 文案与 README 计数（文档）、可选把刷新入口与 500 头纳入自动化。下一角色 **GPT 最终复核**。复审固定范围：`local_access.py` 发送路径（含 500）+ `text-preview.ts`（若调整 fatal 策略）；其余 193 文件已核未变，可复用本次结论。
