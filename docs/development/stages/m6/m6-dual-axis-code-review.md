# M6 大阶段 Standards / Spec 双轴代码审查（`M6/candidate-01`）

2026-12-02。审查对象为 `M6/candidate-01` 冻结清单的 38 个文件（SHA-256 `172d2dd70489dc3367e251dd1067d5a873393204f6da54080dbc434bfef368f6`），覆盖 M6.1 Curator 模块（已提交基线 `b59ebaa`）与 M6.2 全部工作区未提交改动。执行者为 **DeepSeek（`dsh`，READ-ONLY）**，本报告是唯一写入仓库的双轴审查文件。

固定点与 diff 采集方式：

- `git rev-parse b59ebaa` = `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`；`git log b59ebaa..HEAD --oneline` 为空（M6.2 全部改动尚未提交，故 diff 为工作区对基线）。
- `git diff b59ebaa -- backend/src`（1,651 行）、`git diff b59ebaa -- frontend/src`（58,499 字节）、`git diff b59ebaa -- frontend/openapi.json frontend/src/api/generated/schema.ts`（33,094 字节），另加 4 个未跟踪文件：`backend/migrations/versions/0010_curator_acquisition.py`、`backend/src/kei/modules/curator_acquisition.py`、`backend/src/kei/modules/curator_investigation.py`、`backend/tests/test_curator_acquisition.py`，以及 5 个未跟踪前端文件（`CuratorSummaryRail.tsx`、`InvestigationCards.tsx`、`curator-labels.ts`、`curator-session-guard.ts`、`curator-delivery.test.ts`）。
- 差异统计：23 个已跟踪文件 +2,784 / −243 行，另 9 个产品文件新增。

Standards 来源（第 3 步清单）：`AGENTS.md`、`PRODUCT.md`、`docs/decisions/0001-harness-and-platform-boundaries.md`、`.agents/skills/shadcn/SKILL.md`、`docs/collaboration/documentation-guide.md`、`docs/collaboration/roles-and-workflow.md`（只读引用），以及 `SKILL.md` 规定的 12 项 Fowler smell baseline。仓库内不存在 `CODING_STANDARDS.md` / `CONTRIBUTING.md`。

Spec 来源：`docs/development/stages/m6/spec.md`、`m6-1-spec.md`、`m6-2-spec.md`（引用行号以这三个文件为准）。

两个轴线独立成节、独立编号、互不合并；文末按 `SKILL.md` 第 5 步给出单行汇总。

---

## Standards

### (a) 违反仓库已记录标准的项

**S-1（硬违规，判断依据明确）— 前端表格未复用 shadcn `Table`，改用原生 `<table>`。**

- 位置：`frontend/src/features/curator/EvidenceCard.tsx:8-21`（`TablePreview` 手写 `<div className="overflow-x-auto rounded-md border">` + `<table>/<thead>/<tbody>`）。
- 规则：`.agents/skills/shadcn/SKILL.md` §"Use Components, Not Custom Markup"：「**Use existing components before custom markup.** Check if a component exists before writing a styled `div`.」项目内 `frontend/src/components/ui/table.tsx` 已提供 `Table`（自带 `relative w-full overflow-x-auto` 容器与 `caption-bottom text-sm`），并且 `AssetDetail.tsx`、`AssetTable.tsx`、`KnowledgeTables.tsx`、`SubscriptionWorkspace.tsx`、`PublicationHistory.tsx`、`EvidenceCanvas.tsx` 六个既有页面均复用该组件。
- 影响：同一「固定查询页」的横向滚动、边框、字号语义在本页与其他六处不一致；`role="region"` 与 `tabIndex` 也需自行补齐（组件已内建容器）。

**S-2（硬违规，判断依据明确）— 文档索引未登记本轮新增的阶段文件。**

