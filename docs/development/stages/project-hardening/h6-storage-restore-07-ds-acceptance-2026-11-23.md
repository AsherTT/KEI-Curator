# H6/storage-restore-07：DS 替代 GLM 的正式验收（用户授权）

2026-11-23，DeepSeek（`deepseek-v4.1-flash`，原生 DSH 会话 `2cd723e7-41b9-42d6-b718-6724b16ccb6a`）。

**授权依据**：用户 2026-11-23 明确指示「直接代替glm使用ds测试」，指定由 DeepSeek 替代 GLM 承担本候选的独立验收角色。授权证据见 `.tmp/m42b-c04-ds-20261118/h6-c07-ds-acceptance/user-authorization.json`。

**独立性声明**：本会话未参与 H6 任何开发（开发者为 GPT-6.2-Sol），亦未参与候选 04/05/06 的验收，具备独立测试者条件。本轮为**正式验收轮**（`ds-c07-acceptance-01`），非对既有结论的复述。

## 结论

**H6/storage-restore-07 验收通过。** 四个探针在真实中文调用环境下按序执行全部通过，完整成对恢复数据经独立复算，四项异常与收尾均符合，候选零漂移。

| 验收项 | 结果 |
|---|---|
| 候选身份（34 成员、HEAD、changed_product_files） | **passed** |
| 中文环境红绿对照（c06 误报 / c07 正确拒绝） | **passed** |
| 调用者环境原值恢复（15 项含 LC_ALL/LANG） | **passed** |
| 完整成对恢复（16 表 / 2 CAS / 110 成员） | **passed** |
| 四项异常与正常停库 | **passed** |
| 收尾（55433 离线、55432 未动、零漂移） | **passed** |
| 浏览器验收适用性 | **不适用**（无产品代码变更） |

## 一、固定对象

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 候选 | `.tmp/project-hardening-h6/candidate-07/` |
| `manifest.json` | `d02715f5a220b083641246d9167fda31d1a00eb8963b4e254c652dc3ca74d5f7` |
| 成员 | **34/34 逐字节匹配**（验收前后各一次） |
| `changed_product_files` | `[]` |
| 相对候选 06 | 仅 `run-restore-roboflow.ps1`（`c47dca41…` → `3bd101b7…`）；`check-refusals.ps1` 未变 |

## 二、四个探针（正式轮实测）

本轮全部重新执行，未复用此前结果。所有探针均自带中文调用环境，并先断言本机控制数据确为本地化输出（`localized_control_data=true`、`control_data_exit=0`）。

| # | 场景 | 探针退出 | 入口退出 | 关键结果 |
|---|---|---|---|---|
| 1 | c06 occupied | 0 | 1 | 报 `The data directory does not contain the expected test cluster.`（身份误报） |
| 2 | c07 occupied | 0 | 1 | 报 `occupied`（正确拒绝），未发启停 |
| 3 | c07 refusals-preflight | 0 | — | `preflight rejected` |
| 4 | c07 integration | 0 | 0 | `start=0`、`drill=0`、`stop=0`，前后均 `shut down` |

**红绿对照成立**：同一份中文控制数据下，候选 06 将「读不懂英文标签」误报为「数据目录身份不符」；候选 07 正确读到身份后按预期以「占用」拒绝。

## 三、环境原值恢复

四探针各注入 15 项变量（`KEI_TEST_DATABASE_URL`、`KEI_TEST_DATABASE_SYSTEM_ID`、`KEI_TEST_STORAGE_ROOT`、`KEI_TEST_RUN_CONTEXT`、`KEI_TEST_ENV_FILE`、`KEI_DATABASE_URL`、`KEI_STORAGE_ROOT`、`KEI_ROBOFLOW_API_KEY`、`PYTHONPATH`、`PYTHONUTF8`、`PYTHONDONTWRITEBYTECODE`、`TEMP`、`TMP`、`LC_ALL`、`LANG`），**四轮 `differences` 均为空**。

## 四、完整成对恢复（复算）

| 项 | 实测 |
|---|---|
| `dump_table_data` | **16 张表**（含 `alembic_version`） |
| CAS 对象 | **2 个**：`5187da50…`(2,652,645B)、`56829da3…`(23,872B)，**落盘 SHA 实测匹配** |
| ZIP 成员 | **110**（ZipFile 实测） |
| 迁移版本 | 备份前 / 恢复后 / 升级后均为 `0006_roboflow_export_state` |
| 恢复期上游调用 | `export_endpoint=0`、`download=0` |
| 缺件恢复 | 两处均 `snapshot_unavailable`、无版本登记 |
| 补齐后 | `succeeded`，`asset_version_id=65dfb4ba…`，仅 1 行 |
| 幂等复用 | 重复申请 HTTP **200**，全表指纹未变 |
| legacy 四表 | 均 **0 行** |
| public 指纹 | `unchanged=true` |
| 临时资源 | 两个 `h6_rf_*` schema 已删、`scratch_removed=true` |

## 五、四项异常

| 异常 | 结果 |
|---|---|
| 已启动实例 | 入口 exit 1，原 PID **155408 未变** |
| 归属标记不符 | `The test lease or startup ownership could not be verified.` |
| 仍有客户端 | `Other clients or test locks are present. The test instance was left running.` |
| 客户端退出后 | `stop=0`、`cluster_after=shut down` |
| 受控启动后失败 | exit **1**，`stop=0`（正常停库） |
| 异常入口整体 | `client_exit=0`，两端口 listener 均空 |

## 六、收尾

55433：无 listener、无 `postmaster.pid`、postgres 进程 0、磁盘状态 `shut down`。
**55432：`in production`，未受影响。**
HEAD 未变、暂存为空；候选 34/34 零漂移。

## 七、浏览器验收

**不适用。** `changed_product_files` 为空，仅改一个 PowerShell 演练入口的控制数据读取方式，无 UI/路由/接口字段/组件变化；交接亦明确不适用。未调用浏览器插件，不把「无 UI 变更」记为视觉通过。

## 八、未覆盖

- 未重跑候选 04 的成对恢复内容本身（已由 [候选 04 最终复核](h6-storage-restore-04-final-review.md)验收）；本轮重新核对了同两个 CAS 对象与 16 表归档。
- 生产权限、在线写入协调、异机恢复与恢复时限随 M7，不在本步范围。

## 九、证据位置

| 内容 | 路径 |
|---|---|
| 验收证据根 | `.tmp/m42b-c04-ds-20261118/h6-c07-ds-acceptance/` |
| 授权证据 | `…/user-authorization.json` |
| 正式回执 | `…/test-receipt.json` |
| 探针日志 | `…/probes.log` |
| 四探针记录 | `.tmp/project-hardening-h6/gpt-rf-07-development-2026-11-23/caller-{06,07}-…/verification.json` |
| 恢复数据 | `.tmp/project-hardening-h6/roboflow-guarded-7002cee02d014540/` |
| 恢复控制 | 同级 `roboflow-guarded-7002cee02d014540-control/lifecycle.json` |
