# M4.2a candidate-03：观测快照恢复修复的开发自检

2026-11-16，DeepSeek（用户明确接替 GPT 承担开发）。**本步为开发自检，不是独立验收。** 触发原因见[代理复核裁定](lead-proxy-review-and-strip.md)：上一轮代理复核驳回 candidate-02 对"残余风险"的定性，认定 `_check_view` 观测快照缺陷属本步范围内未修复项。

## 缺陷与修复范围

`_check_view` 对 `upstream_observations.snapshot` 直接 `model_validate`，坏数据一抛出即让整条读路径 500，并让 `recover` 因返回视图异常回滚、尝试滞留 `running`。与已修的 `_task_view`（`acquisition_tasks.snapshot`）同源同模式。

修复与 `_task_view` 对齐，仅 2 个后端文件各 1 处、新增 1 个测试文件，无迁移、无网络传输变更：

- `ObservationRead` 新增 `snapshot_status=not_saved/available/invalid`。
- 新增 `Subscriptions._observation_snapshot()`：形状解析失败返回 `invalid` 且 `snapshot=null`，**绝不抛出**；原损坏 JSON 保留在库中，不修复、不替换、不重抓上游。
- `_check_view` 改用该辅助函数，读路径与 `recover` 均不再依赖观测行可解析。

`available` 仅表示该元数据可解析，**不**证明 CAS 字节完整、许可有效或网络健康。

## 实际执行

环境：Windows，Python 3.12.10（`backend/.venv`），Node 24，PostgreSQL 18.6；隔离目标 **127.0.0.1:55433 / `kei_curator_test`**；55432 未连接。迁移已升到 `0005_official_acquisition`（16 表）。

| 项目 | 结果 |
|---|---|
| 新增回归 `test_observation_snapshot_recovery.py` | 8 项（4 种损坏 × 读路径/恢复路径） |
| 修复前跑新测试 | **8 failed**，证明测试确实捕获该缺陷 |
| 修复后跑新测试 | **8 passed** |
| 后端全量 | **388 passed / 0 failed / 0 error / 0 skipped** ＝ 原 380 + 新增 8 |
| Ruff | All checks passed |
| 格式 | 77 files already formatted |
| mypy | Success: no issues found in 36 source files |
| OpenAPI / schema.ts | 重导出与重生成完成，插入 `snapshot_status` 字段 |

新测试覆盖的断言：读详情与列表均 200、无哨兵值/无 traceback/无 pydantic 字样、`snapshot_status` 符合预期、invalid 时 `snapshot=null`、契约可校验；`recover` 退出 0 且提交 `interrupted`、`worker_interrupted`、stderr 为空、无需先修坏行、再次恢复返回 409；所有场景原损坏 JSON 逐字段未被改写。

恢复场景中的 `running` 仍由 SQL 显式构造，**不是杀进程试验**；真实子进程中断用例仍在全量内。

## 与参考对象的差异

工作区在已提交的 M4.1（`1fb98db`）之上恢复 M4.2a candidate-02 并叠加本修复。相对 candidate-02 的净增量仅为上述 2 文件各 1 处改动加 1 个新测试；其余 1061 个成员与 candidate-02 逐字节一致，3 个状态文档为本轮更正后的真实状态。

## 未覆盖

- 未重跑真实上游下载与迁移往返（本轮未变范围，按 candidate-01/02 既有证据继承，不称本轮新执行）。
- 未运行 DSH 浏览器链路：本步仅契约字段新增，无生产页面行为变化。
- 未取得真实上游历史修订对；限流/超时/5xx 生产故障未主动制造。

## 门禁

**开发自检到此；开发方不得兼任本步独立验收。** 下一步由未参与本修复开发的角色独立复测（按用户安排为另一 DeepSeek 会话），再由未参与开发的角色复核；两者通过后才可进入 M4.2b。代码未提交，状态 `awaiting_glm`。