- 位置：`docs/development/stages/README.md:351-359` 只登记到 `m6-2-final-review.md`；本轮新增的 `m6-major-handoff.md` 与即将产出的两份大阶段报告未列入。
- 规则：`docs/collaboration/documentation-guide.md:27`「阶段总索引列出实际存在的全部记录」「新增文件在所属索引登记，不提前建立没有记录的阶段目录」。
- 备注：`m6-2-*.md` 系列（spec/handoff 02–05/independent-test-report 02–05/final-review）已在同一次改动中登记，说明维护者知道该规则；`m6-major-handoff.md` 与本次两份报告漏登，属执行遗漏而非规则误解。

**S-3（观察项，经核查不成立为违规）— `?? .codex/` 是既有本机工具配置，不属于本轮改动。**

- 位置：`git status --porcelain` 第 1 项 `?? .codex/`，实际内容仅 `.codex/config.toml`（52 字节，mtime `2026-11-14 06:09`）。
- 核查结论：该文件早于 M6 全部改动（M6.2 起于 2026-12-01），不在 `M6/candidate-01` 的 38 文件清单内，`AGENTS.md`「保留既有改动」正要求**不**动它。因此**不构成违规**，仅提示：`.gitignore` 未覆盖 `.codex/`（现有条目为 `/.agents/skills/`、`/.huashu-design/`、`/.impeccable/`、`/.tmp/` 等），若后续按授权提交，需确保 `git add` 使用显式路径而非 `-A`。

**S-4（硬违规，判断依据明确）— 新增模块以 `assert` 承担运行时前置条件校验。**

- 位置：`backend/src/kei/modules/curator_acquisition.py:132`（`assert target is not None and origin is not None`）、`:218`（`assert target is not None and source_id is not None`）；`backend/src/kei/modules/curator_tasks.py:180`（`assert task_id is not None`）、`:334`（`assert request.requirements is not None`）。
- 规则：`PRODUCT.md:31`「解析/获取成功不代表语义已核实或自动发布」与 `AGENTS.md` 第 4 条「使用最小、直接的实现」共同要求失败可见；`assert` 在 `python -O` 下被剥离，且抛出的是 `AssertionError`（`bootstrap.py:174` 的兜底处理器返回纯文本 500），前端拿到的是 `errorMessage()` 的通用文案而非可诊断原因。仓库既有同型写法（`acquisition.py:188,406,486,614,619,628,677`、`subscriptions.py:766`、`roboflow.py:428`、`scheduler.py:229`）证明这不是全仓禁止的写法，因此本条判为**硬违规但低严重度**：新增的 4 处都在「已在同一事务内校验过的内部不变量」上，实际触发概率低。
- 修复方向：`raise CuratorError(409, "…") from None` 或 `SubscriptionError`，与同文件其他分支保持一致。

**S-5（判断项，规则本身留给实现判断）— `AcquisitionProgress` 暴露 5 个前端从不读取的内部关联 ID。**

- 位置：`backend/src/kei/contracts/curator.py`（`AcquisitionProgress` 的 `check_attempt_id` / `processing_run_id` / `processing_attempt_id` / `review_id` / `derived_release_id` / `publication_event_id`）；实测 `frontend/src` 对这 6 个字段的引用次数均为 **0**（`asset_version_id` 5 次、`schedule` 25 次、`usage_notes` 3 次）。
- 规则：`AGENTS.md` 第 4 条「只添加当前需求所需能力」。
- 判断：这些 ID 是双入口（业务 Agent）与排障所需的审计锚点，`m6-2-spec.md:22` 也要求「实时聚合关联的 … 状态」，因此不构成违规；但若前端确实不需要，可在 OpenAPI 层用 `exclude` 或拆分子模型收窄，避免把内部台账 ID 固化进对外契约。

### (b) Baseline code smells（一律为判断项）

**B-1 Possible Duplicated Code —「可注入 session 的双写模式」在 5 处重复。**

- 位置：`modules/subscriptions.py:374-378`、`:532-536`；`modules/catalog.py:63-67`、`:92-96`；`modules/acquisition.py:424-428`。五处均为同一形状：

  ```python
  with (
      self.sessions.begin()
      if session is None
      else nullcontext(session) as session
  ):
  ```

