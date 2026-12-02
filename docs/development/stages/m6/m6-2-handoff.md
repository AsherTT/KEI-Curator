# M6.2 候选交接 · `M6.2/candidate-01`

2026-12-01。分支 `codex/m3-processing`，基线 HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`。全部改动保留为未提交工作区变更，待独立测试与技术/审美终审通过后再按用户授权拆分提交。

- 需求规格：[M6.2 缺口调查、来源准入与受控获取](m6-2-spec.md)
- 后端详细交接：`E:\Codex存储\KEICurator-m6-2\m6-2-backend-handoff.md`
- 候选 31 文件冻结清单：`E:\Codex存储\KEICurator-m6-2\candidate-01\SHA256SUMS`（SHA-256 `52978245cfbf4830d31646ec6d29ef563fd04bebcdf80f77b82741cd28b50ad1`）
- 候选 JSON 清单：`E:\Codex存储\KEICurator-m6-2\candidate-01\manifest.json`

## 1. 交付范围（31 文件）

### 后端与契约（21 文件，GPT `codex` 实现）
- 数据库迁移 `backend/migrations/versions/0010_curator_acquisition.py`：`curator_tasks` 新增 `turns`、`investigation`、`acquisition` 三列，保留 `0009` 既有任务可读，支持完整 `0009 -> 0010 -> 0009 -> head`。
- 只读外部候选调查 `backend/src/kei/modules/curator_investigation.py`：面向受控官方目录（`official.py`）、Hugging Face（`huggingface.py`）、Roboflow（`roboflow.py`）及已登记来源输出多候选对比与绑定当前轮次/需求的 `proposal_sha256`，调查与待授权阶段零业务写入。
- 两步显式授权与持久 M4 调度桥 `backend/src/kei/modules/curator_acquisition.py`、`backend/src/kei/acquisition/scheduler.py`、`backend/src/kei/modules/curator_tasks.py`、`backend/src/kei/api/curator.py`、`backend/src/kei/modules/curator_access.py`：
  - `POST /api/v1/curator/tasks/{task_id}/admit` 仅登记/批准来源；
  - `POST /api/v1/curator/tasks/{task_id}/acquire` 再次验权后创建/复用 M4 资产、订阅与检查，并持久化关联；
  - `GET /api/v1/curator/tasks/{task_id}` 只读聚合 12 阶段进度；隔离原件（XLSX/PDF/ZIP）永不提前交付，仅在通过 M1/M3/M5 正式发布（含派生发布）后交付带 `?sha256=` 固定摘要的 `evidence_url`；
  - `POST /api/v1/curator/tasks/{task_id}/cancel/{step_id}` 支持取消并留痕；
  - `backend/src/kei/agents/curator_tools.py` 保留 `request_data`/`get_data_task`，新增 `admit_data_source`/`submit_data_acquisition`/`cancel_data_task` 及 `FUNCTION_TOOLS`；
  - `backend/tests/test_curator_acquisition.py`（13 项测试）与 `frontend/openapi.json`（52 路径、96 Schema）。

### 前端与单测（8 文件，Gemini 实现）
- OpenAPI 类型与客户端：`frontend/src/api/generated/schema.ts`、`frontend/src/api/client.ts`（新增 `admitDataSource`/`submitDataAcquisition`，强化 `curatorEvidencePath` 严格校验同任务路径与 64 位 `?sha256=` 固定摘要，并在 `downloadCuratorEvidence` 中核对响应头与字节完整性）。
- 轻量路由错误边界：`frontend/src/App.tsx` 新增 `RouteErrorBoundary`。
- 对话取数工作区（沿用 8898 银墨灰与 shadcn 语义令牌）：
  - `frontend/src/features/curator/curator-labels.ts`
  - `frontend/src/features/curator/InvestigationCards.tsx`（多候选对比卡 `InvestigationPanel`、来源准入确认表单、提交获取确认卡 `AcquisitionConfirmCard`、四阶段进度卡与深链 `AcquisitionProgressCard`）
  - `frontend/src/features/curator/CuratorSummaryRail.tsx`（桌面右侧“当前需求 / 获取任务”摘要栏，窄屏自动收纳为顶部 `<details>` 折条）
  - `frontend/src/features/curator/CuratorPage.tsx`（服务端 `task.turns` 刷新恢复、欢迎快捷提示、两步确认幂等重试、活跃阶段轮询与切回可见刷新）
- 前端单测：`frontend/tests/unit/curator-delivery.test.ts`（4 项新增单测，全量 19 项）。

### 规格与索引（2 文件）
- `docs/development/stages/m6/m6-2-spec.md`、`docs/development/stages/README.md`。

## 2. 开发自检结果

### 后端自检（GPT，run `919e1979531f`，隔离 `55433/kei_curator_test`）
命令：`backend/.venv/Scripts/python.exe -X utf8 -B "E:/Codex存储/KEICurator-m6-2/guarded-run.py" --full --live`（总退出码 0）：
- `ruff check .`：退出码 0
- `ruff format --check .`：退出码 0（124 文件）
- `mypy`：退出码 0（61 文件，0 问题）
- Alembic `0009 -> 0010 -> 0009 -> head` 往返：退出码 0
- 真实 GOV.UK XLSX 受控获取 + 隔离 + 解析 + 派生发布 + 固定下载 + 撤回 409：退出码 0
- `pytest`：退出码 0（638 passed，0 skipped，含 13 项 M6.2 测试）
- 55433 已回收 schema 并正常停回离线；55432 入场/收尾均离线且控制文件哈希未变；后端 21 文件与冻结 `SHA256SUMS` 零漂移。

### 前端自检（Gemini）
命令：`pwsh -NoProfile -File scripts/frontend.ps1 -Action check`（总退出码 0）：
- `oxlint src tests`：0 warnings, 0 errors（86 files）
- `npm test`：19 passed, 0 failed, 0 skipped（含 `curator-delivery.test.ts` 4 项）
- `tsc --noEmit && vite build`：退出码 0（244ms）
- `git -c core.whitespace=cr-at-eol diff --check`：退出码 0

## 3. 待独立验收项（DeepSeek `dsh`，只读）

请对照 [M6.2 规格必测矩阵](m6-2-spec.md#2-必测验收矩阵m62) 全部 6 项独立实测，**不得修改任何产品代码**，所有证据、日志与截图落盘至 `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-01\`，正式测试报告写入 `docs/development/stages/m6/m6-2-independent-test-report.md`：
1. 核对 `E:\Codex存储\KEICurator-m6-2\candidate-01\SHA256SUMS` 前后 31 文件零漂移。
2. 后端全量与迁移/真实 GOV.UK 回归（仅用隔离 `55433/kei_curator_test`，严禁触碰 `55432`；测试结束后确保 `55433` 停回离线）。
3. 前端 `scripts/frontend.ps1 -Action check`。
4. 完整核对 `investigation`、`authorization`、`acquisition_lifecycle`、`idempotency_recovery`。
5. 双入口 `entrypoints`：使用本机真实模型（`.tmp/m6-1-20261130/model/llama-b12855/llama-server.exe` + `Qwen3-4B-Q4_K_M.gguf`）分别实测 Portal 与真实父 Agent（function calling）走通 M6.2 受控获取链路，记录两层模型调用次数、耗时、token/费用字段并与直接 M5 查询对照；如本机未配置正式 Roboflow 凭据则如实标记带现场凭据项 `not run` / `blocked` 并附证据，不得虚报。
6. `regression_ui`：必须实际调用 `dsh-browser-cdp` 在桌面（1440px）与窄屏（390px / 320px）交互验证欢迎快捷示例、候选对比卡、来源准入表单、提交获取确认卡、进度卡与深链、右侧栏收纳、刷新恢复多轮历史、键盘回车提交与无横向溢出，并亲自查看截图与记录视觉结论。
