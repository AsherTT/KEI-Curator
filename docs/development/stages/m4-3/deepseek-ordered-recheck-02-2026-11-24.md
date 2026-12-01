# M4.3/candidate-01：五步有序复验（含真实 daemon，DeepSeek）

2026-11-24，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 2cd723e7-41b9-42d6-b718-6724b16ccb6a）。

对象：[GPT 的有序复验核对与停库修复](codex-ordered-recheck-2026-11-24.md)。本轮使用其提供的修正入口，按 migration → frontend → targeted → full → daemon 顺序执行，轮次 ds-c01-ordered-02，北京时间 13:11 启动（已过 09:00 窗口）。

## 结论

**五步全部通过，exit 0。** 上一轮的 daemon 缺口已补齐，停库超时问题经修正入口解决。

| 步骤 | 退出 | 结果 |
|---|---|---|
| migration | 0 | 0007 → 0006 → 0007，旧行保留、Retry-After 回填 |
| frontend | 0 / 0 / 0 / 0 / 0 | openapi、generate-api、lint、test(15)、build |
| targeted | 0 | **105 passed**，0 失败 0 错误 0 跳过 |
| full | 0 / 0 / 0 / 0 / 0 | ruff、format、mypy、orm、**579 passed** |
| **daemon** | **0** | 真实 Dagster 双运行，run ID 均 SUCCESS |

零漂移：实现 **18/18**、源 **171/171**；五步各自 source-before 与 source-after 均相同。

## 一、停库修复：我的诊断被证实

上一轮我判断「pg_ctl -m smart 等待残留连接超时，服务器其实已正常关闭」。GPT 用检查点数据证实：

| 指标 | 值 |
|---|---|
| 检查点耗时 | 29.776 秒 |
| 其中同步 | 28.480 秒 |
| 检查点文件数 | 37,862 |
| 旧等待上限 | 25 秒 |

**我的推断方向正确，但量化依据不足** —— 我只看到「超时后实际已关闭」，没有定位到检查点耗时。GPT 的 29.776 秒来自 PostgreSQL 日志，这才是根因证据。

**本轮实测再次印证**：新入口 60 秒上限下，我的停库实际耗时 **31.314 秒** —— 超过旧上限 25 秒、在新上限内；pg-stop.log 显示「等待服务器进程关闭 …… 完成 / 服务器进程已经关闭」。

GPT 的回放夹具也复现完整：旧 25 秒超时失败、新 60 秒通过、有其他客户端时仍正确拒绝停库。

## 二、真实 daemon 与 run ID 关联

daemon-sql.json（在停库前以只读事务留存）：

| 项 | 值 |
|---|---|
| 迁移版本 | 0007_acquisition_schedule |
| 事务只读 | true |
| 当天检查 | 尝试 aa730674…，succeeded，run 9e1a75a6-f9e6-4ddc-9712-8126bb4e2703 |
| 显式获取 | 尝试 5d6becba…，succeeded，run ff54d9cf-9fdd-4cb2-9576-d0025e215390 |
| Dagster 状态 | 两个 run 均 **SUCCESS** |
| 幂等键 | daily/2026-11-24，outcome=changed，checkpoint 1 |

两个 run ID 不同且分别绑定到检查与获取尝试，与 Dagster 实例记录交叉一致。

## 三、固定原件与副作用

| 项 | 实测 |
|---|---|
| 快照字节 | **93,502** |
| 快照 SHA-256 | 6fb3e7bb21fa8c90f18786aeedb5eacdeabf91ccebbadf067149f127091af0e6 |
| 与开发记录 | 一致 |
| 版本数 | **1** |
| 加工 / 发布 / 派生发布 | **0 / 0 / 0** |

即：真实轮次只产生一次日检查、一个固定版本，无自动加工、无自动发布、无派生发布。

## 四、八项必测覆盖

| 必测项 | 本轮依据 |
|---|---|
| dagster_daemon_restart | 真实 daemon 两次运行、run ID 不同、均 SUCCESS |
| daily_and_explicit_queue | daily/2026-11-24 幂等键、仅 1 次检查、显式获取独立成队 |
| source_backoff_and_retries | targeted 105 项含调度用例 |
| lease_recovery_and_cancellation | 同上 |
| fixed_cas_and_delivery | 快照 SHA 匹配、1 版本 0 发布 |
| backend_regression | 579 passed |
| migration_round_trip | 0007→0006→0007 通过 |
| frontend_contract | 五命令全 0，重生成契约与候选一致 |

## 五、收尾

| 项 | 实测 |
|---|---|
| 55433 | 无 listener、无 postmaster.pid、postgres 进程 0、磁盘 shut down |
| daemon 进程 | 0 |
| **55432** | in production，**未受影响** |
| HEAD / 暂存 | 未变 / 空 |

## 六、门禁与身份

- 产品任务卡：**revision 69，M4.3 awaiting_glm，test.status=not run，replacement_authorization=null**。
- 本轮为**技术复验**，不改变门禁。正式独立验收仍需 GLM 实测，或用户**针对本候选**的明确指定。
- 执行者为原生会话 2cd723e7 的实际模型 deepseek-v4.1-flash。

## 七、仍未覆盖

- **真实 Roboflow 导出链路**：测试库无 KEI_ROBOFLOW_API_KEY，真实轮次用官方公开源（gov.uk），RF 发现与显式导出由受控用例覆盖。该缺口自 M4.3 首次验收起一直存在，未因本轮改变。
- 生产权限、在线写入协调、异机恢复随 M7。

## 八、证据位置

| 内容 | 路径 |
|---|---|
| 运行日志 | .tmp/m42b-c04-ds-20261118/m43-ordered-02/run.log |
| 控制与停库 | .tmp/m43-ordered-review-20261124/ds-c01-ordered-02-control/（lifecycle.json、daemon-sql.json、pg-stop.log） |
| 五步证据 | .tmp/m43-development-20261122/checks/{migration,frontend,targeted,full,daemon}-ds-c01-ordered-02/ |
| 入口与回放 | .tmp/m43-ordered-review-20261124/（run-checks.ps1、stop-fixture/、verification.json） |
