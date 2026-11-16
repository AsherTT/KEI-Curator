# M4.2a 代理复核裁定与 M4.2a 剥离提交记录

2026-11-16，DeepSeek（代理 GPT 的“报告最终技术复核”栏位）。**本文件同时声明独立性限制：上一轮 candidate-02 增量复测亦由 DeepSeek 执行，本轮复核属同模型复核，弱于跨模型复核。** 用户明确指定 DeepSeek 暂时接替 GPT 工作，故按用户授权执行，但不得冒称跨模型独立验收。

## 一、对 Deepseek 增量复测报告的复核

### 核实的执行证据（采纳）

| 项目 | 核实结果 |
|---|---|
| 证据清单 | 1202 项逐文件 SHA/字节全部一致，0 缺失 0 不符，`manifest.json` SHA `732ac019309c604db6f42bc2fa4504483f05ab0ca383b728697487e990ea52cd`，自身已排除 |
| 执行记录 | 两轮（`deepseek-snapshot-full-001`、`deepseek-snapshot-frontend-001`）全部命令退出码 0，含目标库断言 |
| 回归 | JUnit 记录 tests=380 / failures=0 / errors=0 / skipped=0；其中 `test_acquisition_snapshot_recovery` 25 项、`test_official_acquisition` 31 项均具名可查 |
| 前端 | `frontend-test.log` 实测 tests 15 / pass 15 / fail 0 |
| 源码漂移 | 两轮 `source-before.json` 与 `source-after.json` 逐一相同 |
| 结论 | **报告所载通过结论采纳。** |

### 驳回项：第 3 条“残余风险”的定性

报告称 `_check_view` 观测快照直连 `model_validate`（`modules/subscriptions.py:251`）“本轮未触发，不构成本轮失败项”。**未触发属实，定性不成立。**

代理方自写探针（真实 PostgreSQL 55433 + 真实 HTTP fixture + 真实 CLI 子进程）实测：

| 路径 | 实测结果 |
|---|---|
| `GET /api/v1/subscription-checks/{id}`（观测快照损坏后） | **500 Internal Server Error** |
| `GET /api/v1/subscriptions/{id}/checks` | **500 Internal Server Error** |
| CLI `python -m kei.acquisition.worker recover <check_id>` | 退出 1，**stderr 输出完整 pydantic ValidationError traceback** |
| recover 后尝试状态 | **仍为 `running`，未提交 `interrupted`** |
| 原损坏 JSON | 未被改写（此项正确） |

该缺陷与 GPT 已在 `codex-report-audit.md` 中采纳并修复的 `_task_view` 缺陷**同源同模式**，仅实体不同（`upstream_observations.snapshot` 对 `acquisition_tasks.snapshot`）。其判据正是本步 Spec“存储快照元数据结构不合法时也应明确失败并可恢复”与 GPT 修复要求第 2 条“恢复能提交 interrupted；错误固定脱敏”。

**裁定：该条不属“阶段外残余风险”，而是 M4.2a 范围内的未修复缺陷。M4.2a 不通过，不进入 M4.2b，修复后须重新交独立复测。**

### 需书面保持的两条边界（同意报告）

1. `available` 仅表示该元数据可解析且与固定 `revision`/`representation` 一致，不证明 CAS 字节完整、许可有效或网络健康。
2. 恢复场景中的 `running` 由 SQL 显式构造，非杀进程试验；真实子进程中断用例仍在 380 项全量内。

## 二、M4.2a 剥离与提交

用户授权提交 M4.1 及以前范围，M4.2a 未通过不得提交。

### 剥离方法

以 `E:/Codex存储/KEICurator-audits/M4.2a/baseline-01`（M4.1 终态，1050 成员）为基准：

- **排除 14 个 M4.2a 新增文件**：`acquisition/official.py`、`api/acquisition.py`、`modules/acquisition.py`、`0005_official_acquisition.py`、`test_official_acquisition.py`、`test_acquisition_snapshot_recovery.py`、6 个 `stages/m4-2a/` 文档、官方 HTTP 调研文档与证据。
- **回滚 19 个被 M4.2a 修改的文件**，其中 17 个从 `M4.1/candidate-01/files` 精确还原；`current-state.md` 与 `stages/README.md` 因基线版本无任何现存副本可精确还原，改以 M4.1 候选版为基底并更新为 M4.1 已验收状态。
- 剥离前已完整备份工作区至 `E:/Codex存储/KEICurator-audits/M4.2a/lead-precommit-worktree-backup/`（未跟踪 64MB tar、tracked patch、被排除文件原件）。

### 剥离后实测（提交前）

- 隔离库 55433 / `kei_curator_test` 重建至 `0004_subscriptions`（15 表）。
- 后端全量 **324 项通过，0 失败 0 错误 0 跳过**，与 M4.1 记录一致。
- `frontend/openapi.json` 重导出后与基线**逐字节一致**；`schema.ts` 与基线一致。
- 前端 lint 0 告警、15 项单元通过、tsc 与构建完成。

### 提交结果（本地，未推送）

| 提交 | 标题 | 规模 |
|---|---|---|
| `de42b61` | `feat(后端): 建立多模态加工、质量发布与订阅检查能力` | 67 文件 |
| `c459bde` | `feat(前端): 接入加工发布工作台并还原银墨灰界面` | 42 文件 |
| `53f4df7` | `docs(设计): 保存加工原型、视觉定稿与原型先行流程` | 380 文件 |
| `6395ec5` | `docs(协作): 记录 M3、M4.1 验收与阶段交接` | 70 文件 |

提交后核验：HEAD 树与 M4.1 基线逐路径比对，**仅 3 个状态文档不同**（为修正 M4.1 已验收的真实状态所作的更新），M4.2a 零残留；`git diff --check` 退出 0；后端 324 项复跑通过。

### 已知未处理项

- 3 个 GLM 报告（`m3/glm-full-acceptance-*`、`m3/glm-incremental-01-*`）存在既有的相对路径断链（`stages/m3/` 下按上层目录书写引用）。这些内容在 M4.1 基线中即已存在，非本次剥离引入；属他人报告原文，未擅自改写。
- `.codex/config.toml` 未被 `.gitignore` 覆盖，按约定排除，未纳入提交。
- M4.2a 全部内容已移出仓库并保留在上述备份目录，待修复完成后重新纳入。

## 三、下一步

1. 修复 `_check_view` 观测快照缺陷（范围与 `_task_view` 修复对齐：`not_saved/available/invalid`、不抛异常、原 JSON 保留、recover 可提交 `interrupted`）。
2. 修复后开发自检，固定新候选，设 `awaiting_glm` 停下。
3. 由**未参与该修复开发**的角色独立复测，再由未参与开发的角色复核。

本文件与提交均由 DeepSeek 执行；不构成跨模型独立验收。
