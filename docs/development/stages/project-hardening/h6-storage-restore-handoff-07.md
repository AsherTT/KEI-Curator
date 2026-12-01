# H6 Roboflow 演练的区域设置兼容

2026-11-23，GPT Codex。**H6/storage-restore-07 开发自检通过，等待 GLM 独立复验。** [DeepSeek 原报告](h6-storage-restore-06-independent-test-2026-11-23.md) · [候选 06 交接](h6-storage-restore-handoff-06.md)

## 候选 06 复核

原生 DSH 会话 `2cd723e7-41b9-42d6-b718-6724b16ccb6a` 的实际执行模型为 DeepSeek v4.1 Flash。复算 33 个候选成员、原始回执及四个探针。通过外部 `LC_ALL=C` 和 `LANG=C` 运行后，完整启停、真实样本复跑和四项异常均通过。该实测包括新的备份和空 schema 恢复，复算其 16 个表数据项、两个 CAS 对象及 110 个 ZIP 成员。采用这些条件下的技术结果，正式门禁以项目指定的 GLM 复验为准。 [独立验收规则](../../../collaboration/roles-and-workflow.md)

按原入口在中文环境执行时，`pg_controldata` 退出 0，给出的系统标识符也正确。候选 06 仍误报数据目录身份不符，流程在占用检查前中止。此问题由演练入口对英文标签的依赖触发。

## 修复与自检

候选 07 只在调用 `pg_controldata` 时临时设置 `LC_ALL=C`，继续按固定标识符和关库状态核对，命令结束后恢复调用者的原值。用缺失的测试路径验证原生命令失败时仍执行恢复，原先未设置的 `LC_ALL` 与空的 `LANG` 均正确保留。

| 检查 | 开发自检 |
|---|---|
| 同条件红绿 | 真实中文控制数据下，候选 06 报数据目录身份不符。候选 07 读取正确身份后按预期拒绝模拟占用，前置异常入口也正确拒绝。 |
| 实际启停及恢复 | 在中文调用环境下，正常入口和四项异常入口整体退出 0。完整恢复复算 16 表归档、两个 CAS 对象和 110 个 ZIP 成员。两种缺件均被拒绝，补齐登记一个版本，重复申请复用该版本，恢复期上游调用为零。 |
| 环境与收尾 | 两入口 15 项变量与入场值逐项一致，包含 `LC_ALL` 和 `LANG`。核对 55433 磁盘状态为 `shut down`、PID 文件移除、TCP 已释放。 |

固定候选为 `.tmp/project-hardening-h6/candidate-07/`。仅修改正常演练入口的控制数据读取，继续调用固定的候选 04 恢复脚本。红绿、原生执行记录、归档复算和收尾证据位于 `.tmp/project-hardening-h6/gpt-rf-07-development-2026-11-23/`。本轮为本机演练入口维护，浏览器验收不适用。

## GLM 独立复验

1. 核对 manifest、分支、HEAD 与固定成员。记录实际 GLM 模型及原生会话，确认 55433 是固定的离线测试实例。
2. 从项目根按顺序运行下列探针，每条命令分别保存退出码和返回的验证文件。探针自行设置中文调用环境，前三条仅模拟监听占用，最后一条执行真实启停。

   ~~~powershell
   $check = './.tmp/project-hardening-h6/gpt-rf-07-development-2026-11-23/check-locale.ps1'
   pwsh -NoProfile -File $check -Candidate 06 -Scenario occupied
   pwsh -NoProfile -File $check -Candidate 07 -Scenario occupied
   pwsh -NoProfile -File $check -Candidate 07 -Scenario refusals-preflight
   pwsh -NoProfile -File $check -Candidate 07 -Scenario integration
   ~~~

3. 核对候选 06 的身份误报、候选 07 的正确占用拒绝、退出后的环境原值、完整恢复及四项异常。确认 55433 正常离线。 [启停与异常核对](h6-storage-restore-handoff-05.md#固定对象与独立复验)
4. 复算候选摘要并提交独立报告，交 GPT 复核。
