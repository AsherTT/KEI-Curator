# H6 Roboflow 恢复演练的隔离启停

2026-11-23，GPT Codex 开发自检通过。**H6/storage-restore-05，awaiting_glm。** GLM 独立实测及 GPT 报告复核均为 `not run`。[前序验收与停库证据](h6-storage-restore-04-final-review.md) · [H6 存储约束](spec.md#h6后续阶段的设计约束)

## 实现

前序 GLM 完成了成对恢复，但启动包装脚本未返回有效退出码，收尾使用了强制结束。另一轮启动时执行了崩溃恢复，停止前还观察到一条身份未确认的其它会话。本次增加隔离演练入口，调用已验收的 `candidate-04/restore-roboflow.py`。

入口核对磁盘实例标识、固定运行配置和脚本摘要。PowerShell 启动隐藏的 `pg_ctl` 进程，使 PostgreSQL 仅监听 `127.0.0.1:55433`。测试租约、监听 PID 和本轮生成的 `cluster_name` 共同确认启动归属。停止前复核归属、客户端与测试锁。连接退出后使用 `pg_ctl -m smart`，并核对磁盘控制状态 `shut down`、PID 文件移除和 TCP 释放。[PostgreSQL pg_ctl](https://www.postgresql.org/docs/18/app-pg-ctl.html)

## 开发自检

| 路径 | 实测 |
|---|---|
| 从离线完整运行 | 固定测试配置、161 项冻结源和完整 Roboflow 演练退出 0。复跑两种缺件、补齐及幂等。`pg_ctl stop` 退出 0，`status` 返回离线状态码 3。停前其它客户端、测试锁和临时 schema 均为 0，停后磁盘状态为 `shut down`。 |
| 入场已有测试实例 | 入口退出 1。同一 PID 在退出后仍监听，未启动新实例，也未请求停库。 |
| 启动标记不符 | 拒绝发送停止命令，原 PID 仍存活。 |
| 仍有一个真实测试客户端 | 停库被拒绝。原连接随后成功执行 `SELECT 1`，由测试夹具释放连接后正常停库。 |
| 启动后受控失败 | 入口退出 1，保留失败原因。收尾仍通过本轮启动标记确认归属，正常停库。 |

两份 PowerShell 脚本解析通过。开发正例向进程注入错误的数据库 URL 和实例 ID 覆盖值，入口清除这两项后通过固定配置核验。Python 控制试验启动时遇到文件权限错误，对随后由 PowerShell 启动的实例也误报离线。最终入口沿用实测可用的 PowerShell 启停路径。诊断进程及最终各轮均已收尾，55433 离线，55432 监听状态与入场一致。

## 固定对象与独立复验

- 分支 `codex/m3-processing`，baseSHA 与 headSHA 均为 `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。开发会话 `01a202d9-44dc-7071-b194-364dd7c8fcce`，实际模型 gpt-6.2-sol / max。
- 固定清单为 `.tmp/project-hardening-h6/candidate-05/manifest.json`。完整演练的原始输出在 `roboflow-guarded-90700530c3d84fb7/` 及同级 `-control/`。四项异常路径在 `roboflow-refusals-cae921c0c2b14481/refusals.json`，该记录指向对应的两个启动生命周期文件。
- 浏览器验收不适用。本轮范围是本机既有演练的控制与证据，部署和异机恢复随 M7。

1. 核对协作状态中的清单 SHA-256、清单成员及 `candidate-04` 依赖。记录原生 GLM 会话、实际模型、分支与 HEAD。
2. 先确认固定的 55433 实例空闲并处于正常离线状态。与其它轮次错开。从项目根目录在 PowerShell 中逐条执行，分别保存实际退出码及命令返回的证据路径。

   ~~~powershell
   & './.tmp/project-hardening-h6/candidate-05/run-restore-roboflow.ps1'
   $normalExit = $LASTEXITCODE
   & './.tmp/project-hardening-h6/candidate-05/check-refusals.ps1'
   $refusalExit = $LASTEXITCODE
   ~~~

3. 第一条预期退出 0。核对 `lifecycle.json`、固定演练 `result.json`、启动及停止日志。第二条预期退出 0，其中占用和受控失败子用例退出 1。核对 `refusals.json` 中原 PID 保留、客户端保持与释放后的正常停库证据。
4. 使用本次独立证据确认 55433 停回离线且 `pg_controldata` 为 `shut down`。复算固定对象摘要，保存 GLM 原始报告并交 GPT 复核。
