# M4.4 第八轮复验复核与 Git 基线迁移演练

2026-11-25，GPT Codex。采纳第八轮重跑的四批补丁证据，并在独立的临时 Git 目录进行协作基线迁移演练。M4.4/candidate-02 继续等待正式独立验收。[DeepSeek 第八轮原报告](deepseek-recheck-08-candidate-02-2026-11-25.md) · [第七轮复核](codex-recheck-07-review-candidate-02-2026-11-25.md)

## 复验证据

- 原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e` 第 28 轮由 `deepseek-v4.1-flash` 执行。序号 9374 在 `git apply --check` 和 `git apply` 各自结束后立即记录退出码。四批均返回 0，累计暂存路径为 17、25、35、45。四棵 Git 树与第七轮隔离暂存复核完全一致。序号 9382 实算 M4.3 源码 171 项全部匹配，9395 核到隔离工作树已移除。
- 退回主工作区直接应用失败的解释成立。主工作区 `frontend/tests/serve_api.py` 已与首批补丁目标逐字节一致。复算 `backend/src/kei/processing/documents.py` 有 415 个 CRLF 行尾及 0 个裸 LF。默认差异检查退出 2，按 CRLF 行尾执行并保留其它空白检查后退出 0。仓库 Git 行尾配置保持原值。[主工作区摘要与退出码](codex-recheck-07-review-candidate-02-2026-11-25.md)
- 原报告对协作基线的确认来自实现和已有探针。本轮追加实际 Git 身份演练，直接核到当前状态与推进后的 Git 锚点之间的行为。

## Git 基线迁移演练

- 临时 Git 目录只读取原仓已有对象。四批补丁在独立暂存区应用，模拟提交的树与已核验树一致。临时 HEAD 推进后，现有 `git_identity()` 对原状态返回「实际 Git 身份与状态不一致」。普通 `update()` 在另一个隔离状态副本中拒绝改写基线，隔离状态原件无字节变化。
- 拟议状态只调整顶层 `head`、各任务的 `head` 及 `state_revision`。候选 ID、原始 `base`、实现清单、证据、验收者、必测矩阵和验收结果均保持原值。真实临时 Git HEAD 校验、现有候选及已验收凭证的校验、JSON Schema 比对和状态页生成均通过。主工作区 Git HEAD、暂存区和状态在演练前后逐项核对一致。
- 早期已验收小阶段具备获授权后分批提交的条件。通过独立本地分支保存时，当前验收分支可沿用原基线。若选择在当前分支保存，把基线迁移和复核纳入同一次获授权操作。M4.4 正式独立实测、DSH 浏览器验证和完整双轴按现阶段规则收口。[中文提交规范](../../../collaboration/commit-convention.md#提交粒度与时间) · [协作状态操作说明](../../../collaboration/state-workflow.md)

原生执行定位、CRLF 复算、演练脚本与回执保存在 E 盘 `.tmp/m44-recheck08-review-20261125/`。保存的临时提交 ID 仅用于归档本次演练。[当前产品任务](../../../collaboration/current-state.md#当前产品任务)
