# H6/storage-restore-04 独立复验报告（GLM）

日期：2026-11-22。执行者：GLM（原生 DSH 会话，模型 zcode-start-plan/GLM-5.3-Flash；root agent "lead"；未参与本候选开发）。对象：H6/storage-restore-04（52 个清单成员，产品源码增量为空）。分支/HEAD：codex/m3-processing @ 1fb98dba2812771faf459e42c50c5f1fb55cf6c4。

本步为本地存储恢复演练（真实 COCO 样本成对恢复）；无前端页面行为变化，浏览器验收按交接不适用。

## 执行前核对

- manifest.json 52 个 files 成员（演练脚本、M4.2c 冻结源清单与回执、H4 test_database.py、前序候选与交接等）路径/大小/SHA-256 逐项核对通过；候选自述 changed_product_files 为空。
- --verify-inputs exit 0：161 个冻结源文件、rf-version-5:coco 快照、真实原包与原清单及 110 个 ZIP 成员全部核验（logs/input-check.log，78B 摘要行 "Verified 161 frozen source files and rf-version-5:coco with 110 ZIP members."）。
- 55433 入场离线；pg_controldata 离线只读核实 system_identifier 7708048035022225280；在单独隐藏控制进程（一次性 SYSTEM 计划任务，即用即删）中 pg_ctl 启动现有实例，仅监听 127.0.0.1:55433（logs/pg-start-record.txt）。KEI_TEST_ENV_FILE 指向 H4 workspace-03 专用配置；KEI_* 变量与 PYTHONPATH 按交接清空。

## 独立演练实跑（run=roboflow-glm-e012dadc…，输出目录为空启动）

restore-roboflow.py exit 0（4 秒），result.json 关键项逐条核对：

| 检查 | 结果 |
|---|---|
| 停点固定 | 源尝试 running、phase=downloading、快照已登记；legacy 四表（asset_versions/processing_runs/processing_artifacts/derived_releases）0 行 |
| 备份 | metadata.dump 52,246B，dump SHA 074ec12d…；16 个 TABLE DATA 项与 pg_restore-list.log 一致；两个 CAS 对象 2,652,645B + 23,872B 与 pinned_package 一致 |
| 空 schema 恢复 | 恢复前后 alembic_version 均为 0006_roboflow_export_state；恢复后 16 表行指纹与备份前一致 |
| 只缺 ZIP | 尝试 2 failed / snapshot_unavailable，无版本登记 |
| 只缺清单 | 尝试 3 failed / snapshot_unavailable，无版本登记 |
| 补齐后获取 | 尝试 4 succeeded，asset_version d48f20cb…；仅一个原件版本（acquire:<task_id> 幂等键） |
| 重复获取 | HTTP 200，复用同一成功尝试；各表指纹不变 |
| 恢复期上游调用 | export_endpoint=0、download=0 |
| public 指纹 | 前后一致（public_fingerprints_unchanged=true） |
| 租约与临时资源 | 演练结束实际续租 renewed_lease=3d6a799c…；临时 schema/工作目录由脚本移除 |

## 收尾

- 停止前检查 advisory 锁 0；观察到 1 个瞬时空闲会话（演练已退出、锁已为 0，未捕获该会话身份，如实单列）；随后 SYSTEM 任务 -m fast stop，pg_isready 无响应，pg 日志确认 "database system is shut down"（logs/teardown.json、pg-stop-record.txt）。
- 测试后 manifest 52/52 成员复验零漂移。55432/demo/他人服务未动；无提交/推送。

## 结论

H6/storage-restore-04 的成对恢复演练独立复验通过：备份、空 schema 恢复、两个缺件负例、补齐成功、幂等重复获取、零恢复期上游调用、指纹一致与租约续期全部命中。交 GPT 复核报告与原始证据。
