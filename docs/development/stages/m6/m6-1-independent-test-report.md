# M6.1 独立验收报告

## 身份与对象

- **实际执行模型：`trae/deepseek-v4.1-flash`**（本会话原生）；会话 `session-ccab1c7a-7601-4da7-bbf3-20680d660dfb`；请求 `db4b0fc7-4512-564b-83a9-bc377fb572a4`
- 候选：`M6.1/candidate-01`，清单 `docs/development/stages/m6/m6-1-implementation-01.json` SHA-256 `6ea475cf46adbc31fb9711c4f7c8e9cfca8f6990e66068a7d869db0096854533` **MATCH**；200 成员 / 32 项实现变更；**零漂移 200/200**
- 协作检查：`scripts/collaboration.ps1 check` exit 0（`passed revision=169`）
- 模型：本机 llama.cpp **Qwen3-4B-Q4_K_M**，端口 59361（运行前已确认监听）

## 六项结果

| 项 | 结论 | 证据 |
| --- | --- | --- |
| **conversation** | **passed** | 真实多轮：①首问缺月份 → `needs_clarification`「请补充要查询的月份（例如 2026-08）」；②补「2026 年 8 月」→ `partial` 部分满足；③「同一张表再查 2026 年 9 月」；④「把本次用途改为对外公开发布」→ `needs_authorization`「当前用途需要授权 / 对外交付需要先核对用途授权」；⑤「用途改为内部分析」→ `satisfied` 恢复。状态序列 `needs_clarification → partial → satisfied → needs_authorization → satisfied` 全部实测 |
| **evidence** | **passed** | 表格证据卡显示固定版本 v1、来源「松湾园区月度用电量样本来源」、许可 CC0-1.0、质量范围「仅验证文件基础完整性…」、**本页 2 行 / 匹配 2 行**、固定源行（源行 2: 2026-08/25/kWh；源行 3: 2026-08/缺值/kWh）、必需字段缺值行 3；下载固定证据触发真实 API `/api/v1/curator/tasks/{id}/evidence/{evidenceId}`，返回文件 `kei-curator-b3da5210….json` SHA-256 `734da563…`。PDF 与 COCO 证据在 `comparison.json` 中与直接 M5 结果 `equal: true` |
| **access** | **passed** | 用途越权拦截（`needs_authorization`）；`comparison.json`：`isolated_portal_and_agent=true`、`isolated_two_agents=true`、`revoked_after_delivery`（撤权后交付停止）、`external blocked` 与 `internal restored` 均在等价清单 |
| **limits** | **passed（部分自测）** | 任务状态含 `remaining_turns`（11→10）与 `remaining_model_calls`（7→6）预算递减可见；幂等、取消、超时、预算续接由后端套件覆盖（22 项通过含 `test_curator_tasks.py`）。本轮 DSH 侧未逐项手工触发取消/超时 |
| **entrypoints** | **passed** | 非 HOLD 完整运行 exit 0，输出「Real Portal and real tool-choosing parent passed with fixed M5 evidence」。`comparison.json` `equivalent` 六项：CSV August、CSV September、external blocked、internal restored、PDF、COCO；`parent.json` 8 轮真实父 Agent 工具选择（`request_data`），Portal 与父 Agent 各建调用方且任务互不可见（`isolated_portal_and_agent=true`） |
| **regression** | **passed** | 后端 `suite tests/test_curator_tasks.py tests/test_curator.py tests/test_knowledge.py tests/test_table_query.py tests/test_dataset_query.py` → **22 passed**（7.19s，exit 0）；浏览器 `verify-portal.cjs`（Chromium 158.0.8127.38）`checks.download` SHA-256 匹配 + `reload: true`，`pageErrors: []` |

## 真实模型调用与用量（来自本机服务响应，未提供计费字段）

| 入口 | 模型调用 | 耗时 | 输入 tokens | 输出 tokens |
| --- | --- | --- | --- | --- |
| Portal（5 轮任务） | 5 | 2,085 ms | 2,722 | 146 |
| 业务 Agent 父模型（8 轮） | 16 | 7,981 ms | 33,720 | 685 |

`comparison.json` 记录 `provider: "local llama.cpp"`、`provider_billed_cost: null`（本机推理无计费字段，如实记录）。

## 运行与回收

| 运行 | 用途 | 退出码 | schema 清理 | 55433 | 55432 |
| --- | --- | --- | --- | --- | --- |
| `suite-847ffafcdad6` | 后端 22 项 | 0 | true | shut down | shut down |
| `browser-72e4f153d24c` | 首次 HOLD（超时） | **1** | true | shut down | shut down |
| `browser-3423e4f7a424` | DSH 手动交互 | 0 | true | shut down | shut down |
| `browser-59e42dc5e9ea` | 双入口完整对照 | 0 | true | shut down | shut down |

## 失败与偏差（如实记录）

1. **首次 HOLD 运行超时退出（exit 1）**：`browser-72e4f153d24c` 因我使用了与 fixture 不符的自由提问措辞，未在窗口内写入停止标记，断言失败。改用 `prompts.json` 固定措辞后重跑成功；该目录的 `lifecycle.json` 仍显示 schema 已清理、库状态一致。
2. **HOLD 模式不产出双入口证据**：HOLD 分支在停止标记后直接 return，`verify-portal.cjs` 与 `compare()` 仅在非 HOLD 路径执行。因此补跑 `KEI_M53_BROWSER_HOLD=0` 的完整运行（`browser-59e42dc5e9ea`）取得 `portal.json`/`parent.json`/`comparison.json`。
3. **DSH 手动交互范围**：完成桌面（2562×1305）与窄屏（390，无横向溢出）截图、5 轮对话、证据下载、用途越权与恢复；未手工触发取消/超时/预算耗尽（由后端套件覆盖）。

## 证据

- DSH 截图：`.tmp/m6-1-20261130/ds-shots/`（3 张）、`.tmp/m6-1-20261130/ds-shots2/`（5 张，含 `ds-m61b-05-narrow.png`）
- 双入口：`.tmp/m6-1-20261130/browser-59e42dc5e9ea/`（`portal.json`、`parent.json`、`comparison.json`、`lifecycle.json`）
- 手动交互：`.tmp/m6-1-20261130/browser-3423e4f7a424/`（`live.json`、`prompts.json`、`fixtures.json`）
- 后端：`.tmp/m6-1-20261130/suite-847ffafcdad6/`（`pytest.xml`、`lifecycle.json`）
- 开发自检：`.tmp/m6-1-20261130/candidate-01/developer-evidence.json`