- 修法：抽一个 `@contextmanager def _unit(self, session): ...`（或模块级 `unit_of_work(sessions, session)`），五处改为 `with self._unit(session):`。本轮为了「不改变既有 M1/M4 调用方」而复制粘贴，可理解，但形状已稳定，值得收拢。

**B-2 Possible Long Function / Divergent Change — `CuratorInvestigation.investigate` 198 行承担 5 类职责。**

- 位置：`modules/curator_investigation.py:342-539`（198 行）。内部依次完成：关键词匹配官方目录（`353-360`）、正则抽取 HF/RF 链接（`361-365`）、登记来源绑定（`366-438`）、逐个候选补齐元数据（`439-476`）、去重排序与提案摘要（`506-538`）。
- 判断：这是本轮最长的函数，超过 `curator_tasks._execute`（110 行）与 `curator_acquisition.admit`（83 行）。五段之间的数据流是单向的（每段只吃上一段的产物），适合拆成 `_official_candidates` / `_hf_candidates` / `_rf_candidates` / `_registered_candidates` / `_rank` 五个私有方法，`investigate` 只留编排。当前形态可读性尚可（段落有注释级空行分隔），但新增第 5 类连接器时会明显恶化。

**B-3 Possible Primitive Obsession — 阶段字符串在 4 个文件里各写一份。**

- 位置：后端 `contracts/curator.py:68-81`（`AcquisitionPhase` Literal 12 值）；前端 `features/curator/curator-labels.ts:32-45`（`acquisitionPhaseLabels` 12 键）、`:65-85`（`ACTIVE_ACQUISITION_PHASES` / `CANCELLABLE_ACQUISITION_PHASES` / `TERMINAL_ERROR_PHASES` 三个 Set）、`:87-108`（`acquisitionStageIndex` 12 分支 switch）。
- 判断：前端这三组集合是从同一枚举派生的**策略视图**，不是重复定义；`Record<AcquisitionPhase, string>` 让漏项在 `tsc` 阶段报错，`acquisitionStageIndex` 的 switch 也有穷尽性保护（`tsc --noEmit` 通过即证明 12 个分支全覆盖）。因此**不构成缺陷**，仅提示：若阶段继续增长，可改为「一个 `PHASE_META` 表 + 三个派生 `Set`」，把 12 值 × 4 处的维护点收敛到 1 处。

**B-4 Possible Feature Envy — `curator_tasks._present` 直接读取 `AcquisitionLink` 的 8 个字段做展示判定。**

- 位置：`modules/curator_tasks.py:405-494`。`_present` 既判断 `link.check_id` 是否存在、又调 `_resolve_acquisition`、又决定 `task.status` / `task.evidence_url`。
- 判断：展示层依赖 acquisition 模块的内部状态机字段，属于「method 访问另一个 object 的 data 多于自己的 data」的典型形状。可考虑让 `acquisition_progress()` 直接返回 `(progress, result, deliverable_url)`，把「什么时候算可交付」的判断收回 acquisition 模块。当前实现通过 `_resolve_acquisition` 已部分收敛，风险可控，列为观察项。

**B-5 Possible Speculative Generality — `_progress()` 的 `blocked` 参数把 `status_detail` 同时写进 `blocked_reason`。**

- 位置：`modules/curator_acquisition.py:102-116`。

  ```python
  "blocked_reason": detail if blocked else None,
  ```
- 判断：该辅助函数在 `_progress` 的 11 处调用中，有 6 处传 `blocked=True`，因此 `status_detail` 与 `blocked_reason` 承载同一句文案。前端 `InvestigationCards.tsx:429`（`CardDescription`）与 `:453-458`（阻断 `Alert`）会**同时**渲染这两个字段，阻断态在卡片内即出现两遍相同句子；`CuratorSummaryRail.tsx:67` 再渲染一次 `status_detail`。`shots/03` 可佐证同类重复：「原件已取回并隔离，须经加工质检与人工核对后发布派生版本。」同时出现于卡描述与右侧摘要栏（该帧为 `blocked_reason=null` 的 `pending_quality_review` 态，尚未叠加 Alert）。不是错误，但信息密度被稀释；建议阻断态只保留一处措辞，另一处改为简短状态名。

