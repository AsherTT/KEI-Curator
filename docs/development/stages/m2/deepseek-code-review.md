# M2 双轴代码审查报告（Deepseek）

> 依据本地 [code-review 技能](../../../../.agents/skills/code-review/SKILL.md)。未提交快照审查：无新增提交，按 [未提交代码验收](../../../collaboration/roles-and-workflow.md#未提交代码验收) 使用 `git diff --no-index` 比对基线/候选快照，不声称执行了三点 Git diff。审查结论不替代运行测试（运行测试见 [DEEPSEEK_TEST_REPORT.md](deepseek-test-report.md)）。

## 范围与前置核验

- 审查角色（GLM / Deepseek）／实际模型版本／时间：**Deepseek**／宿主运行模型 `deepseek-v4.1-flash`／2026-11-10 19:02–19:26（北京时间）。
- 是否参与该阶段开发；接替时原审查／本次实际审查范围（保留原署名）：**未参与 M2 开发**；无既有 GLM M2 审查可增量，本次为完整两轴审查。
- 任务／分支／工作目录：M2 前端工作台与本机访问保护／`main`／`E:\Codex存储\KEICurator`。
- 固定点及来源（缺失则先询问，不擅自选取）：[M2 交接单](handoff.md) 指定的未提交候选；固定点为「已提交 HEAD + 候选快照」，由交接单明确给出，未自行选取。
- baseSHA（固定点解析值）／merge-base SHA／headSHA：三者同为 `f10f4d3f3293274c19f7bfb1807d1642e7ee157e`（`git rev-parse HEAD` 实测）。因为 M2 增量全部未提交，三点 diff 为空，按约定改用快照比对。
- 基线／候选快照路径、SHA-256 清单及实际 diff 命令（未提交阶段）：
  - 基线 `E:/Codex存储/KEICurator-audits/M2/baseline-20261110/files`（清单 157 文件）
  - 候选 `E:/Codex存储/KEICurator-audits/M2/candidate-01/files`（清单 190 文件，15,150,142 字节）
  - 命令：`git diff --no-index -- "E:/Codex存储/KEICurator-audits/M2/baseline-20261110/files" "E:/Codex存储/KEICurator-audits/M2/candidate-01/files"`
- 固定点解析命令与结果：`git rev-parse f10f4d3f...` → `f10f4d3f3293274c19f7bfb1807d1642e7ee157e`，存在且等于 HEAD。
- 捕获的完整 diff 命令：`git diff f10f4d3f...HEAD` → **空**（预期内：本轮无提交）。
- 提交列表命令及记录：`git log f10f4d3f...HEAD --oneline` → **空**。
- diff 证据路径／是否非空：`E:\Codex存储\KEICurator-audits\M2\candidate-01\diff-stat.txt`（50 文件、+6621/−54），两个子代理另各自导出完整 diff 文本；**非空**。
- dirty 文件与未提交改动（默认不属于上述已提交 diff）：`git status --porcelain` 30 条（18 个 `M` + 12 个 `??` 目录/文件），候选快照已纳入全部未跟踪实现（`frontend/`、`backend/src/kei/api/local_access.py`、`backend/tests/test_local_access.py`、`scripts/browser-api.ps1`、`scripts/frontend.ps1` 等）。
- 已提交模式 ref 无效，或选定模式 diff 为空：三点 diff 为空，**已在开始前记录原因**，改用交接单授权的快照模式，不再适用「停止审查」条款。
- 审查期间 HEAD 是否变化（变化则重新固定范围）：**未变化**；测试结束后 190 文件的 SHA-256 复核仍全部一致（见测试报告）。

## 依据与执行

- Spec 来源（依序查提交 issue 引用、指定路径、匹配的 docs/specs；均无则询问）：**直接给定**——`docs/collaboration/records/M2/SPEC.md`（六条验收条件）、`records/M2/HANDOFF.md`（13 行验收矩阵）、`docs/design/direction-approved.md`（视觉基准 A）、`docs/decisions/0002-local-access-and-deployment.md`（访问依据）、`docs/development/ROADMAP.md`（阶段边界）。
- 用户明确无 Spec 时：不适用，有 Spec。
- Standards 来源（包括存在的 CODING_STANDARDS.md、CONTRIBUTING.md 及相关约定）：`AGENTS.md`、`docs/collaboration/ROLES_AND_WORKFLOW.md`、`docs/architecture/KEI_PLATFORM_DESIGN.md`（含 §12 依赖边界）、`backend/README.md`、`frontend/README.md`、`docs/collaboration/COMMIT_CONVENTION.md`。**确认仓库内不存在 `CODING_STANDARDS.md` 与 `CONTRIBUTING.md`**（与交接单第 19 行一致）。
- Standards 子代理：任务标识 `407ae051-067d-49f2-b794-ad1342b16bc3`；已提供完整 diff 命令、50 文件变更清单与重点文件路径。
- 固定 smell baseline 全文已从技能提供给 Standards 子代理（仓库标准优先；smell 是判断项）：**是**，12 条 Fowler smell 全文随 prompt 下发。
- Spec 子代理：任务标识 `c8b01dc8-0b71-4b87-95c7-3afa8bd4f2b0`；已提供 diff 命令与全部 Spec/决策/路线图文件路径。
- 两个轴线是否按技能并行、独立执行；不能满足时记录限制，不冒充已完成：**并行、独立上下文**执行；两轴限制均为静态阅读（未跑测试），本报告已用独立实测补齐关键事实（如安全头、截断边界、陈旧门禁），并明确标注哪些是实测、哪些是静态判断。

## Standards

状态：完成。

| 严重性 | 类型（明确违规／判断项） | 文件与行号 | 标准出处或 smell | 发现、影响与证据 |
| --- | --- | --- | --- | --- |
| 高 | 明确违规 | `backend/src/kei/modules/catalog.py:148-153` 与 `:261-263` | `AGENTS.md`「使用最小、直接的实现」 | 「最新状态」推导写过两遍：SQL `case()` 一份、`_version_read` 一份。两处分叉时筛选与卡片会静默不一致。本次实测 4 种状态 0 处不一致（`logs/status-consistency-probe.log`），但重复本身成立。 |
| 高（判断项，接近硬性） | possible Duplicated Code | `frontend/src/features/catalog/AssetDetail.tsx:83`、`:147`；`backend/src/kei/modules/catalog.py:244` | `KEI_PLATFORM_DESIGN` §12 第 1 条「不得各自复制发布、权限和版本规则」；原文限定 API/Agent/Pipeline，前端属文义外 | `approved_for_use && license.trim()` 在不同端重复出现；改规则需多处同步，漏改会前后端门禁不一致。 |
| 中 | possible Duplicated Code | `modules/catalog.py:113-147` | 同一逻辑形状四个标量子查询 | `latest_id`/`latest_action`/`version_action`/`deliverable_id` 仅换绑定实体，可提公共构造。 |
| 中 | possible Divergent Change | `backend/src/kei/api/local_access.py:42` | 一个类型承担四种变化原因 | 包 TrustedHostMiddleware、回环校验、Host/Origin/Sec-Fetch-Site 校验、响应头注入。本次 D-01 正是「响应头只加在一条路径」的直接后果。 |
| 中 | possible Mysterious Name / Primitive Obsession | `frontend/src/api/client.ts:20`；`api/catalog.py:66`；`local_access.py:12`；`contracts/catalog.py:111-117` | 命名未表达契约；Origin 用裸元组 | `AssetSummary` 前端改名 `CatalogItem`；`_origin` 返回 `tuple[str,str,int]` 再就地比较；嵌套 `asset/source` 造成链式取值。 |
| 中 | possible Data Clumps | `modules/catalog.py:103-110`、`api/catalog.py:75` | 五元组按位置传递 | `(q, kind, status, limit, offset)` 重复出现，宜用查询对象。 |
| 中 | possible Duplicated Code（幻数/白名单） | `App.tsx:47,51,94`；`AssetDetail.tsx:45,71,73`；`ImportDialog.tsx:41`、`SourceManager.tsx:77` | 同一常量分散 | 页大小 12、64 KiB、24/2000/51、`[400,401,403,404,409,413,415,422]` 各有多份副本。其中 64 KiB 与 D-03 直接相关。 |
| 低 | possible Duplicated Code | `App.tsx:11`、`features/catalog/format.ts:3` | 两份 `statusNames` | 一份多 `empty`，易漂移。 |
| 低 | possible Duplicated Code | `backend/tests/conftest.py:122-123` 等 10 余处 | 重复构造 `TestClient(base_url=..., client=("127.0.0.1", 50000))` | 宜提 fixture。 |
| 低 | possible Middle Man | `client.ts:98` | `preview: fileBlob` 单行转发 | 可读性冗余，成本极低。 |

工具已强制检查的格式、类型问题未重复报告（Ruff/format/mypy/oxlint/tsc 均已通过）。

## Spec

状态：完成。

| 严重性 | 类型（缺失／部分实现／范围蔓延／实现错误） | Spec 原句与位置 | 文件与行号 | 发现、影响与证据 |
| --- | --- | --- | --- | --- |
| 低 | 部分实现 | SPEC:10「资产详情：版本历史…」 | `AssetDetail.tsx:164`、`modules/catalog.py:406-422`、`contracts/catalog.py:95-108` | 详情只有版本状态列表；用户被强制填写的撤回原因写入 `publication_events.reason` 后**没有任何读取出口**，`VersionRead` 不含事件字段。影响：用户无法回看「为什么撤回」。 |
| 低 | 部分实现 | SPEC:24「空态、加载、服务失败、校验失败、幂等重试可理解并恢复」 | `AssetDetail.tsx:170`（对比 `:158`） | 来源状态刷新失败只有一行提示，无重试按钮；同类失败在版本读取处却有「重试读取版本」。影响：需关闭重开弹窗才能恢复。本次实测未触发该路径（来源接口全程可用）。 |
| 无（澄清） | 范围蔓延甄别 | SPEC:9、:16 | `api/catalog.py:66`、`frontend/tests/serve_api.py:22-42` | 新增 `GET /api/v1/catalog/assets` 是「全库搜索/筛选/分页」所必需，非蔓延；测试 API 直连独立测试库并 TRUNCATE 已由 HANDOFF 第 50 行授权；Papa Parse 新增运行时依赖见 `docs/research/m2-frontend-foundation.md:10`。均判为合规。 |
| **高** | 实现错误 | decisions/0002:14「响应声明 same-origin 资源策略、nosniff 及 no-store」 | `backend/src/kei/api/local_access.py:59-83` 对比 `:85-91` | 中间件自返的 400/403 未经过 `protected_send`，三项头缺失。**已独立实测确认**（200 与 TrustedHost 400 有头，LocalAccess 400/403 无头）。影响：与决策声明不一致；不改变「请求被拒绝」结论，也不产生跨源读取。对应测试报告 D-01。 |
| 中 | 实现错误 | SPEC:13「固定版本获取以实时服务端结果为准」 | `frontend/src/api/client.ts:66`、`AssetDetail.tsx:130` | 前端持有陈旧 `download_allowed=false` 时直接抛 409、按钮禁用，不发请求。**已独立实测确认**：服务端发布并 200 可下载后，界面仍显示「当前可获取：暂无」。反向（陈旧 true→服务端 409）正确。对应测试报告 D-02。 |
| 中 | 实现错误 | SPEC:25「预览内容作为数据渲染」的可读性 | `AssetDetail.tsx:45`、`:73` | `slice(0, 64*1024)` 按字节切 UTF-8。**已独立实测确认**：边界落在「中」字中间时预览出现 1 个 U+FFFD（`len=65536`, `replacements=1`）。对应测试报告 D-03。 |
| 低（文档） | 证据口径 | — | `docs/design/implementation-polish.md:21` | 写「浏览器 6 组回归通过」；`lifecycle.spec.ts` 实为 8 个 test，HANDOFF 与 CURRENT_STATE 也写 8 组。**已点数确认 8 个 test**。对应测试报告 D-04。 |
| — | 已核对通过（未发现问题） | — | — | 发布/撤回/固定版本门禁（`modules/catalog.py:380-428`）；最新版 vs 可交付版分离（`:137-153`，实测 0 处不一致）；坏新版保留旧交付版（实测隔离 v2 后 v1 仍可获取）；导入幂等（含三类响应丢失，实测只 1 版）；回环 peer/Host/Origin/Sec-Fetch-Site/伪造转发头（19 项原始套接字）；三处 127.0.0.1 监听；Vite 代理 `changeOrigin:false`；React 19.3.1 + TS 5.9.3 + Vite 8.3.7 与生成 OpenAPI 类型、`features/catalog` 目录；无 Docker/K8s/账号/Roboflow/OCR/Agent 入口、无演示数据注入。 |

## 分轴结论与交接

- Standards：**发现 11 条**（硬性 1、判断项 10），本轴最严重为「最新状态规则双写」；限制：静态比对，未验证数据库往返与 React Query 缓存行为，未审 `package-lock.json` 与生成的 `schema.ts`。
- Spec：**发现 8 条**（部分实现 2、范围蔓延甄别 2（均判合规）、实现错误 3、文档 1），本轴最严重为「拒绝响应缺声明的安全头」；限制：子代理为静态阅读；其中 3 条（安全头、陈旧门禁、UTF-8 截断）已由本报告作者用实机探针复现确认，其余为静态判断。
- 测试证据引用（没有则明示未验证）：[DEEPSEEK_TEST_REPORT.md](deepseek-test-report.md) 与 `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\manifest.json`（46 个文件的大小与 SHA-256）。两轴自身的判断全部在测试中另有对应实测或明确标注「未验证」。
- 需修复项／下一角色／复审固定范围：建议修复 D-01（统一走 `_deny`）、D-02（以服务端响应为准或给出陈旧提示）、D-03（按码点或流式解码截断）、D-04（改文档）；两条「部分实现」由 GPT 决定是否属于 M2 范围。下一角色为 **GPT 最终技术复核**。修复后复审固定范围：`local_access.py` 全部拒绝分支（19 项原始套接字重跑）+ 下载授权链路（双向）+ 预览截断边界；其余 190 文件哈希不变部分可复用本次审查结论。

## 事后更正（2026-11-10 晚，candidate-02 复测时补记，不改动上文原文）

GPT 复核指出两处计数与上文汇总句不符，经复算确认成立，此处如实更正并保留原文：

1. **Standards 条数**：上文「发现 11 条」是计数错误。按上表管道符重数，**Standards 表实际为 10 个数据行**（高 2、中 5、低 3）。GPT 的「实际10行」更正成立；本条以 10 行为准。
2. **证据清单条数**：上文写「46 个文件」，我复测时重新生成 manifest 后实为 **59 项**（后续复测又追加了探测脚本与日志）。当时报告落笔时的数字已过时，以目录内 `manifest.json` 的实际条目为准。
3. 上文「Spec 发现 8 条」中的 2 条范围蔓延甄别本已判为合规，不属于待修项；若按「需处理发现」计，Spec 轴为 6 条。原文表述保留，避免事后改写结论。
