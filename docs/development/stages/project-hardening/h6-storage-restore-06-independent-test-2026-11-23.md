# H6/storage-restore-06：独立复验报告（DeepSeek）

2026-11-23，DeepSeek（`deepseek-v4.1-flash`，本 DSH 会话）。对象：**H6/storage-restore-06**，交接见 [h6-storage-restore-handoff-06.md](h6-storage-restore-handoff-06.md)。开发与自检由 GPT-6.2-Sol 执行；本会话未参与 H6 任何开发，亦未参与候选 04/05 的验收，可承担独立复验。

## 结论

**candidate-06 通过独立复验。** 交接四项要求全部实际执行；四个探针按顺序跑完，候选 05 的缺陷复现，候选 06 的环境恢复与完整演练均通过。

| 交接要求 | 结果 |
|---|---|
| 1. 核对 manifest、分支与 HEAD，复算固定成员 | **passed**（33/33） |
| 2. 四个探针（05 occupied / 06 occupied / refusals-preflight / integration） | **passed** |
| 3. 核对完整恢复、四项异常与收尾 | **passed** |
| 4. 复算摘要、55433 停回离线 | **passed** |

## 一、固定对象

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（前后未变） |
| 候选 | `.tmp/project-hardening-h6/candidate-06/` |
| `manifest.json` SHA-256 | `faae66616a3530bf81583738fb6615a5e2a4fbf70fe2d4d366584aed6a56f74d`（与交接一致） |
| 成员 | **33/33 逐字节匹配**（测试前后各一次） |
| `changed_product_files` | `[]`（纯本机演练入口维护，无产品代码变更） |
| PowerShell | 7.6.9（与开发记录一致） |
| 两个入口摘要 | `run-restore-roboflow.ps1` = `c47dca41…`、`check-refusals.ps1` = `65c23ea0…`，与 `controls-and-syntax.json` 一致 |

## 二、一处执行环境差异（非候选缺陷）

按交接原样执行第一条探针时，脚本在启动前的检查处报 `The data directory does not contain the expected test cluster.`。

**根因**：本机 `pg_controldata` 输出为**本地化中文**（`数据库系统标识符:` / `数据库集群状态:`），而候选脚本用英文标签正则匹配：

```powershell
$disk -match '^Database system identifier:\s+7708048035022225280\s*$'
$line = $disk | Where-Object { $_ -match '^Database cluster state:' }
```

实测确认：未设区域变量时两条正则均不匹配；设 `LC_ALL=C` 后 `pg_controldata` 输出英文，匹配正常。

**处理**：我在探针调用外层加 `$env:LC_ALL='C'; $env:LANG='C'`，**未修改候选脚本**。四个探针均在该条件下执行。这是执行环境的区域设置差异，**不是候选 06 的产品缺陷**；但建议后续把该依赖显式化（例如入口内固定 `LC_ALL`，或改为按行位置解析），以免换机复现。

## 三、四个探针（我实际执行）

| # | 命令 | 退出 | 关键结果 |
|---|---|---|---|
| 1 | `-Candidate 05 -Scenario occupied` | 0 | 入口 exit **1**；13 个种子变量中 **12 个被改动** |
| 2 | `-Candidate 06 -Scenario occupied` | 0 | 入口 exit **1**；`differences` **为空**；未发出启停（`start`/`stop` 均未定义） |
| 3 | `-Candidate 06 -Scenario refusals-preflight` | 0 | 前置检查拒绝（`preflight rejected`）；`differences` **为空** |
| 4 | `-Candidate 06 -Scenario integration` | 0 | 两入口 exit 0；`differences` 均**为空**；完整启停成功 |

**探针 1 复现的 12 项**：`KEI_TEST_DATABASE_URL`、`KEI_TEST_DATABASE_SYSTEM_ID`、`KEI_TEST_STORAGE_ROOT`、`KEI_TEST_ENV_FILE`、`KEI_DATABASE_URL`、`KEI_STORAGE_ROOT`、`KEI_ROBOFLOW_API_KEY`、`PYTHONPATH`、`PYTHONUTF8`、`PYTHONDONTWRITEBYTECODE`、`TEMP`、`TMP` —— 与交接「13 项中 12 项」完全一致（第 13 项 `KEI_TEST_RUN_CONTEXT` 原本未设置，两侧均为空，故不记为差异）。

**探针 2 的拒绝理由**：`The protected 55433 test instance is occupied or not cleanly offline.`，且 `lifecycle.start` / `stop` 均未定义，证明**未发出启停命令**。

## 四、完整成对恢复（探针 4 实测）

`lifecycle.json` 全绿：

| 检查 | 值 |
|---|---|
| `cluster_before` / `cluster_after` | `shut down` / `shut down` |
| `status_before` / `status_after_stop` | 3 / 3 |
| `test_config` / `verify_inputs` | 0 / 0 |
| `start` / `drill` / `stop` | 0 / 0 / 0 |
| `post_start` 与 `pre_stop` | `other_clients=0`、`other_test_locks=0`、`h6_rf_schemas=[]` |
| 集群名归属 | `kei_h6_937cc442075f4a61`，PID 152728 前后一致 |
| 前后监听 | `protected=[]`、`test=[]` |

