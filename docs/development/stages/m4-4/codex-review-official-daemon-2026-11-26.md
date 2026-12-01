# M4.4 candidate-02 官方源调度复核

2026-11-26，GPT Codex。采纳 DeepSeek 的官方真实调度、固定获取和 CAS 证据。开发复验启用独立测试 schema，正式 GLM 实测与双轴审查仍待执行。[DeepSeek 原报告](deepseek-official-daemon-2026-11-26.md) · [GLM 待测报告](glm-test-report-candidate-02-2026-11-25.md)

## DeepSeek 原始证据

- 原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e` 第 35 轮由 `deepseek-v4.1-flash` 执行。序号 10598 提交实际命令，10621 的任务退出码为 0，10638 保存了按订阅和资产查询的计数。10:44 是更正报告及确认窗口的时间，实跑于北京时间 10:46:02 开始，10:47:33 结束。
- 日检查 run `d1312647-b360-4864-b3c7-1f97283caba6` 和重启后的获取 run `ffff524e-a776-4ae1-b685-54bb40d722f7` 均在 Dagster 本地运行库中显示 `SUCCESS`。对照受保护 55433 上的只读查询，本订阅关联 1 次日检查、1 个获取任务和 1 个资产版本。首个 run 的两条检查尝试分属两条订阅。共享 schema 的 12 个版本和 4 条发布事件为累计值。
- 检查快照、获取版本与 CAS 文件均为 93,502 字节，SHA-256 为 `6fb3e7bb21fa8c90f18786aeedb5eacdeabf91ccebbadf067149f127091af0e6`，与 `daemon-m44-development-01` 的实物一致。该资产版本的加工和发布记录均为 0。
- Standards 的更正为 8 项有逻辑摘录、19 项有模式扫描、2 项生成物仅有摘要。完整审查仍缺证据。代码与锁范围更正一致，`publish()` 先锁来源再锁版本，`withdraw()` 只锁版本。[上一轮矩阵复核](codex-review-full-matrix-2026-11-26.md)

## 调度验收入口修整

先前待测入口在共享测试 schema 执行 `TRUNCATE`。DeepSeek 的补测保留了共享数据，首轮 daemon 同时处理了既有订阅。新入口复用 H6 的实例核验和租约，创建每轮私有 schema，将原 Dagster 夹具的连接搜索路径限定到该 schema。轮后按运行、检查、订阅、任务和版本关联核对结果，删除本轮 schema 并验证 `public` 各表的行数和摘要。复用现有 Dagster、Psycopg 和 PostgreSQL 的 schema 行为。[Dagster](https://github.com/dagster-io/dagster) · [Psycopg](https://github.com/psycopg/psycopg) · [PostgreSQL 18 schema](https://www.postgresql.org/docs/18/ddl-schemas.html#DDL-SCHEMAS-PATH)

开发实测 `gpt-private-01` 在北京时间 11:04 和 11:05 完成两次实际运行，run 分别为 `8c90949f-2d30-4555-a045-f62a79313afb` 和 `ba351a8d-4a50-43c1-b779-aab6eff731b9`。本轮只有 1 次日检查和 1 次获取，原件字节及 SHA-256 与 DeepSeek 轮一致。私有 schema 已清理，`public` 的 16 张表前后摘要一致，含原有 12 个版本及 4 条发布事件。开发实测和原轮只读复查均核实 `55433/kei_curator_test` 的实例 ID `7708048035022225280`，停库退出 0，磁盘状态 `shut down`，55432 的监听快照前后一致。

候选的 179 项源码、29 项实现和 17 项冻结证据均与清单相符。新入口位于 E 盘 `.tmp/m44-official-daemon-tools-20261126/`，接续实测按 GLM 待测报告使用新轮名。

| 证据 | E 盘项目内路径 |
|---|---|
| DeepSeek 原生轮次摘要、磁盘复算和只读 SQL | `.tmp/m44-official-daemon-review-20261126/` 下的 `dsh-turn-35.json`、`disk-evidence.json`、`deepseek-readonly-sql.json` |
| 开发实测、既有表指纹和停库 | `.tmp/m44-official-daemon-tools-20261126/gpt-private-01/` 下的 `daemon-sql.json`、`public-tables.json`、`lifecycle.json` |
| 只读复查停库 | `.tmp/m44-official-daemon-review-20261126/replay-control/lifecycle.json` |

## 当前门禁

`M4.4/candidate-02` 处于 `awaiting_glm`。DeepSeek 的已核实执行作为本候选补充证据。正式验收仍由 GLM 对同一快照完成七项矩阵、实际 DSH 交互及完整双轴审查，随后由 GPT 复核。[当前任务](../../../collaboration/current-state.md#当前产品任务)