**B-6 Possible Mysterious Name — `_NO_OBSERVATION` 与 `bridge_ready` / `enqueue_discovered` 的命名层次不一致。**

- 位置：`modules/curator_acquisition.py:44`（`_NO_OBSERVATION`）、`:494`（`bridge_ready`）、`:534`（`enqueue_discovered`）。
- 判断：`bridge_*` 是本轮新造的领域词，代码中没有任何注释解释「bridge」指什么（实际含义是「Curator 授权 → M4 获取任务」之间的桥接）。`_NO_OBSERVATION` 的文案「检查未返回唯一且符合本提案的固定快照。」反而比函数名更清楚。建议改名 `curator_links_ready` / `enqueue_curator_fetch`，或在模块 docstring 里补一句「bridge = Curator 授权到 M4 台账的衔接」。

**B-7 Possible Message Chains（已规避，仅记录）— 证据字段访问链较长但每层都是数据类。**

- 位置：`frontend/src/features/curator/EvidenceCard.tsx:25-30`：`evidence.result.table.original_quality.scope` 等三目链。
- 判断：这些是 pydantic 生成的纯数据模型，没有行为可藏，不满足 Fowler 原意（「caller 不该依赖的长链式导航」针对的是有行为的对象）。**不列为 smell**，仅说明审查时已评估并排除。

**B-8 Possible Middle Man（已规避，仅记录）— `CuratorAcquisition` 持有 `catalog` / `subscriptions` 两个引用。**

- 位置：`modules/curator_acquisition.py:119-122`。
- 判断：该类不只是转发，`admit` / `acquire` 各自做了许可比对、幂等键派生、`require_source` 二次校验与阶段推进，委托比例远低于「基本只是在继续委托」的门槛。**不列为 smell**。

### Standards 小结

硬违规 3 项（S-1 表格未复用组件、S-2 索引漏登、S-4 assert 前置校验），判断项 1 项（S-5），baseline smell 6 项（B-1、B-2、B-3、B-4、B-5、B-6，其中 B-3/B-4 为观察级）；S-3 经核查为既有本机配置、不成立为违规，B-7/B-8 评估后排除，均按原样保留记录。已按 `SKILL.md` 要求跳过 `ruff check` / `ruff format` / `mypy` / `oxlint` / `tsc` 强制覆盖的纯格式与语法项（本轮这四项实测均 exit 0）。

---

## Spec

### (a) 规格要求但缺失或部分实现的能力

**SP-1（部分实现）— M6.2 规格只要求「至少一条」真实外部来源，本轮实测恰好只覆盖两类中的一类。**

- 规格原文：`m6-2-spec.md:46`「`acquisition_lifecycle` | 真实走通至少一条受控外部来源的**发现 → 准入 → 受控获取 → 质量发布 → 固定证据交付**全链路（含未发布/质检失败/撤权/撤回时的阻断原因，绝不提前交付）」。
- 实测：GOV.UK 官方 HTTP 全链路（`5c744597`）走到 `pending_quality_review`，原件 634,622 B XLSX 因非 UTF-8 被 M1 基础检查隔离（`quality.passed=false`、`status=quarantined`），需要 `xlsx-semantic` 加工 + 人工核对 + 派生发布才能交付；本轮隔离环境未安装该运行时（`openpyxl` 缺失、`processing.tables.identity()` 无固定 manifest），因此该链路**止步于质量门禁**，阻断原因与「绝不提前交付」均已验证（`evidence_url=null`、未固定 URL 下载 409）。
- 真正走到 `published_deliverable` 的是 Hugging Face `scikit-learn/iris` CSV（`2c0a12fe`）：5107 B、UTF-8、150 数据行、`quality.passed=true`，发布后 `evidence_url` 带 `?sha256=9034f01d…`，URL / 响应头 / 计算值三值一致，未固定 URL 返回 409。
- 判断：规格的「至少一条」由 HF 满足，**不构成缺失**。但 `m6-2-final-review.md:43` 把「Hugging Face 真实远端」列为 `not run` 边界，本轮实测证明该边界已被跨越（真实 `huggingface.co/api/datasets/...` 元数据 + 真实文件下载 + 真实发布），属于**残余边界比交接声明更窄**的好消息；相应地，「GOV.UK 全链路到派生交付」在本轮仍是 `not run`，理由是本机无 `xlsx-semantic` 运行时，属环境限制而非代码缺陷。

