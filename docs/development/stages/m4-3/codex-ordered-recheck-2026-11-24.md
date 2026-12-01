# M4.3 有序复验核对与停库修复

2026-11-24，GPT Codex。固定候选 `M4.3/candidate-01`。171 个源、18 个实现变更与 46 个开发证据成员复算一致。[固定交接](handoff.md) · [DeepSeek 原报告](deepseek-ordered-recheck-2026-11-24.md)

- DeepSeek 原生 DSH 会话 `2cd723e7-41b9-42d6-b718-6724b16ccb6a` 的 `ds-c01-recheck-01` 按序完成迁移、前端、后端定向 105 项和全量 579 项。命令退出、JUnit 与前后源码摘要均核对。该轮在北京时间 02:27 启动，daemon 未执行。更正后的旧验收回执根状态已为 `superseded`。
- DeepSeek 的包装器退出 1 时，停库前探针记录其他客户端和测试锁均为 0。数据库收到 smart 停库请求约 10 毫秒后进入关库检查点，检查点耗时 29.776 秒，其中同步耗时 28.480 秒。原等待上限为 25 秒，包装器退出后数据库才完成正常停库。日志支持检查点超时的判断。PostgreSQL 文档说明等待超时后，后台操作可能继续完成。[PostgreSQL 18 停库与等待](https://www.postgresql.org/docs/18/app-pg-ctl.html)
- 独立的 M4.3 测试入口将 smart 停库等待改为 60 秒，保留实例身份、PID、其他客户端及租约检查。在 29.776 秒的回放中，旧入口超时，新入口通过，有其他客户端的场景仍拒绝停库。新入口也会在开库前拒绝错误的步骤顺序。
- GPT 开发方轮次 `gpt-ordered-01` 再跑全量 579 项，随后于 13:04 至 13:05 实跑 Dagster。当天检查和重启后的显式获取各有一个成功运行。在同一受保护测试实例正常停库前，用只读 SQL 留存尝试与运行 ID 的关联，并与 Dagster 实例记录交叉核对。固定官方源快照为 93,502 字节，登记一个版本，加工、发布和派生发布均为零。正常停库实测等待 28.551 秒，`pg_ctl` 退出 0，55433 已离线。

| GPT 实测关联 | Dagster run ID |
|---|---|
| 当天检查 | `5dfded4c-bbf5-4bdf-a889-b9570a59ba45` |
| 重启后显式获取 | `3114fc29-bfd7-4f24-b8f8-3875938279a4` |

## 独立复验入口

沿用固定交接的八项矩阵。使用新轮次名从项目根目录运行，真实 daemon 需要北京时间 09:00 后。入口在迁移和全量测试之后运行 daemon，并在停库前保存 `daemon-sql.json`。测试目标仍为受保护的 55433；真实上游为官方公开源，Roboflow 走受控用例。

```powershell
& ./.tmp/m43-ordered-review-20261124/run-checks.ps1 -Round glm-c01-02 -Steps migration,frontend,targeted,full,daemon
```

验收入口、原生记录核对、停库回放及 SQL 证据在 E 盘项目 `.tmp/m43-ordered-review-20261124/`，索引为 `verification.json`。本轮保留为技术实测与开发补证，正式独立验收见产品任务卡。[当前状态](../../../collaboration/current-state.md#当前产品任务)
