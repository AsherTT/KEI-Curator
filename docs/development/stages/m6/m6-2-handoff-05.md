# M6.2 增量候选交接 · `M6.2/candidate-05`

2026-12-02。承接 `M6.2/candidate-04`（[四轮交接](m6-2-handoff-04.md)、[DeepSeek 四轮报告](m6-2-independent-test-report-04.md)）与 GPT 四轮只读技术复核（`E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review-04.md`，总体结论 `failed`）。本候选闭合 GPT 四轮复现的「旧轮询先返 401/404、较新刷新随后成功时丢失任务 ID」回归，并要求五轮复验**严格通过指定 `dsh-browser-cdp` 插件（`bcdp_*`）执行真实浏览器操作**，**仅变动 3 个前端文件，其余 29 文件（含全部 21 后端/OpenAPI 文件）零字节变化**。

- 候选 32 文件冻结清单：`E:\Codex存储\KEICurator-m6-2\candidate-05\SHA256SUMS`（SHA-256 `2c56b58f7c5b5aef107e9690519e8bddffa795a4fbe0fb41abeb1b3dc33c2869`）
- 候选 JSON 清单：`E:\Codex存储\KEICurator-m6-2\candidate-05\manifest.json`
- 相对 `candidate-04` 差异：29 未变、3 修改（`CuratorPage.tsx`、`curator-session-guard.ts`、`curator-delivery.test.ts`）、0 新增。

## 1. 本次修复内容

1. **P1 — 修复旧轮询 401/404 与较新刷新重叠时丢失任务 ID 的回归**：
   - 在 `CuratorSessionGuard`（[curator-session-guard.ts](../../../../frontend/src/features/curator/curator-session-guard.ts)）新增 `canApplyError(token, signal)`：`canApplyRead(token, signal) && token.seq === this.nextSeq`。仅当**没有更新的读请求在途**时，才允许 401/404 清理会话或写入错误提示；若已有更新的刷新/读请求在途，旧轮询 401/404 不清理会话、不写错误并继续按计划续排轮询。
   - 在 `executeCuratorPollTick` / `executeCuratorRefresh` 成功写回时调用 `syncTaskId?.(next.id)`，[CuratorPage.tsx](../../../../frontend/src/features/curator/CuratorPage.tsx) 同步更新内存 `id` 与 `sessionStorage`，确保页面状态、持久 ID、下一次轮询与下一条消息始终绑定同一任务。
   - 单独收到有效 401/404（无更新读在途）仍保持清理 `id` / `task` / `sessionStorage` 且停止轮询的既有行为。
2. **单测补齐**：
   - [curator-delivery.test.ts](../../../../frontend/tests/unit/curator-delivery.test.ts) 新增回归用例覆盖 `401` 与 `404` 两种错误码：先轮询、后刷新、旧 401/404 先到不丢任务 ID 且保留续排、随后刷新成功恢复阶段；以及无更新读在途时单独有效 401/404 正常清理会话（总计 **27/27** passed）。

## 2. 开发自检结果

- `pwsh -NoProfile -File scripts/frontend.ps1 -Action check`（退出码 0）：
  - `oxlint src tests`：0 warnings, 0 errors（87 files）
  - `npm test`：27 passed, 0 failed, 0 skipped
  - `tsc --noEmit && vite build`：退出码 0（251ms）
- `git -c core.whitespace=cr-at-eol diff --check`：退出码 0
- 后端 21 文件与 `E:\Codex存储\KEICurator-m6-2\backend-candidate\SHA256SUMS` 比对：0 漂移。

## 3. DeepSeek (`dsh`, READ-ONLY) 五轮复验要求（强制使用 `bcdp_*` 插件工具）

请保留 `deepseek-acceptance-01..04` 原始证据不动，将本轮证据落盘至 `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-05\`，输出报告 `docs/development/stages/m6/m6-2-independent-test-report-05.md`：
1. 入场/收尾校验 `candidate-05/SHA256SUMS` 32 文件与 `backend-candidate/SHA256SUMS` 21 文件均 0 mismatch，核对相对 `candidate-04` 仅 3 文件变化。
2. 独立复跑 `scripts/frontend.ps1 -Action check`（87 文件 lint 0/0、27/27 单测、build 退出 0）。
3. **强制通过 `dsh-browser-cdp` 指定插件工具（`bcdp_status`、`bcdp_navigate`、`bcdp_script`、`bcdp_screenshot` 等，严禁跳过插件直连 WebSocket CDP 端口！）**在真实浏览器 + Vite preview + 本地隔离桩上实测：
   - **受影响核心流程 A（旧轮询 401 与 404 先到 + 较新刷新随后成功）**：载入 `queued_check` → 挂起自动轮询 GET → 点击手动刷新挂起较新 GET → 先放行旧轮询返回 `401`（另测一次 `404`）→ 再放行较新刷新返回 `200 discovered` → 验证页面显示 `已发现固定版本`、`sessionStorage` 保留原任务 ID、下一轮自动轮询继续发出、随后输入提交新消息时 `openCuratorSession()` 调用为 **0** 且 `POST /api/v1/curator/tasks` 的 `task_id` 等于**原任务 ID**；
   - **受影响核心流程 B（单独有效 401/404 清理）**：无更新读在途时返回 401/404 → 验证错误提示可见、`sessionStorage` 清空、不再续发自动轮询；
   - **顺带用 `bcdp_*` 复核四轮两项反向 P1（提交挂起禁旧下载 & 早发刷新不回退已发布）**，补齐本候选的真实 `bcdp_*` 插件取证。
4. 完整清理临时服务、核实全部端口释放、`55432` 未变、`55433` 离线、精确目录统计与无 C 盘残留。
