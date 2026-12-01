# M4.2b DeepSeek 自测报告：Hugging Face 固定提交快照

> **独立性声明：本步开发与本次测试均由 DeepSeek 执行，属同模型自测，不构成独立验收。** 按 [`roles-and-workflow.md`](../../../collaboration/roles-and-workflow.md) 与[开发自检](self-check.md)「开发方不得兼任本步独立验收」，本报告只作为**开发方自测之外的补充实测记录**，不能替代独立复测门禁。用户 2026-11-17 明确要求「继续测试核验最新的开发」，并选择以 DeepSeek 身份标注自测。

## 测试对象

- Spec：[M4.2b Spec](spec.md)。开发自检：[self-check.md](self-check.md)。
- 候选：`E:/Codex存储/KEICurator-audits/M4.2b/candidate-01`。manifest SHA-256 **`672097b88a23da2fde0352272807b5bddbfdcc41216032dc0820dd4eccf29eb8`**（1074 成员 / 113,068,148 字节），与 `metadata.json` 声明**一致**；`files/` 1074/1074 完整。
- 仓库：`codex/m3-processing`，HEAD **`1fb98dba2812771faf459e42c50c5f1fb55cf6c4`**，暂存为空，测试前后 HEAD 未变。
- 漂移：实现 **176/176 零漂移**（测试前后各核一次）；整树 1074 中 3 处文档漂移，来自开发方在候选冻结后更新 `current-state.md`、`stages/README.md`、`m4-2b/self-check.md`，非本轮产生。
- 环境：Windows，Python 3.12.10（`backend/.venv`，未装新依赖），Node 24，PostgreSQL 18.6。隔离库 **127.0.0.1:55433 / `kei_curator_test`**，每轮首步断言库名与端口。**HF 访问经显式回环代理 `127.0.0.1:7897`**（`KEI_HF_PROXY`），实测直连超时、代理可达，与 Spec 决策二一致。

## 执行结果

| 轮次 | 内容 | 结果 |
|---|---|---|
| `ds-hf-targeted-001` | `test_huggingface_transport.py`；快照恢复+官方用例 | **6 passed**（0.54s）；**56 passed**（55.81s）；均 0 失败/错误/跳过 |
| `ds-hf-full-001` | Ruff / format / mypy / ORM 对照 / 全量 pytest | 全部 exit 0；Ruff 通过、**79 文件已格式化**、**37 源文件类型检查通过**、ORM 与迁移一致；**394 passed / 0 failed / 0 error / 0 skipped（119.27s）** |
| `ds-hf-frontend-001` | 重导出 OpenAPI → 重生成类型 → lint/单测/构建 | 6 步全 exit 0；**15 passed**；重生成 `openapi.json` 与 `schema.ts` **与候选冻结版逐字节一致** |
| `ds-hf-real-005` | 真实 HF 网络 + 真实 PG + 真实 CLI 的完整链路 | **通过**（详见下） |

三轮 `source-before.json` 与 `source-after.json` 逐一相同，测试期间源码零漂移。394 = 388 既有 + 6 新增 HF 传输用例，与开发自检一致。

### 真实 HF 链路（`ds-hf-real-005`）

自行编排，**未复用开发方脚本**：

| 步骤 | 实测结果 |
|---|---|
| 分支→SHA | `main → 9fe320192591eebee044486c54e31286b45ca864`，`private=false`、`gated=false`、`license=cc0-1.0`、`lastModified=2026-11-17T03:12:51Z` |
| 固定 SHA 内容 | `d9b32506…`：74,565 B / `sha256:7d4318038b2e4594…`；`459a6618…`：84,053 B / `sha256:f756716488f2a15b…`。**两者字节数与内容 SHA 与开发自检记录完全一致，且内容确实不同**；`X-Repo-Commit` 回显等于目标 SHA |
| 分支固定性 | `main` 现已推进到 `9fe32019…`（与两个历史 SHA 均不同），但按旧 SHA 仍取到旧内容——证明**固定 SHA 语义成立** |
| 预算 | 对 `main` HEAD 的 `prompts.csv`（10,994,391 B）在**发现阶段**即 `file_too_large` 拒绝，未下载 |
| 负例 | 路径穿越 `invalid_target`；非法 SHA `invalid_target`；非回环代理 `invalid_target`；带认证代理 `invalid_target` |
| 契约层 | `repo_id`/`revision`/`path` 的穿越形态全部被 `HuggingFaceTarget` **前置拒绝**，合法值接受 |
| 完整链路 | 订阅 201 → 检查 queued → CLI `run` exit 0 → `succeeded`/`changed`/1 个任务 → 快照 `snapshot_status=available`、`revision=sha256-…`、ETag **不等于**内容 SHA → 重复检查 `unchanged` 且不新增任务 → HTTP acquire 只排队 → CLI `fetch` exit 0 → 版本 SHA/字节与快照一致 |
| 时间语义 | `source_published_at` 为 **null**（未用检查时间或修改时间补造发布日期） |
| 幂等 | 重复 acquire + fetch 后版本数 1→1 |
| 许可阻断 | 撤销批准后创建检查 **403**「来源许可或资产归属不允许本次检查。」 |
| 无副作用 | `publication_events` 前后 0；本轮资产的 `processing_runs=0`；`download_allowed=false`（未发布） |

## 发现（两条，均为实测得到，需开发方裁定）

### 1. `connector_status` 对 HF 永远显示 `not_connected`（真实缺陷，建议修复）

`Subscriptions._subscription_view` 的 `configured` 判定**只认 `official_http`**：

