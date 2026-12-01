# H6 Roboflow 恢复演练的调用环境隔离

2026-11-23，GPT Codex。**H6/storage-restore-06 开发自检通过，等待 GLM 独立复验。** 候选 04 的成对恢复验收结论及候选 05 的证据保留。 [用户指定的 GLM 报告](h6-storage-restore-04-glm-report.md) · [候选 04 验收](h6-storage-restore-04-final-review.md) · [候选 05 交接](h6-storage-restore-handoff-05.md)

复算候选 04 的 52 个成员、冻结源 161 项、指定 GLM 轮次的归档和两个 CAS 对象，核对 16 个表数据项及 110 个 ZIP 成员。同一任务在补齐原包和清单后登记一个原件，重复申请复用成功尝试，恢复期间上游调用为零。启停证据的边界以候选 04 最终复核为准。

## 本轮改动和实测

候选 05 在拒绝已占用实例之前会改变调用者的进程环境。模拟占用的红相退出 1，未发出启停命令，仍改变了 13 个检查变量中的 12 个，包括数据库、凭据和临时目录配置。候选 06 在两个 PowerShell 入口保存进程级变量，并在 `finally` 中按原值恢复，包括原先为空和原先未设置的值。

| 范围 | 开发自检结果 |
|---|---|
| 占用拒绝及前置异常 | 模拟监听占用时正常入口仍退出 1。异常用例入口因相同条件拒绝进入。两条入口执行前后 13 项均一致。 |
| 完整成对恢复 | 在已核实的 `55433/kei_curator_test` 正常启停，完整演练退出 0。复算 16 表归档、两个 CAS 对象、110 个 ZIP 成员。两种缺件拒绝、补齐及幂等复用均通过。 |
| 四项异常 | 已启动实例、归属标记不符、仍有客户端时均保留原实例。受控启动后失败退出 1，随后通过归属检查正常停库。异常用例入口整体退出 0。 |
| 调用者和收尾 | 两个入口在同一 PowerShell 进程依次执行，13 项环境变量均与入场值一致。最后确认实例 ID、磁盘状态 `shut down`、PID 文件移除和 55433 TCP 释放。两个脚本语法检查通过。 |

固定候选位于 `.tmp/project-hardening-h6/candidate-06/`，范围为两个 PowerShell 入口及证据。候选 04 的原包、清单与恢复脚本由固定清单引用。隔离开发证据、红绿探针和命令位于 `.tmp/project-hardening-h6/gpt-rf-06-development-2026-11-23/`。本轮为本机演练入口维护，浏览器验收不适用。 [项目验收规则](../../../collaboration/roles-and-workflow.md)

## GLM 独立复验

1. 核对 manifest、分支与 HEAD，复算固定成员。记录实际 GLM 模型和原生会话。
2. 确认 55433 为固定实例且处于正常离线状态。从项目根目录使用独立 PowerShell 进程执行下列命令。首条复现旧候选的变量变化，其余三条覆盖新候选的原值恢复。只有最后一条执行实际启停。

   ~~~powershell
   $check = './.tmp/project-hardening-h6/gpt-rf-06-development-2026-11-23/check-caller-environment.ps1'
   pwsh -NoProfile -File $check -Candidate 05 -Scenario occupied
   pwsh -NoProfile -File $check -Candidate 06 -Scenario occupied
   pwsh -NoProfile -File $check -Candidate 06 -Scenario refusals-preflight
   pwsh -NoProfile -File $check -Candidate 06 -Scenario integration
   ~~~

3. 分别保存探针返回的证据路径和退出码。核对原候选有可观测变更，新候选各轮 `differences` 均为空。按原交接检查完整恢复、四项异常和收尾。 [启停与异常核对](h6-storage-restore-handoff-05.md#固定对象与独立复验)
4. 复算候选摘要，确认 55433 停回离线并提交独立报告，交 GPT 复核。
