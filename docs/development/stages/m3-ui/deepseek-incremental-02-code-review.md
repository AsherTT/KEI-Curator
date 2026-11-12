# M3-UI candidate-02：增量双轴代码审查

2026-11-12 至 2026-11-13。执行者：**Deepseek（deepseek-v4.1-flash），DSH 会话**。审查对象：GPT 在 candidate-01 之后的复核修复补丁（candidate-02）。**未参与该补丁开发**；结论不替代 GPT 最终复核，也不替代运行测试（另见[增量测试报告](deepseek-incremental-02-test-report.md)）。

## 范围与前置核验

- 任务／分支／工作目录：M3-UI 增量复核；`main`；`E:\Codex存储\KEICurator`。
- 固定点来源：交接记录指定的候选对比，**无可用 Git 固定点**（HEAD 未随本轮推进，实现全部为未跟踪文件）。按[未提交代码验收](../../../collaboration/roles-and-workflow.md#未提交代码验收)采用快照审查。
- baseSHA／merge-base／headSHA：HEAD `f10f4d3f3293274c19f7bfb1807d1642e7ee157e` 不包含本轮实现（`git status` 显示 `?? frontend/src/`、`?? frontend/tests/`、`?? frontend/package.json`），故 `git diff HEAD` 为空，**不能**用三点 diff 审查本轮增量。
- 快照：基线 `candidate-01/files`（manifest `47c630fe…`）；候选 `candidate-02/files`（manifest `715dc696…`，252 文件 / 2,521,812 字节，metadata `2026-11-12T13:31:02Z`）。两者逐文件 SHA-256 与 metadata 全部一致（missing=0，mismatch=0）；测试前后工作区 drift=0/252。
- 实际 diff 命令：`git diff --no-index <candidate-01>/files/<path> <candidate-02>/files/<path>`（退出码 1 表示有差异，非失败）。
- 增量清单：`changes.json` 263 条＝19 changed＋5 added＋4 deleted＋235 `scope_omitted_existing_reference`。235 条排除项经核对在工作区全部仍存在，且**无一属产品源码/测试/脚本**（233 条 `design-demos`、2 条 `.huashu-design`），故排除属范围收窄而非删除实现。
- 审查期间 HEAD 未变化；未提交、未 push。

## 依据与执行

- Spec 来源：`docs/collaboration/records/M3-UI/SPEC.md`（阶段验收矩阵）、`CODEX_REVIEW.md`（GPT 逐项裁定）、`INCREMENTAL_HANDOFF_02.md`（本轮交接范围与接棒要求）、`SELF_CHECK.md`、`PRODUCT.md`、`FRONTEND_BRIEF.md`。
- Standards 来源：`AGENTS.md`（用户长期要求与角色约定）、`docs/collaboration/COMMIT_CONVENTION.md`、`docs/collaboration/ROLES_AND_WORKFLOW.md`（报告真实性、快照纪律）、`frontend/README.md`。仓库**无** `CODING_STANDARDS.md`／`CONTRIBUTING.md`。
- 两轴按 `code-review` 技能以**两个独立子代理并行**执行，各自只读 diff 与文件，互不共享上下文；本报告聚合其结果，并逐条复核证据后保留或加注。
- 两轴均未运行 lint/tsc/测试（运行结果由同会话的独立测试另行产出，未与审查混淆）。

## Standards

状态：完成。子代理原始结论经本人逐条核对，保留其证据并注明我的复核意见。

| 严重性 | 类型 | 位置 | 标准出处或 smell | 发现与证据 | 我的复核 |
|---|---|---|---|---|---|
| 中 | 明确违规 | `HANDOFF.md:28`、`:95` | ROLES_AND_WORKFLOW「报告真实性」＋快照/哈希纪律 | diff-stat 记 `+22058/−794`，实际 `+22059/−794`；`:95` 写 manifest 应为 `8fddac77…`，实测 candidate-01 为 `47c630fe…`（`8fddac77…` 属已被取代的 `candidate-01-preFrozen1805`） | **采纳**。已独立实测两处哈希，结论成立；`CODEX_REVIEW.md:35`「已校正」表述需收窄 |
| 中 | 判断项 | `AssetLibraryPage.tsx:22` | Duplicated Code / Primitive Obsession | `statusValues` 手写五个字面量，与 `statusNames`、`CatalogFilters['status']` 重复；`:88` 仍以 `Object.entries(statusNames)` 渲染，新增状态要改两处 | **部分采纳，本轮不修**。当前五值有后端 `latest_status` case 与 `contracts/catalog.py` 双重约束，改造成本高于收益；若后续加状态再收拢 |
| 中 | 判断项 | `AssetLibraryPage.tsx:47`、`:64`、`:66` | Duplicated Code | `setOffset(0)` 在 effect、`setStatusFilter`、`clearFilters` 出现三次 | **采纳为判断项，不修**。三处语义不同（响应 URL 变化／主动改筛选／清空），合并会引入依赖顺序隐患 |
| 低 | 判断项 | `QualityPage.tsx:27-29`、`:39` | Duplicated Code / Data Clumps | 三卡 `description` 同一字面量；`:39` 嵌套三元 | **采纳为判断项，不修**。三卡描述本应一致，重复字面量反而便于逐卡改口径 |
| 低 | 判断项 | `scene.ts:339-365`、`:371` | Mysterious Name | `releaseRenderer` 实际还断开 observer、解绑四类监听、清 scene/panels；catch 先 `releaseRenderer()`（置 `renderer=undefined`）再 `showFallback()`，使 `showFallback` 的 `if (renderer)` 仅 contextlost 路径可达 | **采纳为判断项，本轮不修**。已核对 `showFallback` 的 `if (renderer)` 在 contextlost 路径仍有效，不是死分支；命名可在后续整理 |
| 低 | 判断项 | `scene.ts`、`.gitignore` | AGENTS.md 第 5 条（最小实现） | `scene.ts` 由 565 CRLF／0 bare LF 变为 539／41 混行；`.gitignore` 整文件 CRLF→LF（550→547 字节，规范化后内容相同） | **采纳**。已独立按字节复算，数字一致；属噪声 diff |

Standards 轴未发现：类型逃逸、`any`、未处理 Promise、违反已批准组件范围、新增禁用依赖。`recharts` 移除后全仓引用为 0，`package-lock.json` 中 `recharts` 计数 0；`src/components/ui` 实际 21 个文件，与 `activeGeneratedFileCount: 21` 一致。

## Spec

状态：完成。

| 严重性 | 类型 | Spec 原句与位置 | 位置 | 发现与证据 | 我的复核 |
|---|---|---|---|---|---|
| 低 | 部分实现 | SPEC.md:24「列出被隔离版本并可打开详情」；CODEX_REVIEW.md:31「空态改为『当前没有最新版本被隔离』…」 | `QualityPage.tsx:46`（图标 `:4`） | 标题与说明已改写，但空态仍用 `CheckCircle2` 对勾；`lifecycle.spec.ts:383-427` 无空态断言 | **采纳为判断项**。我在测试库清空后实读文案，语义已正确；对勾是否构成暗示属视觉判断，不阻断 |
| 低 | 范围蔓延 | SPEC.md:10「首页以 home-motion-proposal 第二轮为依据」 | `scene.ts:496` | `PCFSoftShadowMap`→`PCFShadowMap` 不在任何裁定项内 | **部分驳回「改变已批准质感」的推断**。实测 `three.module.js:9150-9152` 对该枚举 warn 并强制回落为 `PCFShadowMap`，渲染结果等价；真实问题是**未记录**，非行为变更 |
| 低 | 缺失 | SPEC.md:9「用户已批准正式开发首页与Portal」 | `AGENTS.md:17` | 同批 `README.md:6`、`FEATURE_MAP.md:3`、`FRONTEND_BRIEF.md:27` 已改，AGENTS.md 仍写「具体设计待评价」 | **采纳**。AGENTS.md 是接手第一入口，口径矛盾会误导后续角色 |
| 低 | 缺失 | CODEX_REVIEW.md:30「现明确状态、口径及『份资产』单位」 | `lifecycle.spec.ts:412` | 仅断言「显示前 8 份」，未断言「共 N 份资产」与统计卡单位 | **采纳**。我用 DSH 人工核对已确认口径正确（15/16/5 与 API 一致），但无自动化回归 |

已核对符合（本人独立复验，非仅采信子代理）：空态文案语义、统计卡口径与后端 `latest_status` 五值一致、「份资产」单位渲染、前 8 条与总数分行、`initialSection="quality"` 直达质量页签、CSV `whitespace-pre-wrap`＋`max-h-96 overflow-auto`＋摘要 `font-mono`（均为计算样式实测）、`releaseRenderer` 幂等（`rendererReleased` 守卫）与 catch 即时回滚、`dispose` 双守卫、`statusValues` 白名单与后端状态一致。

## 分轴结论与交接

- **Standards**：6 条（1 条明确违规＝文档哈希/计数不一致，5 条判断项）。本轴最严重：`HANDOFF.md` 的 diff-stat 与 manifest 哈希仍与实测不符，且 `CODEX_REVIEW.md` 声称已校正。
- **Spec**：4 条（均为低）。本轴最严重：`AGENTS.md:17` 与同批其它文档口径矛盾。
- 测试证据引用：本人实际执行前端 15 单元＋lint/类型/构建、后端 128 pytest＋ruff/mypy、浏览器 18/18、DSH 22 场景；证据见 `evidence/codex-incremental-02/manifest.json`（6 份文件，含字节与 SHA-256）。两轴子代理本身**未运行测试**，只做静态审查。
- 需修复项：D-1/D-2 属文档修正，建议在交接文档中处理；D-4 建议补断言。D-3/D-5/D-6 为判断项，可按成本取舍，不阻断。
- 下一角色：GPT 做最终技术复核并逐条裁定；若修正文档产生新候选，须按影响重新核对清单与哈希。未提交、未 push、未部署，未启动 M3.1。
