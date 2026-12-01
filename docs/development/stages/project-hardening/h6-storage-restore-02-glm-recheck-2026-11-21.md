# H6 storage-restore-02：独立复验报告（GLM）

2026-11-21，GLM（`zcode-start-plan/GLM-5.3-Flash`，本 DSH 原生会话）。对象：[h6-storage-restore-handoff-02.md](h6-storage-restore-handoff-02.md) 的恢复演练复跑，开发自检由 GPT-6.2-Sol 完成，本会话未参与开发，占独立复验栏。浏览器验收不适用（`changed_product_files` 为空，仅恢复演练脚本）。

## 结论

**复跑通过，全部指定核对项吻合。**

| 项目 | 结果 |
|---|---|
| 候选清单 | **passed** — `candidate-02/manifest.json` 31/31 成员 SHA-256 匹配；演练脚本运行后摘要未变 |
| 完整演练复跑 | **passed** — `restore-drill.py` exit 0，run 目录 `glm-h6-7c3d9e2a` |
| 三次迁移版本 | **passed** — 备份前/恢复后/再次升级后均为 `0005_official_acquisition` |
| 16 表指纹 | **passed** — 16 表（含 `alembic_version`）恢复后与备份前、保留源 schema 三方逐表一致；`public` 16 表指纹前后一致，版本仍 `0006_roboflow_export_state` |
| `pg_restore --list` | **passed** — TABLE DATA 项 16 个，`alembic_version` 随归档保存（`glm-dump-toc.log`） |
| CAS 指纹 | **passed** — 6 对象 / 9,134 B，按备份 manifest 独立复算 SHA-256 与大小全部匹配；dump 文件 SHA 独立复算一致 |
| 下载状态 | **passed** — 仅元数据 409 → 补齐 CAS 后 v1 200（4,220 B，成员与 manifest 摘要匹配）→ 损坏副本 409 → 修复后 200；已撤回 v2 409 且理由保留 |
| 错误入口 | **passed** — 缺测试配置、candidate-01、candidate-02、H6 根目录四条均 exit 1，未开始备份（`glm-negative-guards.json`） |
| 清理与保护 | **passed** — `h6_restore_`/`h6_source_` schema 无残留、scratch 已清、其它客户端 0、advisory 锁 0、新租约 `72cb14a7…`；55433 停回离线，55432 未触碰 |

## 一、执行方式

- 实例启动前 `pg_controldata` 核实磁盘 system identifier `7708048035022225280`，经 WMI 独立进程 `pg_ctl` 启动（回环 55433）。
- 按原交接命令执行，脚本路径替换为 `candidate-02/restore-drill.py`；`KEI_TEST_ENV_FILE` 指向 `workspace-03/.tmp/test-database.env`，`TEMP/TMP` 指向本轮 run 目录。
- 演练持 H4 排他租约（run `6abc2f84…`）；收尾独立复查后停回离线。

## 二、本轮合成身份（与历史轮次不同，轮内自洽）

| 项 | 值 |
|---|---|
| schema | `h6_restore_c4b23efc0a5a`（对照保留 `h6_source_c4b23efc0a5a`） |
| dump | `f16806b1…`（`metadata.dump`） |
| 资产 / v1 版本 / v1 发布 | `dbc2024e…` / `a704c630…` / `a66937db…` |
| v1 ZIP | 4,220 B，SHA `66a0a115…`，成员 `manifest.json + annotation-quality.json + detection-dataset.json` |
| v2 已撤回发布 | `8a77e86c…`，理由「H6 合成样本撤回记录」保留，下载 409 |

备份前/恢复后/升级后三份 16 表行指纹由脚本断言相等；`result.json` 的 `public_fingerprints_unchanged` 及独立复查确认 `public` 未漂移。

## 三、证据位置

`.tmp/project-hardening-h6/glm-h6-7c3d9e2a/`：`result.json`、`restore-drill.exit`(0)、`restore-drill.log`、`pg_dump.log`/`pg_restore.log`（exit 0，密码脱敏）、`glm-dump-toc.log`（16 表 TOC）、`glm-negative-guards.json`、`postflight-check.json`（零残留 + public 版本）、`backup/`（dump + manifest + 6 CAS 对象）、`glm-run-record.json`。

## 四、边界与门禁

演练覆盖与上轮相同的范围（合成发布在测试库空 schema 的成对恢复）；在线写入协调、生产角色权限、异机恢复、Roboflow 快照与恢复时限仍按交接留待 M7/后续。H6/storage-restore-02 独立复验完成，交 GPT 复核。未提交、未推送、未合并；产品实现零变更。
