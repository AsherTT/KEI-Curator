# M6 Curator 对话取数 Agent · 大阶段人工审查材料

- **日期**：2026-12-02
- **分支与工作区**：`codex/m3-processing`（HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`，保留未提交增量，尚未执行 `commit / push / merge`）
- **最终冻结候选**：`M6/candidate-04`（40 文件，清单 `E:\Codex存储\KEICurator-m6-major\candidate-04\SHA256SUMS`，清单 SHA-256 `6f169f01b2667ff2aed35aaff0f4c607dd5376c674fdd07e97c0a407e87e1980`）
- **三方大阶段验收结论**：
  - **独立测试与双轴审查（DeepSeek / `dsh`）**：通过（[大阶段全量验收](m6-major-acceptance-report.md) · [双轴代码审查](m6-dual-axis-code-review.md) · [增量复验 02](m6-major-acceptance-report-02.md) · [增量复验 03](m6-major-acceptance-report-03.md) · [增量复验 04](m6-major-acceptance-report-04.md)）
  - **后端/跨模型技术复核（GPT / `codex`）**：`passed_with_disclosed_boundaries`（[技术复核 01](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review.md) · [02](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-02.md) · [03](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-03.md) · [终审 04](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-04.md)）
  - **总协调与前端/审美终审（Gemini）**：通过（银墨灰 `graphite` 一致、1440×900 与 390×844 零横向溢出、shadcn `Table` 键盘聚焦与多行换行实证通过）
- **当前门禁状态**：等待用户做 **M6 大阶段人工审查** 并分别决定是否授权提交、推送、合并及进入 M7。

---

## 1. M6 整阶段已交付的用户与业务 Agent 能力

1. **M6.1 多轮对话与已有数据检索**（已合入前置提交 `64d365b` 并随本大阶段回归）：
   - Portal 与业务 Agent（function calling）共用统一 Curator 服务，支持自然语言多轮追问、已有已发布文档/表格/COCO 资产检索、与 M5 等价结果校验及固定证据下载。
2. **M6.2 缺口调查、许可硬门禁、两步受控获取与持久进度追踪**（当前未提交增量）：
   - **只读外部来源调查**：已有发布不足且用途为 `internal` 时，只读调查官方 HTTP（GOV.UK）、Hugging Face 固定 revision 单文件、Roboflow（配置凭据时）及已登记线索，对比覆盖范围、许可依据、时效、质量风险与成本，不触发任何写操作。
   - **显式许可白名单与全链路重验（SPX-1 闭环）**：未知/缺失/受限/冲突许可默认 `unverified` 或 `blocked` 并阻止准入；`admit`/`acquire`/M4 衔接/进度展示/证据交付全链路重验许可，已持久化旧记录同样受拦截；准入后撤权立即阻断获取与交付。
   - **两步显式确认与 M4 持久桥接**：先确认来源准入（`admit`），再确认获取计划（`acquire`），接入 M4 持久订阅/检查/获取调度与 M3 加工质量门禁；发布前禁止提前交付，发布后按 `?sha256=` 固定版本摘要交付；撤权/撤回/取消后原固定链接立即返回 409。
   - **对话进度追问与范围变更分离（SPX-2 闭环）**：绑定获取后在 Portal 与父 Agent `request_data` 中追问「任务进度怎么样」或「现在到哪一步了」，复用只读实时进度并保留授权 `step_id`、`check_id`、`subscription_id` 与有效固定下载链接；真实范围变更（改月份/主题/来源/改 `external`）才使旧提案失效（旧提案 409）；模型额度用尽且已绑定获取时仍允许状态追问，解析失败时展示独立告警且不破坏原获取关联。
   - **前端并发与无障碍收口**：全序读序号 + 单调写序号 `MutationToken` 防治轮询/刷新/下载/提交/取消全部正反向竞态（晚到追问成功或失败均无法覆盖取消态）；提案调查卡严格锚定原需求轮次（含准入前同摘要追问与范围变更）；`EvidenceCard` 改用 shadcn `Table` 并保留实际滚动容器上的 `role="region"`、`tabIndex=0`、`aria-label="固定表格源行"`。

---

## 2. 完整实测证据矩阵（严格区分本轮实测与继承轮次）

| 维度 | 证据归属轮次 | 核心核验结果 | 原始证据 |
|---|---|---|---|
| 冻结零漂移 | `M6/candidate-04` | 40/40 文件入场/收尾 0 mismatch；相对 `03` 仅改 2 前端文件（38 文件含全部后端/迁移/OpenAPI/取消竞态/表格未变）；`02`/`03` 历史报告逐字节保留 | [candidate-04 SHA256SUMS](file:///E:/Codex存储/KEICurator-m6-major/candidate-04/SHA256SUMS) · [终审 04](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-04.md) |
| 后端工程回归 | 继承 `M6/candidate-02`（后端 25 文件同摘要） | 隔离 `127.0.0.1:55433/kei_curator_test`：`ruff check` 0、`ruff format --check` 124 文件 0、`mypy` 61 源文件 0；**pytest 672 passed / 0 failed / 0 skipped**（205.77 s）；OpenAPI 219,596 B 逐字节一致（SHA `3d20b25b…0a45`） | [pytest.xml](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/backend-run/b376d9c03e52/pytest.xml) · [openapi-compare.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/openapi-compare.json) |
| 迁移往返 | 继承 `M6/candidate-01`（`0010` 同摘要） | `0009` 插旧行 → 升 `0010` → 降 `0009` → 再升 `head`，旧行与新列默认值全过 | [migration_check.py](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-01/migration_check.py) |
| 前端工程检查 | `M6/candidate-04` | `oxlint` 87 文件 0 warning / 0 error；`node --test` **30/30 passed**；`tsc --noEmit && vite build` 2,395 模块 255 ms 退出码 0 | [frontend-check.log](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-04/logs/frontend-check.log) |
| SPX-1 许可门禁 | 继承 `M6/candidate-02` | 真实隔离 HTTP 入口覆盖缺许可、`TBD`/`custom`/`unknown`、受限、上游与目录冲突、改名绕过、旧提案（空输入 422、其余 409，12 张业务表拒绝窗口零写入）；旧持久化记录在 `acquire`/M4 衔接/进度交付三处均拦截；正向 GOV.UK OGL（任务 `caf04312`）与真实远端 HF CC0（`scikit-learn/iris@0bda0ce8…`）均 200 准入排队；准入后撤权 409 | [spx1.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx1.json) · [spx1-m4-bridge.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx1-m4-bridge.json) |
| SPX-2 双入口追问 | 继承 `M6/candidate-02` | Portal（`b86811ac`）与父 Agent `request_data`（`dbff68a0`）各自独立走通 6 个采样点，保留原 `step_id`/`check_id`/`subscription_id`，M4 衔接推进，发布前 409，发布后三值一致；跨调用方（`b41f6861`）Portal 200 / 父工具 404（正确隔离）；改月份/改 `external`/撤权/撤回/取消各独立任务均 409；解析失败与额度 0 不破坏关联 | [spx2-portal.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx2-portal.json) · [spx2-parent.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx2-parent.json) · [spx2-scope.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/spx2-scope.json) |
| M6.1 已有数据证据 | 继承 `M6/candidate-02` | 任务 `9fcfe3e4`：URL 仅含 task/step（无 `?sha256=`），HTTP 200 / 5,802 B，**响应头 + 浏览器响应字节二值一致**（SHA `1f8995e9…ffac`，不宣称三值） | [复核 02 §5](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-02.md) |
| M6.2 真实 HF 远端全交付 | 继承 `M6/candidate-01` & `02` | `candidate-01` 任务 `2c0a12fe` 与 `candidate-02` 任务 `84899d34`（step `187f7f5d`）均走通真实 `huggingface.co` → 两步确认 → M4 获取 → 质检发布 → **`published_deliverable`**；`84899d34` 实证 **URL `?sha256=` + 响应头 + 浏览器字节三值一致**（SHA `d03f5dba…65dc`）、去参 409 及 19,163 B 落盘一致；另独立任务 `0e90679e`（step `6e5da4ae`）单独对应发布/HTTP 头与展示记录（不混用下载回执） | [ui-smoke-major.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-01/ui-smoke-major.json) · [复核 03 §3](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-03.md) |
| GOV.UK 真实上游 | 继承 `M6/candidate-01` & M6.2 一/二轮 | `candidate-01` 任务 `d178390f`（check `6363c0be`，完整 check→fetch→隔离 `pending_quality_review`→`page.reload` 恢复，图 03）与 `5c744597`（check `966d4b5d`，图 02/02b）分列；完整派生发布交付实证见 M6.2 一/二轮 `entrypoints-phase2*.json` | [复核 01 §2](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review.md) |
| 真实模型计量（分列） | `candidate-02` 单次 + M6.2 二轮继承 | ① **Wave 3 定向单次追问**（`candidate-02` 任务 `46bbf3b8`，本机 `Qwen3-4B-Q4_K_M`）：2 次模型请求、模型耗时 **3,967.84 ms**、端到端 4,093.27 ms、prompt 2,747 / completion 437 tokens、**CNY 0**（工具选 `get_data_task`，不采纳模型口头预测的「预计需约2天」）；<br>② **M6.2 二轮双入口继承计量**：父模型 9 次 + 规划器 1 次（33,618.38 ms，端到端 34,434.35 ms）+ Portal 规划器 1 次（3,796 ms），累计 **11 次 / 37,414.38 ms / CNY 0**；直接 M5 固定查询 5 次中位数 **384.648 ms**（固定读时延，非整条采集流程速度比） | [parent-agent-qwen.json](file:///E:/Codex存储/KEICurator-m6-major/deepseek-major-02/probes/parent-agent-qwen.json) · [entrypoints-comparison-02.json](file:///E:/Codex存储/KEICurator-m6-2/deepseek-acceptance-02/entrypoints/entrypoints-comparison-02.json) |
| 前端竞态、S-1 键盘与同摘要锚点 | `M6/candidate-03` & `04`（全走 `bcdp_*` 插件） | ① `candidate-03`：三类晚到追问（待质检/已发布/HTTP 500）均不覆盖取消态；M6.1 与 HF 表格在 390×844 经真实 `Tab` 第 7 步进入 region、真实 `ArrowRight` 将 `scrollLeft` 由 0 推至 461/698（页面 `overflow_x=0`）、`Range.getClientRects()` 实证 7/10 行与 3/7/8 行多行换行；12/12 `read_image` 回执（且已更正 `6cefbffd` 归图 01–06 含刷新、`fce20a95` 归图 06b）；<br>② `candidate-04`：单一任务 `27750c03` 完整走完 (a)→(h) 10 次观测，待准入同摘要追问 → 准入 → 获取 → 刷新均稳停 `index=0 / S0`，范围变更后同序列均稳停 `index=4 / S4`；4/4 `read_image` 回执 | [报告 03](m6-major-acceptance-report-03.md) · [报告 04](m6-major-acceptance-report-04.md) · [终审 04](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-04.md) |

---

## 3. 双轴代码审查（22 项 Findings）处置与透明披露边界

### 3.1 已闭环项
- **SPX-1（高危阻塞）**：已闭环（显式许可白名单 + 准入/获取/M4 衔接/进度/交付全链路与旧记录重验）。
- **SPX-2（高危阻塞）**：已闭环（绑定获取后区分进度追问与真实范围变更 + 前端额度用尽/失败摘要/锚点/取消竞态收口）。
- **S-1（组件复用）**：已闭环（`EvidenceCard.tsx` 改用 shadcn `Table` 系列组件，并由 `table.tsx` 向后兼容的 `containerProps` 保留真实滚动容器的可聚焦 `role="region"`）。
- **S-2（文档索引）**：已闭环（已同步登记至 [stages/README.md](../README.md) 与 [progress.md](../../progress.md)）。
- **其余 18 项 Standards/Spec 审查项**（`S-4/S-5/B-1..6/SP-1..4/SC-1..3/SPX-3..5`）：均经 GPT 逐条源码裁定为非阻塞 / 合理设计 / 后续可维护性优化项，详见 [技术复核 01 §3–§4](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review.md)。

### 3.2 必须保留的透明披露边界
1. **Roboflow 现场实调 = `not run`**：本机未配置 `KEI_ROBOFLOW_API_KEY`，现场外部探测未运行；受限许可、换名拒绝与固定版本行为由 672 项后端回归中的固定响应单测覆盖。
2. **UI 回归测试桩与确定性规划器边界**：`candidate-03`/`04` 浏览器复验面向真实 `frontend/dist` 构建产物与本地隔离可控桩（其中 `candidate-04` 桩在改范围时保持固定 `need.month`，真实后端月份持久化结论沿用 `candidate-02` 真实隔离库探针 `spx2-scope.json`）；真实远端 HF 交付与真实本机 Qwen3-4B 分别由 `candidate-01`/`02` 实测证明。
3. **非本阶段表格组件**：`/portal/knowledge` 的 `TableWorkspace` 表格容器当前未加 `role="region"` / `tabIndex=0`，不属于本次 M6 `EvidenceCard` S-1 范围，留待后续决定是否全站统一。
4. **环境与数据库清理口径**：隔离库 `55433` 已停回 `shut down`、临时 schema 回收、临时端口无监听；`55432` 在前后离散采样中无监听且系统 ID、`pg_control` 与 `postmaster.pid` 摘要一致，结论表述为「未发现对 `55432` 的影响」；前端检查会生成 Git 忽略的 `frontend/dist` 与 E 盘缓存，DSH 宿主历史存在工具输出溢出目录，无整机 C 盘写入审计。
5. **协作状态账本**：`docs/collaboration/state.json`（revision 172）仍指向 Wave 0.2 推送前的历史 HEAD `64d365b`（M6.1），本次按明确派单、冻结清单与人工审查门禁推进；可在您授权提交/推送后决定是否同步刷新 `state.json`。

---

## 4. 拟定 Git 提交拆分与推送/合并方案（尚未执行，待分别授权）

所有改动当前**均未提交、未推送、未合并**；仓库根目录已清理，本地专用 `.codex/`、`.agents/skills/`、`.tmp/` 与 `E:\Codex存储\` 均不纳入任何提交。若获授权，建议按 [中文提交规范](../../../collaboration/commit-convention.md) 拆分为 3 个逻辑完整、可独立回退的提交：

1. **提交 1 — `feat(后端): 实现 M6.2 外部来源调查、许可门禁、受控获取与进度追问`**（22 文件）
   - 迁移与核心实现：`backend/migrations/versions/0010_curator_acquisition.py`、`backend/src/kei/modules/curator_investigation.py`、`curator_acquisition.py`、`curator_tasks.py`、`curator_access.py`、`curator_model.py`、`curator.py`、`acquisition.py`、`catalog.py`、`knowledge.py`、`subscriptions.py`、`backend/src/kei/acquisition/{huggingface,official,roboflow,scheduler}.py`、`backend/src/kei/adapters/database.py`、`backend/src/kei/agents/curator_tools.py`、`backend/src/kei/api/curator.py`、`backend/src/kei/bootstrap.py`、`backend/src/kei/contracts/curator.py`
   - 后端测试与契约：`backend/tests/test_curator_acquisition.py`、`backend/tests/test_huggingface_acquisition.py`、`frontend/openapi.json`
2. **提交 2 — `feat(前端): 实现 M6.2 对话取数两步授权、并发保护与无障碍表格`**（11 文件）
   - `frontend/src/api/generated/schema.ts`、`frontend/src/api/client.ts`、`frontend/src/App.tsx`、`frontend/src/components/ui/table.tsx`、`frontend/src/features/curator/{CuratorPage.tsx,CuratorSummaryRail.tsx,EvidenceCard.tsx,InvestigationCards.tsx,curator-labels.ts,curator-session-guard.ts}`、`frontend/tests/unit/curator-delivery.test.ts`
3. **提交 3 — `docs(协作): 归档 M6.2 与 M6 大阶段规格、双轴审查、独立验收与人审材料`**（23 文件）
   - `docs/development/stages/m6/m6-2-*.md`、`docs/development/stages/m6/m6-major-*.md`、`docs/development/stages/m6/m6-dual-axis-code-review.md`、`docs/development/stages/m6/m6-human-review.md`、`docs/development/stages/README.md`、`docs/development/progress.md`

---

## 5. 请用户逐项明确授权

1. **M6 大阶段验收签收**：是否接受 `M6/candidate-04` 及其披露边界（含 Roboflow 现场凭据 `not run`），正式收口 M6 大阶段？
2. **本地提交授权**：是否授权按 §4 的 3 个中文提交单元在 `codex/m3-processing` 执行 `git commit`？
3. **推送与合并授权**：是否授权将上述提交推送至 `origin/codex/m3-processing`？是否需要同步合并到 `main` 分支，以及是否同步刷新 `docs/collaboration/state.json`？
4. **下一阶段方向**：M6 收口后，是否启动 **M7（部署与运行）** 的规划与实施？