**SP-2（缺失，需如实单列）— Roboflow 现场凭据实测仍未执行。**

- 规格原文：`m6-2-spec.md:14` 要求调查范围包含「**Roboflow Universe**（已配置凭据时的只读项目/版本元数据检查，保留"上游加工快照"说明）」；`:49` 的 `regression_ui` 与 `:44-48` 的双入口矩阵要求实测。
- 现状：本机未配置 `KEI_ROBOFLOW_API_KEY`（`E:\Codex存储\KEICurator-data\config\backend.env` 仅含 `KEI_DATABASE_URL` / `KEI_TEST_DATABASE_URL` / `KEI_STORAGE_ROOT`），`Settings.roboflow_api_key` 为 `None`，`CuratorInvestigation.roboflow_key` 亦为 `None`。
- 代码层覆盖：`curator_investigation.py:445` 的 `if need.kind == "dataset" and self.roboflow_key` 分支在无凭据时**不进入**，改为追加一条 `candidate_id="roboflow-project-needed"` 的占位候选（`461-476`），`blocking_reasons=["请提供匹配的 Roboflow Universe 项目地址。"]`。该降级路径由 `test_roboflow_metadata_candidate_pins_version_and_blocks_restricted_license`（`test_curator_acquisition.py:541-617`）用 monkeypatch 的 `roboflow._api` 固定响应覆盖，验证了「`All rights reserved` → `license_status="blocked"`」「`admit` 换许可 → 409 零写入」「`rf-version-1` 固定进 `acquisition_tasks.revision`」三条断言。
- 判断：**规格未完成项**，与前四轮交接口径一致。本轮无新增证据，也无回归。

**SP-3（部分实现）— `m6-1-spec.md:13` 的 `entrypoints` 要求「Portal 与一个真实父 Agent 的 function calling 入口分别实测」，本轮只做了 HTTP 层等价性验证。**

- 规格原文：`m6-1-spec.md:13`「`entrypoints` | Portal 与一个真实父 Agent 的 function calling 入口分别实测等价请求、续答和固定证据。」`m6-2-spec.md:48` 进一步要求「记录两层模型总调用次数、耗时与 token/费用字段，并与直接 M5 查询对照」。
- 实测：本轮 Portal 侧走完整 UI（`bcdp_script` 驱动真实按钮），业务 Agent 侧用 `Authorization: Bearer` 直接打同一组 HTTP 端点，验证了 `admit_data_source` / `submit_data_acquisition` 的权限矩阵（`allow_admit=true, allow_acquire=false` 的调用方 `admit` 200 / `acquire` 403）与幂等重放。**未**启动真实 LLM 父 Agent，因此没有「两层模型调用次数 / 耗时 / token」的实测数字。
- 判断：规格的「真实父 Agent」指带 LLM 决策的宿主，本轮用确定性规划器 + HTTP 直调只证明了**契约层**等价，不能替代该矩阵项。既有证据（`m6-2-final-review.md:32`：Qwen3-4B 父 Agent 9 次父模型 + 1 次规划器、33,618.38 ms、CNY 0）来自 candidate-05 轮次，本轮**未复跑**。如实记为 `not run（沿用 candidate-05 证据）`。

**SP-4（缺失）— `m6-1-spec.md:14` 的 `regression` 要求「记录真实模型调用、耗时和可取得的费用字段」，本轮规划器为确定性桩。**

