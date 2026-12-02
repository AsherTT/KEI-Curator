# M6.2 增量候选交接 · `M6.2/candidate-02`

2026-12-02。承接 `M6.2/candidate-01`（[首轮交接](m6-2-handoff.md)、[DeepSeek 首轮独立报告](m6-2-independent-test-report.md)）与 GPT 代码级技术复核意见（`E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review.md`，总体结论 `failed`）。本候选仅做前端 P1/P2 修复与单测加固，**21 个后端与 OpenAPI 文件及 2 个规格索引文件保持零字节变更**。

- 候选 32 文件冻结清单：`E:\Codex存储\KEICurator-m6-2\candidate-02\SHA256SUMS`（SHA-256 `049078c85b2ad093aaec967b5c702cefe71ef91e1b91ff9d8c5409c51b7790d2`）
- 候选 JSON 清单：`E:\Codex存储\KEICurator-m6-2\candidate-02\manifest.json`
- 相对 `candidate-01` 差异：26 文件完全未变（含全部 21 个后端/OpenAPI 文件）、5 个前端文件修改、1 个前端文件新增。

## 1. 本次修复范围（逐项对应 GPT 复核与 DeepSeek P2）

1. **P1 — 消除旧请求覆盖新对话或取消状态的竞态**：
   - 新增 [curator-session-guard.ts](../../../../frontend/src/features/curator/curator-session-guard.ts)（`CuratorSessionGuard`：会话 epoch + 单调读序号 `seq` + `AbortController` 管控）。
   - [CuratorPage.tsx](../../../../frontend/src/features/curator/CuratorPage.tsx) 将自动轮询、手动刷新（`refreshTask`）、`visibilitychange` 刷新、下载失败回查 GET 以及 `submit / admit / acquire / stop` 全部纳入 epoch/seq 守卫；点击「新对话」与卸载时递增 epoch 并中止在途读请求；`stop` 进行期间禁用「新对话」；所有写操作前后作废在途读请求，彻底阻断旧响应复活已清空或已取消的任务。
2. **P2-1 — 修复欢迎页第 3 条快捷示例死胡同**：
   - [CuratorPage.tsx](../../../../frontend/src/features/curator/CuratorPage.tsx) 将第 3 条快捷示例替换为受控官方目录已实测覆盖的「请找英国商业人口的官方统计表，仅用于内部分析。」。
3. **P2-2 — 修复路由错误边界跨路由状态滞留**：
   - [App.tsx](../../../../frontend/src/App.tsx) 引入 `RoutedErrorBoundary`，按已提交路由位置（`pathname + search + hash`）通过 `componentDidUpdate` 复位 `hasError`，浏览器后退/前进或切换目标路由后自动恢复。
4. **P2-3 — 修复错误后「重新查询」与取消 409 状态回查**：
   - [CuratorPage.tsx](../../../../frontend/src/features/curator/CuratorPage.tsx) 点击「重新查询」直接调用 `refreshTask(id)` 发起真实 GET（覆盖非轮询阶段）；取消返回 `409` 时主动调用 `refreshTask(task.id)` 同步最新服务端状态。
5. **P2-4 — 对齐待确认取消入口与准入后撤权控件态**：
   - [InvestigationCards.tsx](../../../../frontend/src/features/curator/InvestigationCards.tsx) 在 `InvestigationPanel` 为 `awaiting_admission` 阶段补齐「取消任务」按钮；在 `AcquisitionConfirmCard` 检测 `acquisition.blocked_reason`，展示红色阻断提示并禁用「提交获取任务」。
6. **P2-5 — 收紧固定证据 `?sha256=` 小写校验**：
   - [client.ts](../../../../frontend/src/api/client.ts) 将 `CURATOR_SHA256_QUERY` 收紧为严格小写 `/^\?sha256=([0-9a-f]{64})$/`，与后端 `api/curator.py` 保持一致；拆出可独立单测的 `curatorEvidenceBlob`。
7. **前端单测加固**：
   - [curator-delivery.test.ts](../../../../frontend/tests/unit/curator-delivery.test.ts) 补齐：自洽响应字节与 URL pin 独立冲突拒绝、字节篡改/长度不符/正常三值一致、同任务不同 `step_id` 及大写参数/十六进制拒绝，以及 `CuratorSessionGuard` 慢刷新-新对话、慢读-取消、旧取消-新对话三组乱序异步竞态测试（总计 21 项单测）。

## 2. 开发自检结果

- `pwsh -NoProfile -File scripts/frontend.ps1 -Action check`（退出码 0）：
  - `oxlint src tests`：0 warnings, 0 errors（87 files）
  - `npm test`：21 passed, 0 failed, 0 skipped
  - `tsc --noEmit && vite build`：退出码 0（255ms）
- `git -c core.whitespace=cr-at-eol diff --check`：退出码 0
- 后端 21 文件与 `E:\Codex存储\KEICurator-m6-2\backend-candidate\SHA256SUMS` 比对：0 漂移。

## 3. DeepSeek (`dsh`, READ-ONLY) 增量复验范围

请保留首轮 `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-01\` 原始证据不动，将本轮复验证据落盘至 `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-02\`，撰写增量独立验收报告 `docs/development/stages/m6/m6-2-independent-test-report-02.md`：
1. 校验 `candidate-02` 32 文件入场/收尾零漂移，并核对 21 个后端文件与 `candidate-01` 完全一致。
2. 独立复跑 `scripts/frontend.ps1 -Action check`（87 文件 lint、21/21 单测、build）。
3. 补齐 GPT 指出的两项双入口计量证据（隔离 `55433` + 本机 `Qwen3-4B`）：
   - 按实际模型调用精确统计父 Agent 与 Curator 规划器两层用量（不得重复累加持久化的 `task.usage`），并分别给出父 Agent 与 Portal 场景的端到端耗时、调用次数与 token/费用；
   - 在同一正式发布与查询 scope 下真实执行 5 次直接 M5 表格查询，记录 `timings_ms`、`median_ms`、`rows` 与 `equal=true`（退出码 0）。
4. 使用 `dsh-browser-cdp` 针对性实测并目视截图验证 `candidate-02` 修复项：
   - 点击欢迎页第 3 条快捷示例直接进入可准入候选（`awaiting_admission`）并可见「取消任务」按钮；
   - 浏览器内受控延迟 `GET /api/v1/curator/tasks/{id}` 实测 P1 竞态：（a）慢刷新未返回前点「新对话」→ 慢响应返回后不得复活旧任务；（b）慢刷新未返回前点「取消任务」→ 慢响应返回后保持取消态不回退；
   - 准入后提交前撤权刷新 → `AcquisitionConfirmCard` 呈现「准入受阻」与禁用「提交获取任务」；
   - 正确命名的 390×844 折叠态与展开态截图（不同 SHA-256）及 1440/390/320 零横向溢出。
5. 完整清理临时服务、销毁临时 schema、停回 `55433` 离线、核实 `55432` 未变，动态生成真实时间戳与准确目录统计。
