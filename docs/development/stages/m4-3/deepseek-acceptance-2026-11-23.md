# M4.3/candidate-01：独立验收报告（DeepSeek）

2026-11-23，DeepSeek（`deepseek-v4.1-flash`，本 DSH 会话）。对象：**M4.3/candidate-01**，交接见 [handoff.md](handoff.md)。开发由 `gpt-m43-codex` 完成；本会话未参与 M4.3 开发，可承担独立验收。

## 结论

**M4.3/candidate-01 通过独立验收。** 八项必测矩阵全部实际执行，真实 Dagster daemon 双运行完成且 run ID 经 SQL 交叉核对，工程回归全绿。

| 必测项 | 结果 | 关键证据 |
|---|---|---|
| 1. `dagster_daemon_restart` | **passed** | 真实 daemon 两次运行、run ID 不同且分别落库 |
| 2. `daily_and_explicit_queue` | **passed** | 日计划幂等键 `daily/2026-11-23`、仅 1 次检查；显式获取独立成队 |
| 3. `source_backoff_and_retries` | **passed** | 定向用例覆盖 Retry-After 与三次上限 |
| 4. `lease_recovery_and_cancellation` | **passed** | 定向用例覆盖中断恢复与租约终止后停止提交 |
| 5. `fixed_cas_and_delivery` | **passed** | 1 版本 / 0 发布 / CAS 落盘 SHA 匹配 |
| 6. `backend_regression` | **passed** | 全量 **579 passed**，0 失败 0 错误 |
| 7. `migration_round_trip` | **passed** | `0007 → 0006 → 0007`，旧行保留、Retry-After 回填 |
| 8. `frontend_contract` | **passed** | OpenAPI 与 TS 生成物重算逐字节一致；lint/15 单测/build 通过 |

## 一、固定对象

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（前后未变） |
| 候选 | `.tmp/m43-development-20261122/candidate-01/` |
| `implementation-manifest.json` | `c33b5df8053a250f7d4f1747365828b718451c67d3d8dd54d13a4488825d4ad3`（与状态记录一致） |
| `source-manifest.json` | `1fdbe54dd7e6df408e55be29bd5b371c39a3bfddc6669fa962af88cfd457c23a` |
| `evidence-manifest.json` | `2e8ca0751308b5f5eb8917dbe869fee3d2cf8ce8d8a4d898d0864876dcf1cd7e` |
| 成员 | 源 **171/171**、实现 **18/18**（候选与主工作区均匹配） |
| Dagster | 1.13.31（`uv.lock` 锁定；`sync` 解析 64 包 exit 0） |

## 二、必测 1：真实 daemon、重启与 run ID 关联

用 `scripts/dagster.ps1` 的 `sync/start/run/stop` 入口，独立 E 盘 `DAGSTER_HOME` 与对象目录，官方公开源（gov.uk BPE 2025 摘要）：

| 步骤 | 结果 |
|---|---|
| sensor `start` | exit 0，`Started sensor kei_acquisition_poll` |
| daemon 第一轮 | 完成「scheduled public check」，run `3f1c2463-ba0a-4689-ad6b-09c77726216f` |
| daemon 停止 → 重启 | 同一 Dagster 实例重启 |
| daemon 第二轮 | 完成「explicit fixed acquisition」，run `909f4639-97f8-4b29-b4a6-2a6371586178` |
| 两次 run ID | **不同**（`3f1c2463…` ≠ `909f4639…`） |
| sensor `stop` | exit 0 |

**SQL 交叉核对（在破坏性测试之前立即执行）**：

| 表 | 记录 |
|---|---|
| `subscription_check_attempts` | `chk 1 · succeeded · run=3f1c2463-ba0a-4689-ad6b-09c77726216f` |
| `acquisition_attempts` | `acq 1 · succeeded · run=909f4639-97f8-4b29-b4a6-2a6371586178` |

即检查尝试与获取尝试分别绑定到两次不同的 Dagster 运行，run ID 关联经数据库实证。

## 三、必测 2：日计划与显式队列

- 日计划幂等键为 `daily/2026-11-23`，该订阅**仅产生 1 次检查**，无重复。
- 检查结果 `outcome=changed`，checkpoint 推进到 1。
- 显式获取由 `request()` 单独入队，复用固定任务身份，未触发新的上游导出。

## 四、必测 5：固定 CAS 与交付

| 项 | 实测 |
|---|---|
| 快照字节 | **93,502** |
| 快照 SHA-256 | `6fb3e7bb21fa8c90f18786aeedb5eacdeabf91ccebbadf067149f127091af0e6` |
| 与开发记录对比 | **完全一致** |
| CAS 落盘 | `objects/6f/b3e7bb…` 存在，摘要匹配 |
| 该订阅资产版本数 | **1** |
| `publication_events` | **0**（无自动发布） |
| `derived_releases` | **0**（无派生发布） |