- 实测：`logs/planner-stub.log` 记录了每次 `message` 与产出的 `plan`，但桩返回的 `usage` 是硬编码 `{"prompt_tokens": 12, "completion_tokens": 8}`，`ModelUsage` 因此不具备计量意义。
- 判断：这是验收方法的环境选择（避免引入真实模型费用与不确定性），不是产品缺陷；但报告必须明确「本轮 `usage` 字段不可用于费用结论」。

### (b) 超出规格要求的范围蔓延

**SC-1 `investigate` 内嵌的「上一轮候选回填 hints」逻辑（`curator_tasks.py:276-302`）规格未要求。**

- 规格原文：`m6-2-spec.md:15` 只要求返回 `InvestigationResult` 与 `proposal_sha256`；`m6-2-spec.md:19-20` 只要求 `admit` / `acquire` 的幂等与授权。
- 实现：当 `need.query` 与 `need.kind` 未变时，把上一轮 `investigation.candidates` 里的 HF / RF 目标**拼回 hints 字符串**再重新调查（`f"{candidate.origin_url}/blob/{target.revision}/{target.path}"`），以便第二轮继续看到同一候选。
- 判断：这是为了让「用户补充月份后仍能看到原候选」的体验成立，属于合理的**体验补齐**，但它把「候选延续」实现成了「字符串拼接再解析」的往返（`_HF_LINK` 正则重新抽取），而非直接复用 `InvestigationCandidate`。可读性与健壮性都弱于直接传结构。列为范围蔓延（轻微），建议改为把 `previous.candidates` 直接并入候选池。

**SC-2 前端 `RouteErrorBoundary` 的「返回工作台」按钮带一段状态自愈逻辑（`App.tsx:71-73`）。**

- 规格原文：`m6-2-spec.md:28` 只要求「在 `App.tsx` 增加轻量 `ErrorBoundary`」。
- 实现：`onClick={() => { if (this.props.resetKey === '/portal') this.setState({ hasError: false }) }}`——当当前路由已是 `/portal` 时，点击「返回工作台」不清除错误态就无法离开，故手工补一次 `setState`。
- 判断：这是对「同一路由内点击链接不触发 `componentDidUpdate`」的必要修补，不是无谓扩张；但把它写在 `onClick` 里让「错误边界」承担了导航职责。更干净的做法是让 `RoutedErrorBoundary` 的 `resetKey` 在点击时显式递增一个计数器。列为轻微范围蔓延。

**SC-3 `CuratorSummaryRail` 的桌面/窄屏双渲染（`CuratorSummaryRail.tsx:92-136`）比规格描述更完整。**

- 规格原文：`m6-2-spec.md:28`「桌面双栏（对话区 + 右侧"当前需求 / 获取任务"摘要栏，窄屏自动收纳）」。
- 实现：`<details>`（`lg:hidden`）+ `<aside>`（`hidden lg:flex`）两份 DOM 同时存在，靠 CSS 切换，而非条件渲染。
- 判断：满足规格且实测折叠/展开正常（46 px ↔ 233 px，`overflow_x=0`）。副作用是同一份数据被渲染两次（`aria-label` 重复），对屏幕阅读器是噪声；不算蔓延，算实现选择。

### (c) 看似已实现但实现存在逻辑偏差之处

**SPX-1 `license_status` 的「verified」判定过宽，任何未列入黑/灰名单的字符串都被当成已核实许可。**

- 规格原文：`m6-2-spec.md:44` 要求候选对比包含「许可及验证状态」；`:45` 要求「准入后若撤销许可，`acquire` 返回 `409` 零写入」；`m6-2-spec.md:14` 要求「逐数据集保存许可及用途约束，未知许可先保持候选状态」（ADR `0001:97`）。
- 实现：`curator_investigation.py:70-74`

  ```python
  def license_status(value):
      normalized = re.sub(r"[\s_]+", "-", (value or "").strip().casefold()).rstrip(".")
      if normalized in _RESTRICTED: return "blocked"
      return "unverified" if normalized in _UNVERIFIED else "verified"
  ```

  `_UNVERIFIED` 只有 8 个词（`""`、`unknown`、`unspecified`、`other`、`none`、`待核实`、`未知`），`_RESTRICTED` 只有 9 个词。实测：`"foo"` → `verified`，`"TBD"` → `verified`，`"内部授权 - 仅限内部分析"` → `verified`。
