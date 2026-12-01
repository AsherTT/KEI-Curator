# M5 整阶段双轴代码审查报告（DeepSeek / DSH）

2026-11-28。执行者：DSH 原生会话 `session-2c6abcee-305e-417e-9b64-b38941064fe7`，模型 `trae/deepseek-v4.1-flash`（推理强度 `xhigh`），请求 `c4dcac98-b381-5f35-8308-2140f4d348a9`。审查角色为独立验收方，未参与 M5 开发。

依据 [.agents/skills/code-review/SKILL.md](../../../.agents/skills/code-review/SKILL.md) 与[未提交代码验收规则](../../../collaboration/roles-and-workflow.md#未提交代码验收)。**本报告为未提交快照审查**，未执行三点 diff。

## 范围与前置核验

- 任务／分支／工作目录：M5 整阶段验收；`codex/m3-processing`；`E:\Codex存储\KEICurator`
- headSHA：`1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（审查期间未变化）
- 基线快照：`.tmp/m5-major-20261128/candidate-01/before`
- 候选快照：`.tmp/m5-major-20261128/candidate-01/files`
- 清单：`.tmp/m5-major-20261128/candidate-01/implementation-manifest.json`，SHA-256 `679e7f2e14379108c69748754a418e4f1ea1e2d00075b11c9d9023d1eca8b69f`，33 项，审查前后复算一致
- 实际 diff 命令（退出码 1 = 有差异，不是失败）：
  `git diff --no-index .tmp/m5-major-20261128/candidate-01/before .tmp/m5-major-20261128/candidate-01/files`
- diff 证据：`.tmp/m5-stage-review-c4dcac98/before-after.diff`（312,397 B，8,895 行，33 files changed, +7153/−756）
- 与开发者归档的 `m5-before-after.patch` 内容等价，仅路径前缀不同（`files/` vs 完整相对路径）

## 依据与执行

- Spec 来源：`docs/development/stages/m5/spec.md`（整阶段）+ `m5-1`/`m5-2`/`m5-3` 三份子阶段 spec + `m5/handoff.md`
- Standards 来源：`AGENTS.md`、`PRODUCT.md`、`docs/architecture/platform-design.md`、`docs/collaboration/roles-and-workflow.md`、`documentation-guide.md`、`docs/design/frontend-brief.md`、`docs/decisions/0001-harness-and-platform-boundaries.md`，以及 Fowler 固定 smell baseline
- Standards 子代理：`standards-review`（独立子代理，完整 diff 命令、文件清单与 baseline 全文已提供）
- Spec 子代理：`spec-review`（独立子代理，diff 命令、四份 spec 已提供）
- 两轴按技能并行、独立执行，互不污染上下文

## Standards

状态：完成。

| 严重性 | 类型 | 文件与行号 | 标准出处／smell | 发现、影响与证据 |
|---|---|---|---|---|
| 中（判断项，需复核） | 判断项 | `backend/src/kei/processing/knowledge.py:94-100`、`backend/src/kei/modules/dataset_query.py:69-73` | `docs/research/annotation-runtime-2026-11-13.md:56`「枚举成员并检查压缩/展开字节…逐成员受限读取」 | 读取派生包成员时未做展开字节预算；`processing/table_query.py:107-109` 有 `TABLE_OUTPUT_LIMIT` 检查，同一约定两种写法。已核实：三处确为不同写法。影响限于读取本系统自己生成并已校验的派生包，非外部不可信输入；仍建议统一 |
| 低（判断项） | 判断项 | `backend/src/kei/api/knowledge.py:23-25` | `api/releases.py:27` 等写端点统一使用幂等键 | `POST /knowledge/index/rebuild` 无幂等键。已核实：catalog/processing/releases/subscriptions 有，本端点没有。重建本身由 advisory lock + 事务保证可重入，风险低 |
| 低（判断项） | possible Duplicated Code | `modules/table_query.py:71-78` / `modules/dataset_query.py:170-177`；`readOptions` 三份；`404\|409` 判断三份 | Fowler ch.3 | 已核实 `_current` 两处逐字重复、前端三处 `readOptions`/`noAccess` 同类。属可接受的小规模重复 |
| 低（判断项） | possible Middle Man / Primitive Obsession | `modules/knowledge.py:78-85`、`table_query.py:31-38`、`dataset_query.py:55-62` | Fowler ch.3 | `published_data` 用 `kind`+`media_types`+`processor` 三个原始参数区分业务；两处调用是薄包装。可读性尚可 |
| 低（判断项） | possible Mysterious Name | `processing/knowledge.py:20` | Fowler ch.3 | `NO_NUL = re.compile(r"[^\x00]+")` 实为“非 NUL 片段”，命名可更准确 |
| 低（判断项） | 契约声明不一致 | `api/dataset_query.py:41-58` | — | 同时声明 `response_class=Response` 与 `response_model=DatasetManifest`；实际返回 `Response`。已核实：OpenAPI 中该端点被描述为 JSON 清单，与实际行为一致，属声明冗余而非行为错误 |
| 提示 | 文档约定 | 33 个变更文件 | `documentation-guide.md:27` | 快照内不含阶段文档更新；阶段文档在快照外单独维护，不构成缺陷 |

工具已强制的（ruff / mypy / oxlint / tsc）未重复报告，本轮均已复跑通过。

## Spec

状态：完成。

| 严重性 | 类型 | Spec 原句与位置 | 文件与行号 | 发现、影响与证据 |
|---|---|---|---|---|
| 中（部分实现） | 部分实现 | `m5-1/spec.md:11`「搜索先过滤不可访问资产，再返回命中与原文」 | `backend/src/kei/modules/knowledge.py:312-379` | 实际顺序为：先按 `published_data(indexed=True)`（已含 `Source.approved_for_use` 与许可非空过滤，见 `:94-98`）取可访问文档集合，再在该集合内检索并 `.limit(limit)`，最后逐条 `_current()` 复核字节与状态（`:370-378`）。因此不可访问资产不会进入候选，不产生“有效命中被挤出”；但二次复核仍可能剔除已失效条目，导致返回条数少于 `limit`。判断：与 Spec 意图一致，措辞可更明确；无功能性缺陷 |
| 低（判断项） | 判断项 | `m5-2/spec.md:7`「发现每项资产当前仍可交付的最新已发布版」 | `backend/src/kei/modules/table_query.py:84-96` | 同资产同版本号下若同时存在 CSV 原件与 XLSX 派生，排序键 `(version.number, published_at, target)` 的最后一项是 UUID，选择结果不稳定。实际样本中二者版本号不同，未触发；属潜在边界 |
| 低（判断项） | 判断项 | `m5-1/spec.md:8`「整批索引只在校验完成后切换」 | `backend/src/kei/modules/knowledge.py:276-278` | 构建中若某文档已不可发布则 `continue` 跳过，已插入该文档的分片行保留在新索引；读取路径会再次 `_current()` 剔除，故不会返回失效引用，但索引内会留冗余行。事务整体提交，未切换旧索引 |
| 低（判断项） | 判断项 | `m5-1/spec.md:8`「索引状态包含构建时间、版本和缺定位数量」 | `backend/src/kei/contracts/knowledge.py:21-28` | `IndexRead`（搜索响应用）只有 generation/indexer_version/built_at；`unlocated_documents` 仅在 `IndexBuild`（重建响应）中。已核实。搜索侧不展示缺定位数量，与 Spec 字面略有差距 |
| 低（范围蔓延，已批准） | 范围蔓延 | `m5/spec.md:7-10` | `frontend/src/features/portal/portal.css:89` | 320 px 页头标题收缩改动不在三条交付链路内，但属于 M5.2 candidate-02 经独立验收与复核批准的修复，非本轮新增 |
| 提示（可辩护） | 实现方式 | `m5-3/spec.md:8`「预览和下载只从该发布绑定的原件包读取…再核对发布及许可」 | `backend/src/kei/modules/dataset_query.py:262-293` | 先 `_current(target)` 取当前发布并校验字节与摘要（`:269-291`），再 `_current(target, input_sha256)` 复核发布未变（`:292`，丢弃返回值仅作断言）。顺序为先核对后返回，符合 Spec；第二次调用未使用返回值属风格问题 |

明确未引入（已核实）：YOLO 查询、重新划分、重写标注、训练包重打包、容量承诺均未出现于差异中，符合 `m5/spec.md:12` 与 `m5-3/spec.md:8`。固定交付的版本+范围绑定、摘要校验（`table_query.py:143-151`、`dataset_query.py:226-235`）、撤回与许可门禁（`published_data`、`releases.download`）实现完整。

## 分轴结论与交接

- **Standards**：发现 7 项（1 中 / 5 低 / 1 提示），无硬性阻断问题。最严重者为派生包成员读取缺少统一的展开字节预算（与表格侧写法不一致）。
- **Spec**：发现 6 项（1 中 / 4 低 / 1 提示），无缺失功能。最严重者为搜索在二次复核后可能返回少于 `limit` 的条目（与 Spec 意图一致，属措辞/边界）。
- 两轴均未发现阻断 M5 阶段验收的缺陷；上述判断项建议由 GPT 复核后决定是否作为后续改进项登记，而非本轮返工。
- 测试证据引用：本轮全量后端 592 passed、前端 15 单测、ruff/mypy/oxlint/tsc/vite build、OpenAPI 44 paths/80 schemas 一致，以及 DSH 浏览器实测（见同目录 `deepseek-test-report-m5-candidate-01.md`）。
- 未覆盖：真实并发下的索引互斥与失败回滚、PDF 逐字符 bbox 与 Docling 原始产物逐项对齐（本轮抽查 5 条命中全部满足）、Firefox/Safari 与真实物理设备。
- 下一角色：GPT 技术复核；复审固定范围仍为上述两个快照与 `679e7f2e…b69f` 清单。
