# M5/candidate-02 增量双轴代码审查报告（DeepSeek / DSH）

2026-11-28。执行者：DSH 原生会话 `session-2c6abcee-305e-417e-9b64-b38941064fe7`，模型 `trae/deepseek-v4.1-flash`（`xhigh`），请求 `63267ae1-218c-5eac-8fdf-787d9d715b25`。

**未提交快照审查**：本轮只审查候选 01 → 候选 02 的增量，未执行三点 diff。候选 01 的 31 项未重审，原审查见 [M5/candidate-01 双轴审查](deepseek-code-review-m5-candidate-01.md)。

## 范围与前置核验

- 分支 / HEAD：`codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（审查期间未变）
- 基线：`.tmp/m5-major-20261128/candidate-01/files`；候选：`.tmp/m5-major-20261128/candidate-02/files`
- 差异命令（退出码 1 = 有差异）：`git diff --no-index .tmp/m5-major-20261128/candidate-01/files .tmp/m5-major-20261128/candidate-02/files`
- diff 证据：`.tmp/m5-c2-review-63267ae1/candidate-01-to-02.diff`（214 行）
- 变化文件：`backend/src/kei/modules/knowledge.py`、`backend/tests/test_knowledge.py`（其余 31 项逐字节一致）

## 依据与执行

- Spec 来源：`docs/development/stages/m5/incremental-handoff-02.md`（本轮修复要求）、`m5/spec.md`、`m5-1/spec.md`、`m5/codex-review-candidate-01-2026-11-28.md`（被指出的两处漏检）
- Standards 来源：`AGENTS.md`、`PRODUCT.md`、`docs/architecture/platform-design.md`、`roles-and-workflow.md`、`documentation-guide.md`，加 Fowler smell baseline
- 子代理：`standards-c02` 与 `spec-c02` 并行、独立执行，互不共享上下文

## Standards

状态：完成。

| 严重性 | 类型 | 位置 | 发现 |
|---|---|---|---|
| 中（判断项） | 注释与实现不一致 | `modules/knowledge.py:396-407` | 注释写 `Resume the scan only against the same index snapshot's ordering.`，但续扫在新的 `with self.sessions()` 中执行，每批各自 REPEATABLE READ，跨批一致性依赖“rebuild 必换 generation（`:289` `uuid4()`）”这一隐式前提。已核实：`DocumentCitation` 只在 `rebuild` 中 `delete` + `insert`（`:223`、`:274`），generation 每次换新，故当前实现正确；但注释表述比实现更强 |
| 低 | possible Duplicated Code | `knowledge.py:313`、`:399-401` | 同一 `execution_options={"isolation_level": "REPEATABLE READ"}` 重复两处 |
| 低 | 冗余映射 | `knowledge.py:322-330`、`:374` | `documents` 完全由 `versions` 派生；`:374` 的 `documents[target]` 依赖 `:338` 的 `in_(list(documents))` 保证，缺显式防御 |
| 低 | 未覆盖分支 | `knowledge.py:405-406` | 新增 409 文案在 `test_knowledge.py` 无引用（grep 全仓仅命中源码） |

工具已强制的（ruff/mypy/oxlint/tsc）本轮复跑通过，不重复报告。

## Spec

状态：完成。

| 严重性 | 类型 | Spec 原句 | 位置 | 发现 |
|---|---|---|---|---|
| 高（判断项） | 部分实现 | `incremental-handoff-02.md:5`「按每个资产仍可交付的最新已索引版本选择」 | `knowledge.py:373-390` | 实现为“先取该资产最新**可用**版本，再要求命中目标 `current.target == target`”，不等即跳过。故最新可用版为 v2 时，只存在于 v1 的命中被丢弃。复核指出的“新版字节缺失”场景已修复（实测通过）；“新版未索引／未发布、旧版仍可交付”变体仍返回空 |
| 中 | 回退深度 | `incremental-handoff-02.md:5` | `knowledge.py:376-383` | `next(...)` 只取第一个通过 `_current` 的版本；同资产存在多个更旧可交付版本时不再继续回退 |
| 低 | 未实测分支 | `incremental-handoff-02.md:5`「分页扫描期间如索引已切换，返回可重试的 409」 | `knowledge.py:394-407` | 分支已实现，但两个新用例命中数均小于 `batch_size=32`，`:394` 恒真，从未执行 |
| 低 | 界面要求 | `m5-1/spec.md:12` 读取失败重试 | `frontend/src/features/knowledge/KnowledgePage.tsx` | 复用通用 `ReadError`，标题“操作未完成”，未体现“可重试”语义 |

未发现交接外的额外行为：差异严格限于两文件，与复核第 21 行“只修复文档检索选版和结果限量”一致。固定引用仍精确绑定原版本与摘要（`:412` 起），撤回后 409，实测确认。

## 分轴结论与交接

- **Standards**：4 项（1 中 / 3 低），无硬性违规。最严重者为注释声称单快照而实现为逐批新事务（当前行为正确，表述过强）。
- **Spec**：4 项（1 高 / 1 中 / 2 低）。最严重者为“最新已索引版本”的语义窄于交接原文，剩余影响限于“新版未索引/未发布”变体。
- 两轴均未发现候选 01 已修复的两处漏检回归；两处修复本身经实测通过。
- 测试证据：同目录 `deepseek-incremental-test-report-m5-candidate-02.md`（定向 8 passed、全量 594 passed、复现对照 `lookup-repro.json`、DSH 浏览器实测）。
- 未覆盖：分页中途索引切换 409 未实测；“新版未索引/未发布 + 旧版可交付”未构造；仅覆盖文本资产（PDF 派生走同一路径但无新增用例）。
- 下一角色：GPT 技术复核，重点裁定 Spec 轴“高”项与 409 分支未覆盖是否接受。复审固定范围为上述两快照与 `10661948…95b2` 清单。
