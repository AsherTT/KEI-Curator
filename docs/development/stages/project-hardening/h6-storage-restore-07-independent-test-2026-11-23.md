# H6/storage-restore-07：独立复验报告（DeepSeek）

2026-11-23，DeepSeek（`deepseek-v4.1-flash`，本 DSH 会话）。对象：**H6/storage-restore-07**，交接见 [h6-storage-restore-handoff-07.md](h6-storage-restore-handoff-07.md)。开发与自检由 GPT-6.2-Sol 执行；本会话未参与 H6 开发，亦未参与候选 04/05/06 的验收，可承担独立复验。

## 结论

**candidate-07 通过独立复验。** 中文调用环境下四个探针按序跑完，候选 06 的身份误报被复现，候选 07 的修复被验证，环境原值完整恢复。

| 交接要求 | 结果 |
|---|---|
| 1. 核对 manifest、分支、HEAD 与固定成员 | **passed**（34/34） |
| 2. 四个探针按序执行并分别保存 | **passed** |
| 3. 核对身份误报/正确拒绝/环境原值/完整恢复/四项异常 | **passed** |
| 4. 复算摘要、55433 正常离线 | **passed** |

## 一、固定对象

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（前后未变） |
| 候选 | `.tmp/project-hardening-h6/candidate-07/` |
| `manifest.json` SHA-256 | `d02715f5a220b083641246d9167fda31d1a00eb8963b4e254c652dc3ca74d5f7`（与状态记录一致） |
| 成员 | **34/34 逐字节匹配**（测试前后各一次） |
| `changed_product_files` | `[]`（纯演练入口维护） |
| 相对候选 06 的差异 | 仅 `run-restore-roboflow.ps1`：`c47dca41…` → `3bd101b7…`；`check-refusals.ps1` **未变**（`65c23ea0…`） |

**改动内容**（我实际读的 diff）：只把 `Get-TestClusterState` 里调用 `pg_controldata` 的那一步包进 `Invoke-WithPreservedEnvironment -Names @('LC_ALL')`，在块内临时设 `$env:LC_ALL = 'C'`；同时把 `Invoke-WithPreservedEnvironment` 的参数化从固定变量表改为可传 `-Names`。没有放宽身份校验，也没有改错误处理分支。

## 二、探针前提的自我验证

探针脚本第 54–56 行先断言**本机控制数据确实是本地化输出**（含正确 system id，且不出现英文 `^Database system identifier:`），否则直接抛错。我实测确认本机 `pg_controldata` 未设区域变量时输出中文（`数据库系统标识符: …7708048035022225280`、`数据库集群状态: 关闭`），因此该前提成立，红绿对照有意义。

## 三、四个探针（我实际执行）

| # | 命令 | 退出 | 关键结果 |
|---|---|---|---|
| 1 | `-Candidate 06 -Scenario occupied` | 0 | 入口 exit **1**；报 **`The data directory does not contain the expected test cluster.`**（身份误报复现）；15 项变量**零变化** |
| 2 | `-Candidate 07 -Scenario occupied` | 0 | 入口 exit **1**；报 **`occupied`**（正确拒绝）；15 项**零变化**；未发启停 |
| 3 | `-Candidate 07 -Scenario refusals-preflight` | 0 | 前置检查拒绝（`preflight rejected`）；15 项**零变化** |
| 4 | `-Candidate 07 -Scenario integration` | 0 | 两入口 exit 0；15 项**零变化**；完整启停成功 |

**探针 1 与 2 的对照正是本候选要证明的点**：同一份中文控制数据下，候选 06 把「读不懂英文标签」误报成「数据目录身份不符」，候选 07 正确读到身份后按预期以「占用」拒绝。

## 四、环境原值恢复（15 项）

探针种子含 15 项：`KEI_TEST_DATABASE_URL`、`KEI_TEST_DATABASE_SYSTEM_ID`、`KEI_TEST_STORAGE_ROOT`、`KEI_TEST_RUN_CONTEXT`、`KEI_TEST_ENV_FILE`、`KEI_DATABASE_URL`、`KEI_STORAGE_ROOT`、`KEI_ROBOFLOW_API_KEY`、`PYTHONPATH`、`PYTHONUTF8`、`PYTHONDONTWRITEBYTECODE`、`TEMP`、`TMP`、**`LC_ALL`**、**`LANG`**。四个探针的 `differences` **均为空**。

**针对性补充验证**（我另写的一次性探针）：在 `LC_ALL` **原本未设置**、`LANG` **为空字符串**的调用进程里执行候选 07 入口（模拟占用使其拒绝），退出后：

| 变量 | 执行前 | 执行后 | 结论 |
|---|---|---|---|
| `LC_ALL` | 未设置（`null`） | 未设置（`null`） | **正确保持未设置**，未被写成 `C` 残留 |
| `LANG` | `''` | `''` | **正确保持空值** |

这直接验证了交接所述「原先未设置的 `LC_ALL` 与空的 `LANG` 均正确保留」，也排除了「临时设 `LC_ALL` 却泄漏到调用者」的风险。