- 影响链：`curator_acquisition.py:134` 的 `admit` 门禁是 `if license_status(license_name) != "verified"`——即**只要用户输入的许可名不是那 17 个黑/灰名单词之一，就通过门禁**。规格要求的是「许可验证状态」，实现给出的是「许可名不在黑名单」。对本轮实测的两条链路（`Open Government Licence v3.0`、`cc0-1.0`）结论正确，但对任意占位串（`TBD`、`foo`）会错误地标记为已核实并允许准入。
- 判断：这是**逻辑偏差而非崩溃型缺陷**。缓解因素有二：(1) `m6-2-spec.md:19` 的准入动作本身就是「人工确认」语义，用户必须手填许可名；(2) 官方 HTTP 与 HF 两条路径的上游许可来自平台固定目录或 HF `cardData.license`，不是自由文本。但 `registered` 候选与 Roboflow 的 `project.license` 是自由文本，落在该函数的宽判定上。建议把默认值反转为 `unverified`，仅对已知 SPDX 标识与已知公开许可白名单返回 `verified`。

**SPX-2 新轮次会静默清空 `acquisition` 台账关联，规格未规定该行为。**

- 规格原文：`m6-2-spec.md:47` 的 `idempotency_recovery`「后端重启后通过 `get_data_task` 完整恢复任务、轮次历史与获取进度且不重复建单」。
- 实现：`curator_tasks.py:205` 在每次新消息轮次里执行 `row.acquisition = None`。
- 代码路径影响（本轮未对该场景发起真实追问，属静态判定）：任务 `5c744597`（GOV.UK，`pending_quality_review`）若再发一条消息，`_begin` 会把 `row.acquisition` 置空，`_present` 因 `link is None` 回落到「`awaiting_admission`」，进度卡从「原件已取回，待质量核对发布」退回「待确认来源准入」；已创建的 `Subscription` / `SubscriptionCheck` / `AcquisitionTask` 仍在台账里，只是 Curator 侧不再关联展示。
- 判断：与规格「完整恢复获取进度」的措辞存在张力。可以论证「新轮次 = 新需求，旧进度不再适用」是合理设计（`m6-2-spec.md:19` 的 `admit` 要求 `proposal_sha256` 绑定当前提案，旧提案本就失效），但**规格与测试都没有显式声明**这一点；`test_curator_acquisition.py:182-186` 只断言了新提案的 `proposal_sha256` 变化与旧 `admit` 返回 409，没有断言 `acquisition` 被清空。建议在 spec 补一句「新轮次使旧获取关联失效，M4 作业按原有规则继续」，或改为保留 `acquisition` 并在 UI 标注「历史轮次」。

**SPX-3 `quality_blocked` 与 `failed` 的映射让「已撤回」看起来像「本轮取数失败」。**

- 规格原文：`m6-2-spec.md:23`「在获取失败、原件隔离、未通过质量检查、未正式发布、来源许可撤销或用途改为 `external` 时，绝不提前交付数据或返回 `evidence_url`，必须保留明确阻断原因」。
- 实测：HF 任务 `2c0a12fe` 发布后正常交付；执行 `POST /versions/{id}/withdraw` 后，`get_data_task` 返回 `status="failed"`、`acquisition.phase="quality_blocked"`、`blocked_reason="资产版本已撤回发布。"`、`evidence_url=null`、旧固定 URL 返回 409。撤回与「失败」共用 `status="failed"`，前端 `taskStatusLabels.failed = "本轮取数失败。"`。
- 判断：阻断原因与证据门禁完全符合规格（这是规格最看重的部分），但**状态语义**把「主动撤回」归入「失败」，与 `m6-2-spec.md:22` 列出的 12 个阶段中 `cancelled` 与 `quality_blocked` 应当区分的意图不完全一致。属轻微偏差，建议 `withdraw` 后返回 `status="partial"` + `quality_blocked`，或新增 `withdrawn` 任务状态。