```python
configured = bool(
    sub.target.get("kind") == "official_http"
    and resource is not None
    ...
)
connector_status="ready" if configured else "not_connected",
```

因此 HF 订阅即使配置完全合法、检查真实成功，读模型仍返回 `not_connected`。实测：合法的 `fka/prompts.chat` HF 订阅返回 `not_connected`，而同一链路实际 `succeeded`。对照 M4.2a 的官方订阅真实链路记录为 `ready`。

- **影响**：读模型/UI 会误导使用者以为 HF 连接器未接入；不影响实际检查与获取行为，不构成数据或安全风险。
- **测试覆盖**：现有用例只断言默认值 `not_connected`（`test_subscriptions.py:135`），**没有**任何用例覆盖 HF 的 `ready`，因此 394 项全绿并不代表该字段对 HF 正确。
- **建议**：`configured` 增加 HF 分支（复用 `_hf_target()` 的同一判定），并补一条断言 HF 订阅为 `ready` 的用例。若维持现状，需在 Spec/UI 明确「该字段当前只对 official_http 有意义」。

### 2. Spec 与自检关于 CSV 状态的说法与实测不符（文档问题）

Spec「获取语义」与自检均写「CSV 走现有 table 原件链路并**保持 quarantined**」，但实测真实 `prompts.csv` 版本状态为 **`ready`**。核实原因：该文件结构合法（表头非空且不重复、列数一致、153 个数据行），现有 CSV 质量检查正常通过，`quality_status=passed → status=ready`。

- **判定**：这是**文档描述错误**，不是实现缺陷——实现按既有质量规则正确放行合法 CSV。
- **风险提示**：`ready` 表示"基础完整性检查通过"，**不代表语义正确**；且 `download_allowed=false`（未发布），所以不构成误发布。仍建议把 Spec 措辞改为「按既有质量规则判定，合法 CSV 可为 ready」，避免后续验收按错误前提判定。

## 未覆盖与边界

- **本报告不是独立验收**：开发方与测试方同为 DeepSeek，按角色规则仍需未参与本步开发的角色（GLM 或用户另行指定）独立复测并复核，才能进入 M4.2c。
- 未取得真实上游「同一订阅自然修订」对：两个固定 SHA 是已存在的历史提交，非本步观测到的自然变化。
- 未主动制造生产限流/超时/5xx；429 与 `Retry-After` 由既有逻辑覆盖，未对 HF 真实触发。
- 跨 host CDN（`us.aws.cdn.hf.co`）跳转按开发方决策四被拒绝；本轮未构造该场景（开发自检已记录），**超预算新文件不支持属已知设计限制**，不是缺陷。
- 依赖本机回环代理才能访问 HF；生产部署需重新评估该前提。
- 未运行 DSH 浏览器链路（本步无新增生产页面）；未运行 `code-review` 双轴技能（小阶段不重复大阶段双轴）。
- 全程未连接 55432、未进入 demo 工作树。

## 过程中的探针自纠（如实记录）

我的探针自身有 4 处缺陷，均已修正后重跑，失败轮次原样保留：

1. `unsafe_repo` 断言过窄——实测返回 `access_denied` 而非 `invalid_target`，暴露出传输层 `_safe_repo` 正则允许 `..` 段（见下方说明），修正断言并补充契约层验证；
2. 误把 CSV 预期为 `quarantined`——实为 `ready`，见发现 2；
3. 撤销许可后仍按 201 解析检查 ID——实际直接 403，改为两种拒绝都算阻断；
4. 用**全库** `processing_runs` 计数断言"无自动加工"——该库 15:31 全量回归遗留 1 条（与 `quarter.xlsx` 同秒），改为按**本轮资产**判定。

> 补充说明（非缺陷）：传输层 `_safe_repo` / `_safe_revision` 的正则 `[A-Za-z0-9._-]+` 允许 `../etc`、`a/..`、`.`、`..`，比 `_safe_path` 宽松。但 `HuggingFaceTarget` 契约层已用 `_safe_path` 前置拦截（实测 5 种穿越形态全部 rejected），实际不可达。建议后续把传输层正则收紧以保持纵深防御一致。

## 产物

- 证据目录（E 盘，仓库外）：`E:/Codex存储/KEICurator-audits/M4.2b/deepseek-evidence-20261117T073556Z`，**969 文件 / 4,334,940 字节**；`manifest.json`（排除自身）SHA-256 **`798d8c4f20c18b27af4b6e6240f68f8ef208cb924a2e6c91e0acbc9f865cee69`**；逐文件复核 969/969 一致，秘密扫描 0 命中。含四轮通过记录、四个失败轮次与探针源码。
- 复现位置：`.tmp/ds-m42b-20261117/`（`run_checks_m42b.py`、`hf_real_chain.py`、`freeze_evidence_m42b.py`）。
- 未提交、未推送、未合并；未进入 M4.2c。

## 结论与建议

**M4.2b 的实现按其 Spec 的核心验收面在真实网络下工作正常**：分支→SHA 固定、真实下载与 CAS 导入、预算拒绝、穿越与代理边界、幂等、许可阻断、无自动发布均实测通过，394 项回归与 15 项前端单测全绿。

**但本报告不能作为独立验收结论**，且提出两条待处理项：`connector_status` 对 HF 误报 `not_connected`（建议本步修复并补测），Spec 关于 CSV `quarantined` 的措辞需更正。建议交开发方裁定后，由**未参与本步开发的角色**独立复测，再进入 M4.2c（Roboflow）。