## 五、完整成对恢复（探针 4 实测）

`lifecycle.json` 全绿：

| 检查 | 值 |
|---|---|
| `cluster_before` / `cluster_after` | `shut down` / `shut down` |
| `test_config` / `verify_inputs` | 0 / 0 |
| `start` / `drill` / `stop` | 0 / 0 / 0 |
| `post_start` | `other_clients=0`、`other_test_locks=0`、`h6_rf_schemas=[]` |
| 集群归属 | `kei_h6_3d2bc33e62d9415b`，PID 151440 |
| 前后监听 | `protected=[]`、`test=[]` |
| 错误字段 | `error`/`shutdown_error`/`resource_error` 均未出现 |

**演练数据复算**（`result.json`）：

| 项 | 实测 |
|---|---|
| `dump_table_data` | **16 张表**（含 `alembic_version`） |
| CAS 对象 | **2 个**：`5187da50…`(2,652,645B)、`56829da3…`(23,872B)，**落盘 SHA 实测匹配** |
| ZIP 成员 | **110**（ZipFile 实测 `Entries.Count=110`） |
| 迁移版本 | 备份前/恢复后/升级后均为 `0006_roboflow_export_state` |
| 恢复期上游调用 | `export_endpoint=0`、`download=0` |
| 缺件恢复 | 两处均 `snapshot_unavailable`、`asset_version_id=null` |
| 补齐后 | `succeeded`，`asset_version_id=e6d876a5…` |
| 幂等复用 | 重复申请 HTTP **200**，`asset_version_rows=1`，全表指纹未变 |
| legacy 四表 | 均 **0 行** |
| public 指纹 | `public_fingerprints_unchanged=true` |
| 临时资源 | 两个 `h6_rf_*` schema 已删、`scratch_removed=true` |

## 六、四项异常

| 异常 | 结果 |
|---|---|
| 已启动实例 | 入口 exit 1，原实例 PID **62080 未变** |
| 归属标记不符 | 报 `The test lease or startup ownership could not be verified.`，原实例保留 |
| 仍有客户端 | `other_clients=1` 时拒绝，报 `Other clients or test locks are present. The test instance was left running.` |
| 客户端退出后 | `stop=0`、`status_after_stop=3`、`cluster_after=shut down` |
| 受控启动后失败 | 入口 exit **1**，`stop=0`（正常停库） |
| 异常入口整体 | `client_exit=0`，`listeners_after` 两端口均空 |

## 七、收尾

| 项 | 实测 |
|---|---|
| 55433 TCP | 无 listener |
| `postmaster.pid` | 不存在 |
| postgres 进程 | 0 |
| 磁盘状态 | 中文原生输出「关闭」；系统标识符 `7708048035022225280` |
| **55432** | 实例 ID `7705865858197347132`，`in production` —— **未受影响** |
| HEAD / 暂存 | 未变 / 空 |

**零漂移**：全部探针结束后 manifest 仍为 `d02715f5…`，34/34 成员逐字节匹配，`run-restore-roboflow.ps1` 仍为 `3bd101b7…`。

## 八、浏览器验收适用性

**不适用。** 依据：`changed_product_files` 为**空**，仅改一个 PowerShell 演练入口的控制数据读取方式，无 UI、路由、接口字段或前端组件变化；交接亦明确「本轮为本机演练入口维护，浏览器验收不适用」。故未调用浏览器插件，也不把「无 UI 变更」包装成视觉通过。

## 九、未覆盖

- 未重跑候选 04 的成对恢复内容本身（已由 [候选 04 最终复核](h6-storage-restore-04-final-review.md)验收）；本次演练重新核对了同两个 CAS 对象与 16 表归档。
- 未验证生产权限、在线写入协调、异机恢复与恢复时限（按 [Spec 约束](spec.md#h6后续阶段的设计约束)随 M7）。
- 未修改候选脚本；全部探针按交接原样执行，未再加外部区域变量——这正是本候选要消除的依赖。

## 十、证据位置

| 内容 | 路径 |
|---|---|
| 本轮证据根 | `.tmp/m42b-c04-ds-20261118/h6-c07-independent/` |
| 探针 1（c06 身份误报） | `gpt-rf-07-development-2026-11-23/caller-06-occupied-7e491142…/verification.json` |
| 探针 2（c07 正确拒绝） | `…/caller-07-occupied-050c13a5…/verification.json` |
| 探针 3（preflight） | `…/caller-07-refusals-preflight-cdb7dd17…/verification.json` |
| 探针 4（完整启停） | `…/caller-07-integration-8c22c70f…/verification.json` |
| 完整演练数据 | `.tmp/project-hardening-h6/roboflow-guarded-3d2bc33e62d9415b/`（`result.json`、`backup/`、日志） |
| 演练控制记录 | 同级 `roboflow-guarded-3d2bc33e62d9415b-control/lifecycle.json` |
| 四项异常记录 | `.tmp/project-hardening-h6/roboflow-refusals-78f9186d1d084175/` |
| 环境恢复补充探针 | `h6-c07-independent/preserve-check.ps1` 及其输出 |
