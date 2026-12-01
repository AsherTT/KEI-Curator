# H6 storage-restore-03：独立复验报告（GLM）

2026-11-22，GLM（`zcode-start-plan/GLM-5.3-Flash`，本 DSH 原生会话）。对象：[h6-storage-restore-handoff-03.md](h6-storage-restore-handoff-03.md) 的命令行入口修复验证与恢复演练复跑，开发自检由 GPT-6.2-Sol 完成，本会话未参与开发，占独立复验栏。浏览器验收不适用（`changed_product_files` 为空，仅本机演练 CLI）。

## 结论

**两项复验均通过。**

| 项目 | 结果 |
|---|---|
| 候选清单 | **passed** — `candidate-03/manifest.json` 33/33 成员 SHA-256 匹配；演练脚本 `3f35a6c6…` 与清单一致 |
| 八项入口检查（辅助脚本） | **passed** — `check-entry.py` exit 0，8/8 用例符合预期，检查后输出目录仍为空 |
| 完整演练复跑 | **passed** — `candidate-03/restore-drill.py` exit 0，run 目录 `glm-entry-7a1c4e9b` |
| 迁移版本 / 16 表 / CAS / 下载门禁 | **passed** — 三态版本 `0005_official_acquisition`；TOC 16 条 TABLE DATA 含 `alembic_version`；dump SHA 复算一致；CAS 6/6 独立匹配；v1 200（4,220 B 原摘要）、仅元数据/损坏/撤回 409 |
| 清理与保护 | **passed** — `h6_` schema 零残留、零锁、零其它客户端、public 版本仍 `0006_roboflow_export_state`、新租约 `2a2ef186…`；55433 停回离线，55432 未触碰 |

## 一、八项入口检查（55433 离线时执行）

按交接使用 E 盘辅助入口 `gpt-review-2026-11-21-deepseek/check-entry.py`，输出与进程临时目录均设 E 盘（`glm-entry-7a1c4e9b`）。逐项结果：

| 用例 | 退出 | 诊断 |
|---|---:|---|
| `--help` | 0 | usage 含 `output` 参数说明 |
| 缺 `output` | **2** | `the following arguments are required: output`（上一轮此场景抛 `IndexError`，已修复） |
| 多余参数 | 2 | `unrecognized arguments: unexpected` |
| 有效空目录 + 缺 `KEI_TEST_ENV_FILE` | **1** | `Point KEI_TEST_ENV_FILE at the verified test fixture configuration.`（上一轮 GLM 报告记 `not run` 的项，本轮实测通过） |
| candidate-01/02/03 及 H6 根目录 | 各 1 | `Use a new run directory directly under project-hardening-h6.` |

八项检查前后输出目录及受保护目录内容不变；诊断均无 `Traceback`。

## 二、完整演练（同一有效输出目录）

实例启动前 `pg_controldata` 核实磁盘 system identifier `7708048035022225280`，WMI `pg_ctl` 回环启动。演练持租约 run `abf35049…`：

- schema `h6_restore_12ae5eb3dccf`（对照保留 `h6_source_12ae5eb3dccf`），16 表行指纹三方一致；
- dump `c4e06a1f…` 复算一致；CAS 6 对象 / 9,134 B 独立复算全部匹配；
- 合成身份：资产 `ff3d1b33…` / v1 版本 `9b9f04c7…` / v1 发布 `a93109c8…`（ZIP 4,220 B，SHA `c3a0fd24…`，成员摘要匹配）；已撤回 v2 `ca82846a…` 理由「H6 合成样本撤回记录」保留、下载 409；
- 收尾独立复查：`h6_` schema 零残留、其它客户端 0、advisory 锁 0、`public` 16 表版本不变；取得新租约后 55433 停回离线。

## 三、证据位置

`.tmp/project-hardening-h6/glm-entry-7a1c4e9b/`：`result.json`、`restore-drill.exit`(0)、`restore-drill.log`、`glm-dump-toc.log`、`backup/`（dump + manifest + CAS）、`postflight-check.json`、`glm-run-record.json`；同级 `glm-entry-7a1c4e9b-entry.json`（8 项检查）、`glm-entry-7a1c4e9b-entry.exit`(0)、`*-runner.log`（执行回执）。

## 四、边界与门禁

入口修复仅限本机演练 CLI；在线写入协调、生产权限、异机恢复、Roboflow 快照与恢复时限仍按后续阶段验证。`H6/storage-restore-03` 独立复验完成，交 GPT 复核。未提交、未推送、未合并；产品实现零变更。