**SPX-4 同一条固定证据，M6.2 新链路带 `sha256` 钉扎，M6.1 旧链路不带。**

- 规格原文：`m6-2-spec.md:23`「仅当对应原件版本或派生发布通过现有发布规则正式发布后，`get_data_task` 自动解析并返回固定 M5 证据与可校验下载的 `evidence_url`」；`m6-1-spec.md:10` 的 `evidence` 要求「保留发布、版本、来源、许可、实际覆盖、质量范围和原始位置」。
- 实现：两条赋值路径不对称——
  - `curator_tasks.py:471-473`（acquisition 路径）：`self._url(row, hashlib.sha256(evidence_bytes(result)).hexdigest())` → `…?sha256=9034f01d…`；
  - `curator_tasks.py:493`（M6.1 旧路径）：`task.evidence_url = self._url(row)` → 无 `sha256` 参数。
- 实测：M6.1 任务 `456cc2ce` 的 `evidence_url` 为 `/api/v1/curator/tasks/…/evidence/09e09123-…`（无查询串），前端 `curatorEvidencePath` 因此走 `expectedSha256 === null` 分支，只校验响应头与字节自洽，**不校验「URL 固定值」**；同一环境下的 HF 任务 `2c0a12fe` 则同时校验 URL 钉扎值与响应头（`client.ts:187-214`）。
- 判断：后端对旧路径仍执行 `revalidate` + `_Content-SHA256` 头，交付内容本身可信；缺的是「URL 即承诺」这一层。规格未区分两条路径，属实现不一致而非功能缺失。建议统一在 `_present` 的两处都传入当前 `evidence_bytes(result)` 的摘要，或在 `bundle()` 里对无 `sha256` 的请求也做一次「重新计算并比对 `X-Content-SHA256`」的显式断言。

**SPX-5 `_message_count` 用「`:` 是否出现在键中」区分消息与确认动作。**

- 规格原文：`m6-1-spec.md:12`「重复提交可安全重试，取消、超时和调用上限实测」；`m6-2-spec.md:22` 的 12 阶段。
- 实现：`curator_tasks.py:83-84` `return sum(":" not in key for key in row.submissions)`——消息键是裸 `step_id`（无冒号），确认动作键是 `"admit:{step}"` / `"acquire:{step}"`（含冒号）。
- 判断：这是用**字符串格式约定**代替显式类型标记。当前可行（`step_id` 是 UUID，永远不含冒号），但一旦引入第三种键格式或改用复合键就会静默计错。属实现偏差（可维护性），建议在 `submissions` 里改存 `{"action": ..., "fingerprint": ...}` 结构，或单独维护 `message_steps` 计数列。

### Spec 小结

缺失/部分实现 4 项（SP-1 部分、SP-2 Roboflow 现场凭据、SP-3 真实父 Agent 本轮未复跑、SP-4 真实模型计量），范围蔓延 3 项（SC-1 候选回填、SC-2 错误边界自愈、SC-3 双渲染），逻辑偏差 5 项（SPX-1 许可判定过宽、SPX-2 新轮次清空台账、SPX-3 撤回映射为 failed、SPX-4 新旧证据 URL 钉扎不对称、SPX-5 键格式约定）。

---

## 汇总

Standards 轴共 **10 项 findings**（3 硬违规 + 1 判断项 + 6 条 baseline smell，另 1 项经核查不成立、2 条经评估排除，均按原样保留），最严重问题为 **S-1 前端表格未复用 shadcn `Table`**（与仓库内 6 处既有用法不一致，属明确记录标准的硬违规）。Spec 轴共 **12 项 findings**（4 缺失/部分实现 + 3 范围蔓延 + 5 逻辑偏差），最严重问题为 **SPX-1 `license_status` 把任意未知许可字符串判为 `verified` 并据此放行 `admit`**（`m6-2-spec.md:44-45` 要求的是许可验证状态，实现给出的是黑名单排除）。
