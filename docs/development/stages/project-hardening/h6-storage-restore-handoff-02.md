# H6 存储恢复补强与独立复验

2026-11-20，GPT Codex。`H6/storage-restore-02` 开发自检通过，待 GLM 独立复验。本轮用已验收的 H4 固定源码，把真实迁移记录纳入 PostgreSQL 与 CAS 成对恢复演练。原候选和 DeepSeek 两轮实测证据保留。[H6 约束](spec.md#h6后续阶段的设计约束) · [原交接](h6-storage-restore-handoff.md) · [DeepSeek 原报告](h6-storage-restore-deepseek-test-2026-11-20.md)

## DeepSeek 报告复核

- 原生 DSH 会话 `e5ac10a2-b7a1-4108-95c7-37bfb7d1b89a` 的实际模型为 `deepseek-v4.1-flash`，未参与 H6 开发。原生序号 730、811 确认两轮演练均退出 0。运行目录虽以 `glm-` 开头，执行者以原生会话为准。用户的测试指令授权实跑，正式替代 GLM 的决定尚无记录。
- 核对了 24 个固定成员、3 项前序引用，以及 H4 冻结源和运行副本各 192 个文件。两轮分别复算两个 dump 与共 12 个 CAS 对象，确认备份覆盖、旧包原摘要下载、撤回和损坏拒绝、清理和新租约。采纳这些技术实测结果。
- 原生序号 802、820 的 16 表公共数据指纹夹住第二轮。冻结脚本自身对两轮各做了 15 表前后对照。原停库前的 8 条活动记录包含全部进程类型，未单独统计客户端。本轮按 `backend_type` 实测为 8 个 PostgreSQL 后台进程、0 个其他客户端。[PostgreSQL 活动统计](https://www.postgresql.org/docs/18/monitoring-stats.html#MONITORING-PG-STAT-ACTIVITY-VIEW)

## 本轮开发与实测

原 `pg_restore --list` 有 15 条表数据记录，缺 `alembic_version`。新脚本在一次性 schema 中调用 H4 固定的 Alembic 迁移入口，使用 PostgreSQL `search_path` 将应用与迁移限定到该 schema。`pg_restore --list` 与导出的版本表数据确认归档含第 16 张表和 `0005_official_acquisition`。空 schema 恢复后，再次执行 `alembic upgrade head` 成功，版本及 16 张表的行内容摘要均与备份前一致。[Alembic 迁移接口](https://alembic.sqlalchemy.org/en/latest/api/commands.html#alembic.command.upgrade) · [PostgreSQL 恢复选项](https://www.postgresql.org/docs/18/app-pgrestore.html)

| 检查 | GPT 开发自检 |
|---|---|
| 成对备份和恢复 | `pg_dump`、`pg_restore`、完整演练均退出 0。6 个 CAS 对象、9,134 B，校验路径、大小和摘要。 |
| 旧发布和撤回 | 仅恢复元数据返回 409。补齐 CAS 后 v1 返回 200、4,220 B，原摘要及 ZIP 清单匹配。损坏副本和已撤回 v2 均返回 409，修复损坏副本后下载恢复。 |
| 拒绝错误入口 | 缺测试配置、指定两个冻结候选目录、指定 H6 根目录四条命令均退出 1，未开始备份。 |
| 清理与保护 | 测试库 `public` 的 16 表指纹前后一致，其迁移版本仍为 `0006_roboflow_export_state`。临时 schema、工作目录、其他客户端和测试租约均无残留，取得新租约后停回离线。Ruff 检查与格式校验通过。 |

演练覆盖合成发布在同一测试库的空 schema 恢复。在线写入协调、生产角色和权限、异机整库恢复、Roboflow 获取快照及恢复时限仍待实测。浏览器验收不适用，本轮改动限于恢复演练脚本。

## 固定候选与复验

候选在 `.tmp/project-hardening-h6/candidate-02/`，清单为 `manifest.json`。开发会话 `01a1ef29-1b07-7630-be27-74f61da1aa81`，`gpt-6.2-sol`。自检日志、归档及对照证据在 `.tmp/project-hardening-h6/dev-run-02/` 与同级 `gpt-review-2026-11-20/`。产品实现范围为空。

1. 核对新清单和成员摘要。按[原交接](h6-storage-restore-handoff.md#glm-独立复验)核实隔离实例、准备私有测试配置和新输出目录，将执行命令中的 `candidate-01/restore-drill.py` 换为 `candidate-02/restore-drill.py`。
2. 复跑完整演练和错误入口检查，核对 `result.json` 中备份前、恢复后、再次升级后三次迁移版本，以及数据库和 CAS 指纹。用 `pg_restore --list` 核验 16 个表数据项，检查 `alembic_version` 随归档保存。核实旧包下载、拒绝状态和临时目录清理，确认 `public` 未漂移、租约已释放。
3. 归档退出码、结果、运行前后摘要和实际模型会话。由 GLM 完成独立实测后交 GPT 复核。