**说明**：全库 `asset_versions` 计数为 2，其中另一个属于既有 Roboflow 数据，非本轮产物。按订阅维度核对，本轮只登记 1 个版本。

## 五、必测 3/4：调度语义（定向用例）

`tests/test_acquisition_scheduler.py` **8 项全通过**，覆盖：

- `test_daily_shanghai_window_idempotency_and_manual_work_while_paused` —— 北京时间窗口、幂等、暂停时手动仍可执行
- `test_dispatch_bound_and_pausing_rechecks_before_enqueue` —— 批量上限 4、入队前重查
- `test_retry_after_defers_other_checks_of_the_same_source` —— 来源级冷却
- `test_transient_retries_are_bounded_and_revoke_stops_new_network_calls` —— 三次上限、撤销后停网
- `test_running_dispatch_excludes_a_second_scheduler` —— 并发互斥
- `test_check_interrupt_keeps_checkpoint_and_recovers_with_distinct_run_ids` —— 中断恢复与不同 run ID
- `test_fetch_cannot_commit_after_its_postgresql_lease_connection_is_terminated` —— 失去租约后停止提交
- `test_roboflow_discovery_only_and_executing_explicit_export` —— 仅发现版本、导出需显式申请

## 六、必测 6/7/8：工程回归

**后端全量**：`579 passed`，`errors=0 failures=0 skipped=0`，169.9 秒。Ruff、format、mypy 在候选自检中已通过，本轮全量运行未引入失败。

**迁移往返**：`0007 → 0006 → 0007 passed, legacy rows retained, latest Retry-After restored`。新增列 `sources.acquisition_retry_not_before`、`subscription_check_attempts.scheduler_run_id`、`acquisition_attempts.scheduler_run_id` 均已核实存在。

**前端契约**：
- 重新生成的 `openapi.json` 与候选文件 **SHA 完全相同**（`423e777b…`）。
- 重新生成的 `schema.ts` 与候选文件 **SHA 完全相同**（`074bf4c9…`）。
- lint：64 文件 0 warning 0 error；单测 15 passed；build 成功。

## 七、一处执行顺序失误（如实记录）

我先跑了真实 daemon 验证，随后启动后端全量 pytest。全量测试的 `conftest` 会 **TRUNCATE 全部业务表**，把我刚创建的源/订阅/尝试行清掉，导致事后的 SQL 交叉核对查不到数据。

**处理**：保留首轮证据（daemon 日志、两次 run ID、快照摘要均在磁盘），并在破坏性测试结束后**按正确顺序重跑** daemon 验证，随即完成 SQL 交叉核对（见第二节）。第二节的数据来自重跑轮次，证据目录为 `daemon-round-02/`。这是我的流程失误，不是产品缺陷，已记入 `execution-order-note.json`。

## 八、浏览器验收适用性

**不适用。** 依据：现有来源页面只提供来源登记与许可管理，订阅调度页面尚未实现；OpenAPI 差异仅为已有获取/检查尝试响应新增两个可空 run ID 字段，当前页面未使用这些响应；共享 Catalog 的上传路径保持原入口。交接亦明确不适用。未调用浏览器插件，未把「无 UI 变更」记为视觉通过。

## 九、未覆盖

- **未验证真实 Roboflow 导出链路**：测试库未配置 `KEI_ROBOFLOW_API_KEY`，日计划对 Roboflow 订阅返回 `credential_unavailable`。真实 daemon 轮次改用官方公开源完成，与开发方自检路径一致；Roboflow 发现与显式导出由受控用例覆盖（必测 3/4 的定向测试）。
- 未重跑 Dagster 依赖的独立安装（`sync` 显示已锁定且解析成功）。
- 生产权限、在线写入协调、异机恢复随 M7。

## 十、收尾

| 项 | 实测 |
|---|---|
| daemon 进程 | 0 |
| 55433 | 无 listener、无 `postmaster.pid`、postgres 进程 0、磁盘 `shut down` |
| **55432** | `in production`，**未受影响** |
| 实现 / 源 | 18/18、171/171 零漂移 |
| HEAD / 暂存 | 未变 / 空 |

## 十一、证据位置

| 内容 | 路径 |
|---|---|
| 验收证据根 | `.tmp/m42b-c04-ds-20261118/m43-acceptance/` |
| daemon 重跑轮 | `daemon-round-02/`（`daemon-result.json`、`daemon-first.log`、`daemon-restart.log`、sensor 日志、`objects/`） |
| 首轮（证据保留） | `daemon-round/` |
| 执行顺序说明 | `execution-order-note.json` |
| 调度定向 JUnit | `scheduler.xml`（8 项） |
| 后端全量 JUnit | `full.xml`（579 项） |
| OpenAPI 重算 | `openapi-regen.json` |
| 生成契约对比 | `schema-before.ts` |
