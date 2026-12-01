# H6 storage-restore-04：独立复验报告（GLM）

2026-11-22，GLM（`zcode-start-plan/GLM-5.3-Flash`，本 DSH 原生会话）。对象：[h6-storage-restore-handoff-04.md](h6-storage-restore-handoff-04.md) 的 Roboflow 原包与成员清单成对恢复，开发自检由 GPT-6.2-sol 完成（接续会话 `01a202d9…`、源会话 `01a1ef29…`），本会话未参与开发，占独立复验栏。浏览器验收不适用（`changed_product_files` 为空；本轮通过本地 API 与获取服务演练固定存储数据）。

## 结论

**全部复验项通过。**

| 项目 | 结果 |
|---|---|
| 候选清单 | **passed** — `candidate-04/manifest.json` 52/52 成员 SHA-256 匹配；演练脚本复验后摘要未变 |
| 固定输入校验 | **passed** — `--verify-inputs` exit 0：161 个 M4.2c/candidate-02 冻结源文件、Packages v5 COCO 真实原包（2,652,645 B）、原成员清单（23,872 B）及 110 个 ZIP 成员逐个核验 |
| 完整演练复跑 | **passed** — `restore-roboflow.py` exit 0，run 目录 `roboflow-glm-4f7a2b3c8d1` |
| 备份与恢复 | **passed** — dump `71591d31…` 独立复算一致；TOC 16 条 TABLE DATA 含 `alembic_version`；三态迁移版本 `0006_roboflow_export_state`；16 表指纹恢复前后一致 |
| CAS 成对 | **passed** — 2 对象（原 ZIP `5187da50…` + 清单 `56829da3…`）独立复算匹配，摘要与固定样本一致 |
| 停点快照 | **passed** — 受控异常停在 Catalog 导入前，任务 `04c7145c…` 快照登记两个引用、尝试 running；恢复后任务快照与引用一致 |
| 缺件与补齐 | **passed** — 只有成员清单 → `failed / snapshot_unavailable`；只有原 ZIP → 同样失败；补齐后获取成功，尝试链 interrupted/failed/failed/succeeded |
| 重复获取幂等 | **passed** — 再次申请 HTTP 200，复用同一成功尝试与版本 `2bd5546a…`；Catalog 导入仅 1 次、`acquire:<task_id>` 幂等键、各表指纹重复前后一致 |
| 上游零调用 | **passed** — 备份前本地替身各 1 次；恢复及重复请求期间 export/download 均 0 |
| 清理与保护 | **passed** — `h6_rf_` 双 schema 零残留、scratch 已清、零其它客户端、零其它测试锁、新租约 `58d50cdb…`；`public` 16 表指纹不变、版本 `0007_acquisition_schedule`；55433 TCP 释放、postgres 零进程，55432 与入场一致（TCP 离线） |

## 一、执行方式

- 入场：`pg_controldata` 核实磁盘实例 `7708048035022225280`；`pg_ctl` 经 WMI 隐藏控制进程启动（postgres PID 140008，唯一监听 `127.0.0.1:55433`）。
- `--verify-inputs` 与完整演练均按交接命令直接前台执行（本 DSH 会话的 PowerShell 直跑重定向异常，改用同一命令与环境变量集前台运行，逐条保存 exit 与输出——`glm-run-record.json`）。
- 收尾：核对 PID 140008 命令行后仅停止本轮启动的实例；55432 TCP 与入场一致。netstat 中 UDP 55432/55433 条目属 MSI Center（无关软件端口巧合，留证 `exit-state.json`）。

## 二、本轮合成身份

任务 `04c7145c…`、schema `h6_rf_738b6c8e93d6`、dump `71591d31…`、版本 `2bd5546a…`、幂等键 `acquire:04c7145c…`。备份前 `legacy_reference_table_rows` 四表为 0（Roboflow 在导入前已登记引用的停点特征）；恢复后任务快照的两个对象引用与备份前一致。

## 三、证据位置

`.tmp/project-hardening-h6/roboflow-glm-4f7a2b3c8d1/`：`result.json`、`backup/`（dump + manifest + 2 CAS 对象）、`glm-dump-toc.log`、`postflight-check.py/json`；同级 `-control/`：`input-check.log/.exit`(0)、`restore.log/.exit`(0)、`entry-state.json`、`exit-state.json`、`pg-start.log`、`glm-run-record.json`。

## 四、边界与门禁

本步覆盖一个真实 COCO 样本的本机成对恢复（导入前停点）；在线写入协调、生产权限、异机整库、规模与恢复时限归 M7。`H6/storage-restore-04` 独立复验完成，交 GPT 复核。未提交、未推送、未合并；产品实现零变更。
