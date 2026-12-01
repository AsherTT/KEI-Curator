# M4.2b 开发方复核与修复（对 DeepSeek 自测报告）

2026-11-17，**DeepSeek**（开发者身份）。本轮为**开发方对自测报告两条发现的复核与修复**，不是独立验收。

## 独立性问题（必须先说清）

用户告知「测试校验完了」，但仓库中**没有 GLM 测试报告**，只有 [deepseek-self-test-report.md](deepseek-self-test-report.md)，且该报告自述「开发与测试均由 DeepSeek 执行，属同模型自测，不构成独立验收」。

因此：**M4.2b 仍未通过独立验收门禁。** 本轮我只能以开发者身份复核发现、修复缺陷、补充测试并冻结新候选；独立复测与复核仍需未参与本步开发的角色执行。

## 两条发现的裁定

### 发现 1：`connector_status` 对 HF 恒为 `not_connected` —— **采纳为真实缺陷，已修复**

核实：`Subscriptions._subscription_view` 的 `configured` 判定只认 `sub.target.get("kind") == "official_http"`，HF 订阅因此永远落到 `not_connected`。这是读模型与实际能力不一致，会误导使用者以为连接器未接入。

修复：新增 `_hf_target_configured()`，与获取侧 `_hf_target()` 使用同一组判据（来源绑定 HF、契约合法、资产种类与扩展名相容）；`configured` 在官方分支不成立时回落到该判定。

覆盖缺口同样采纳：原 394 项中没有任何用例断言 HF 为 `ready`。新增 `tests/test_hf_connector_status.py` **5 项**：合法 HF → `ready`、带尾斜杠 origin → `ready`、非 HF origin → `not_connected`、资产种类不符 → `not_connected`、官方源回归不受影响。

**反证**：回退到 candidate-01 后跑新增用例，`test_hf_subscription_reports_ready_when_configured` 与 `test_hf_ready_tolerates_trailing_slash_origin` **2 项失败**（`ready` 实得 `not_connected`）；恢复修复后 5/5 通过。

真实链路复验（真实 HF 网络 + 真实 PG + 真实检查）：创建订阅 **201**、`connector_status=ready`、检查 `succeeded`、事后读仍为 `ready`。

### 发现 2：Spec 关于 CSV `quarantined` 的措辞与实测不符 —— **采纳为文档错误，已更正**

核实：真实 `prompts.csv` 结构合法（表头非空不重复、列数一致、153 数据行），既有 CSV 质量检查正常通过 → `quality_status=passed` → `status=ready`。实现行为正确，是 Spec 与自检的描述写错了。

更正：Spec「获取语义」改为「状态由既有质量规则判定（结构合法则可为 `ready`，不合法则 `quarantined`）。`ready` 仅表示基础完整性检查通过，不代表语义正确；无论哪种状态都不自动解析、不自动发布」。验收矩阵同步更正。`download_allowed=false`（未发布）的事实不变。

### 报告附带的纵深防御建议：**采纳，已实施**

报告指出传输层 `_safe_repo` / `_safe_revision` 正则 `[A-Za-z0-9._-]+` 允许 `../etc`、`a/..`、`.`、`..`，比 `_safe_path` 宽松；契约层已拦截、实际不可达。

本轮收紧为 `_safe_component()`：拒绝空值、`.`、`..`、以点开头的分量，与 `_safe_path` 判据一致。新增 `test_reject_traversal_in_repo_and_revision` 覆盖 7 种仓库形态 + 5 种 revision 形态，并断言合法值 `owner/dataset`、`v1.0-rc_2` 仍被接受。

## 修复后实测

| 项目 | 结果 |
|---|---|
| 后端全量 | **400 passed / 0 failed / 0 error / 0 skipped**（394 + 6 新增） |
| Ruff / 格式 / mypy | 全部通过（All checks passed / 80 files formatted / 37 source files） |
| 新增用例反证 | 回退 candidate-01 时 2 项失败，恢复后通过 |
| 真实 HF 链路 | `connector_status=ready`，检查 `succeeded` |

## 未处理与边界

- 报告未覆盖项沿用：无真实上游自然修订对、未制造生产 429/超时、跨 host CDN 拒绝属设计限制、依赖本机回环代理。
- 本轮未重跑前端（本轮改动不涉及前端契约之外的实现；`connector_status` 字段本已存在，仅取值变化）。如需完整复测，独立验收轮应包含前端链路。
- 未运行 `code-review` 双轴技能（小阶段不重复大阶段双轴）。

## 新候选

`E:/Codex存储/KEICurator-audits/M4.2b/candidate-02`：**1076 成员 / 113,087,989 字节**，manifest SHA-256 `8aea328305f4f1be902e2d0b15c1ebc19cd927c99e1664849c562aeedb1bd6fb`，状态 `awaiting_glm`。

candidate-01 保留不改写。相对 candidate-01 的净增量为：`modules/subscriptions.py` 的 `_hf_target_configured` 分支、`acquisition/huggingface.py` 的 `_safe_component` 收紧、新增测试文件 2 个、Spec 与本文档。

## 交回

**M4.2b 仍未通过独立验收。** 需由未参与本步开发的角色（GLM 或用户另行指定）对 candidate-02 独立复测并复核，通过后才能进入 M4.2c（Roboflow）。代码未提交。
