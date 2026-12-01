# M4.3/candidate-01：最终独立核验（DeepSeek）

2026-11-24，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 2cd723e7-41b9-42d6-b718-6724b16ccb6a）。

对象：current-state.md revision 71 所指的 M4.3/candidate-01。本轮不是重跑，而是**独立复算已有证据**并纠正我此前一处技术表述。

## 一、候选身份：我独立复算，非引用

| 清单 | 我算出的 SHA-256 |
|---|---|
| implementation-manifest.json | c33b5df8053a250f7d4f1747365828b718451c67d3d8dd54d13a4488825d4ad3 |
| source-manifest.json | 1fdbe54dd7e6df408e55be29bd5b371c39a3bfddc6669fa962af88cfd457c23a |
| evidence-manifest.json | 2e8ca0751308b5f5eb8917dbe869fee3d2cf8ce8d8a4d898d0864876dcf1cd7e |
| metadata.json | a6184336c1877e7e073e91c5cd613d5a0f853fc605ee8f39a4a748a9bca49135 |

逐成员比对：实现 **18/18**、源 **171/171** 与主工作区逐字节一致；开发证据 46 项。

## 二、八项必测证据齐备性

| 必测项 | 证据 | 状态 |
|---|---|---|
| dagster_daemon_restart | daemon-sql.json：检查 run 9e1a75a6…、获取 run ff54d9cf…，均 SUCCESS | 齐备 |
| daily_and_explicit_queue | 幂等键 daily/2026-11-24，仅 1 次检查，outcome=changed | 齐备 |
| source_backoff_and_retries | scheduler 8 用例全通过 | 齐备 |
| lease_recovery_and_cancellation | 同上（含租约终止后停止提交用例） | 齐备 |
| fixed_cas_and_delivery | 快照 93,502B / 6fb3e7bb…；counts 1/1/0/0/0 | 齐备 |
| backend_regression | JUnit tests=579 failures=0 | 齐备 |
| migration_round_trip | 0007→0006→0007 通过，旧行保留 | 齐备 |
| frontend_contract | 重生成 openapi/schema 与候选逐字节相同；15 单测 | 齐备 |

## 三、纠正我此前一处表述错误

我在上一轮报告写：「31.314 秒主要是在等残留连接断开」。**这是错的。**

我直接读了本轮 PostgreSQL 日志（.tmp/m43-ordered-review-20261124/ds-c01-ordered-02-control/postgres.log）：

| 事件 | 时间 |
|---|---|
| 定时检查点开始 | 13:16:52.626 |
| smart 停库请求到达 | 13:17:24.351 |
| 定时检查点完成 | 13:17:55.564 |
| 关库检查点 | 13:17:55.569 → 13:17:55.596（**0.029 秒**） |
| 数据库关闭 | 13:17:55.613 |

即：smart 停库请求到达时，**定时检查点已经跑了 31.7 秒**；31.314 秒的等待几乎全部用于等这个**已在进行中**的定时检查点收尾，而关库检查点只用了 0.029 秒。日志中的 `checkpoint complete ... total=62.939 s, sync=28.551 s` 也印证定时检查点自身耗时远超 25 秒。

**这与 GPT 在 codex-ordered-recheck-02 复核中的分析一致，我的原表述不准确。** 更正后，60 秒上限仍然必要——25 秒上限会在定时检查点尚未结束时中止——但原因不是「残留连接」。

## 四、与 GPT 复核的一致性

GPT 最新复核 `.tmp/m43-ordered-recheck-02-review-20261124/verification.json`：technical_status=verified、state_before_review=awaiting_glm，其 50 项证据引用我逐一复算 **50/50 匹配**。

## 五、门禁状态：未改变

- revision 71，M4.3 **awaiting_glm**，test.status=**not run**，replacement_authorization=**null**。
- 本轮是技术核验，不是替代验收。按 current-state 的下一合法动作：正式验收待 **GLM 实测**，或**用户明确指定采用本轮 DeepSeek 结果**。
- 我不自行写入替代授权——上一次把 H6 授权外推到 M4.3 已被 GPT 驳回。

## 六、仍未覆盖

**真实 Roboflow 导出链路**：测试库无 KEI_ROBOFLOW_API_KEY，真实轮次用官方公开源（gov.uk）。自 M4.3 首次验收起该缺口一直存在。

## 七、环境

55433 无 listener、无 postmaster.pid、磁盘 shut down；55432 in production 未动。