**演练产出核对**（`result.json`，我逐项复算）：

| 项 | 实测 |
|---|---|
| `dump_table_data` | **16 张表**（含 `alembic_version`） |
| 归档表指纹 | 16 表逐表 `rows`/`sha256` 齐备 |
| CAS 对象 | **2 个**：`5187da50…`(2,652,645B)、`56829da3…`(23,872B)，**落盘 SHA 实测匹配** |
| 固定包 | `packages-g0ton-v5-coco.zip`，2,652,645B，`content_sha256=5187da50…` |
| ZIP 成员 | **110**（我用 ZipFile 实测 `Entries.Count=110`） |
| 迁移版本 | 备份前 / 恢复后 / 升级后均为 `0006_roboflow_export_state` |
| 恢复期上游调用 | `export_endpoint=0`、`download=0` |
| 缺件恢复 | `missing_zip` 与 `missing_inventory` 均 `failed` + `snapshot_unavailable`，`asset_version_id=null` |
| 补齐后 | `succeeded`，`asset_version_id=9c0b8cfe…` |
| 幂等复用 | 重复申请 HTTP **200**，尝试与全表指纹未变，`asset_version_rows=1` |
| legacy 四表 | `asset_versions`/`processing_runs`/`processing_artifacts`/`derived_releases` 均 **0 行** |
| public 指纹 | `public_fingerprints_unchanged=true` |
| 临时资源 | `removed_schemas` 两个（`h6_rf_*`、`h6_rf_source_*`）、`scratch_removed=true` |
| 续租 | `effe2b2bd7b24d41bfe4898141173398` |

## 五、四项异常（探针 4 内实测）

| 异常 | 结果 |
|---|---|
| 已启动实例 | 入口 exit 1，原实例 PID **149716 未变**（`unchanged_pid`） |
| 归属标记不符 | 报 `The test lease or startup ownership could not be verified.`，原实例保留 |
| 仍有客户端 | 报 `Other clients or test locks are present. The test instance was left running.`，`other_clients=1` 时拒绝 |
| 客户端退出后 | 继续查询可停库：`stop=0`、`status_after_stop=3`、`cluster_after=shut down` |
| 受控启动后失败 | 入口 exit **1**，但 `stop=0`（正常停库） |
| 异常用例入口整体 | `client_exit=0`，`listeners_after` 两端口均空 |

## 六、收尾

| 项 | 实测 |
|---|---|
| 55433 TCP | 无 listener |
| `postmaster.pid` | 不存在 |
| postgres 进程 | 0 |
| 磁盘状态 | `Database cluster state: shut down`，实例 ID `7708048035022225280` |
| **55432** | 实例 ID `7705865858197347132`，`in production` —— **未受影响** |
| HEAD / 暂存 | 未变 / 空 |

**零漂移**：全部探针结束后，manifest 33/33 成员仍逐字节匹配，两个入口脚本摘要与开发记录一致，`changed_product_files=[]`。

## 七、浏览器验收适用性

**不适用。** 依据：本候选 `changed_product_files` 为**空**，仅改两个 PowerShell 演练入口及其证据，无 UI、路由、接口字段或前端组件变化；交接亦明确「本轮为本机演练入口维护，浏览器验收不适用」。故未调用浏览器插件，也未把无 UI 变更的结论包装成视觉通过。

## 八、未覆盖

- 未重跑候选 04 的成对恢复内容（已由 [候选 04 最终复核](h6-storage-restore-04-final-review.md)验收，本轮引用其固定归档与 CAS 对象，并在本次演练中重新核对了同两个对象的 SHA）。
- 未验证生产权限、在线写入协调、异机恢复与恢复时限（按 [Spec 约束](spec.md#h6后续阶段的设计约束)随 M7）。
- 未修改候选脚本；区域设置差异以外部环境变量处理，已在第二节记录并建议后续显式化。

## 九、证据位置

| 内容 | 路径 |
|---|---|
| 本轮证据根 | `.tmp/m42b-c04-ds-20261118/h6-c06-independent/` |
| 探针 1 记录 | `gpt-rf-06-development-2026-11-23/caller-05-occupied-aaec523b…/verification.json` |
| 探针 2 记录 | `…/caller-06-occupied-d3da515a…/verification.json` |
| 探针 3 记录 | `…/caller-06-refusals-preflight-2a6e7469…/verification.json` |
| 探针 4 记录 | `…/caller-06-integration-bc010acd…/verification.json` |
| 完整演练数据 | `.tmp/project-hardening-h6/roboflow-guarded-937cc442075f4a61/`（`result.json`、`backup/`、日志） |
| 演练控制记录 | 同级 `roboflow-guarded-937cc442075f4a61-control/lifecycle.json` |
| 四项异常记录 | `.tmp/project-hardening-h6/roboflow-refusals-*` |
