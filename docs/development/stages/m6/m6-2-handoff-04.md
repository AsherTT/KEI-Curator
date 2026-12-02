# M6.2 增量候选交接 · `M6.2/candidate-04`

2026-12-02。承接 `M6.2/candidate-03`（[三轮交接](m6-2-handoff-03.md)、[DeepSeek 三轮报告](m6-2-independent-test-report-03.md)）与 GPT 三轮只读技术复核（`E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review-03.md`，总体结论 `failed`）。本候选将 `CuratorSessionGuard` 升级为**全序单调读序列 + 同步写互斥计数**，彻底闭合 GPT 复现的两项反向时序 P1，**仅变动 3 个前端文件，其余 29 个文件（含全部 21 个后端/OpenAPI 文件）零字节变化**。

- 候选 32 文件冻结清单：`E:\Codex存储\KEICurator-m6-2\candidate-04\SHA256SUMS`（SHA-256 `e9177558e4f44cc9686b921b831d35fdb36c7e6fe8f401c431f1e5c876101c73`）
- 候选 JSON 清单：`E:\Codex存储\KEICurator-m6-2\candidate-04\manifest.json`
- 相对 `candidate-03` 差异：29 未变、3 修改（`CuratorPage.tsx`、`curator-session-guard.ts`、`curator-delivery.test.ts`）、0 新增。

## 1. 本次修复内容（闭合两项反向时序 P1）

1. **P1-A（先提交再下载导致的禁用卡死/旧错误残留）**：
   - 在 `CuratorSessionGuard`（[curator-session-guard.ts](../../../../frontend/src/features/curator/curator-session-guard.ts)）新增同步写互斥计数 `beginMutation()` / `endMutation(epoch)` / `isMutating()`；
   - [CuratorPage.tsx](../../../../frontend/src/features/curator/CuratorPage.tsx) 在写请求（`submit`/`handleAdmit`/`handleAcquire`/`stop`）挂起期间同时禁用 `LiveReply` 的「下载固定证据」按钮（`disabled={downloading || mutating}`）并在 `download()` 入口校验 `sending || confirming || stopping || guard.current.isMutating()`；
   - 四条写路径成功提交时均调用 `advanceTurn()` 并统一复位 `refreshing=false`、`downloading=false`、`actionError=null`、`fetchError=null`，纵深杜绝下载态或旧错误残留到新轮次。
2. **P1-B（先刷新再轮询导致的已发布退回待质检）**：
   - 将自动轮询（`beginPoll()`）、手动/可见性刷新（`beginRead({ trackAsRefresh: true })`）与下载回查（`beginRead()`）全部纳入统一单调递增序号 `nextSeq` 与已应用高水位 `lastAppliedSeq`；
   - 仅当 `!aborted && epoch 匹配 && turnVersion 匹配 && token.seq > lastAppliedSeq`（`canApplyRead`）时允许应用回包并推进 `markReadApplied(token)`；
   - 因此早发手动/可见性刷新（`seq=1`）若晚于较新轮询（`seq=2`，已应用 `published_deliverable` 并将 `lastAppliedSeq` 推至 `2`）返回，会被无条件丢弃（不覆盖界面、不写错误提示），同时仍由 `isLatestRefresh` 正常释放刷新按钮；正向“先轮询后刷新”仍继续保留续排。
3. **单测扩展**：
   - [curator-delivery.test.ts](../../../../frontend/tests/unit/curator-delivery.test.ts) 新增 2 项反向时序与三段刷新重叠回归测试（总计 **26/26** passed）。

## 2. 开发自检结果

- `pwsh -NoProfile -File scripts/frontend.ps1 -Action check`（退出码 0）：
  - `oxlint src tests`：0 warnings, 0 errors（87 files）
  - `npm test`：26 passed, 0 failed, 0 skipped
  - `tsc --noEmit && vite build`：退出码 0（264ms）
- `git -c core.whitespace=cr-at-eol diff --check`：退出码 0
- 后端 21 文件与 `E:\Codex存储\KEICurator-m6-2\backend-candidate\SHA256SUMS` 比对：0 漂移。

## 3. DeepSeek (`dsh`, READ-ONLY) 精准收口复验范围

请保留 `deepseek-acceptance-01/02/03` 不动，将本轮证据落盘至 `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-04\`，输出报告 `docs/development/stages/m6/m6-2-independent-test-report-04.md`：
1. 入场/收尾核对 `candidate-04/SHA256SUMS` 32 文件与 `backend-candidate/SHA256SUMS` 21 文件均 0 mismatch，且相对 `candidate-03` 仅 3 文件变化。
2. 独立复跑 `scripts/frontend.ps1 -Action check`（87 文件 lint 0/0、26/26 单测、build 退出 0）。
3. 在真实浏览器（`dsh-browser-cdp` + Vite 预览 + 隔离可控桩）中复验 4 项核心场景并目视截图：
   - **反向 P1-A（先提交 B 再尝试下载 A）**：在 A 轮已发布页输入 B 轮并提交（挂起 POST），验证「下载固定证据」按钮立即进入 `disabled`（且页面不发出 A 下载请求）；B 轮提交成功后验证新轮次「下载固定证据」与「新对话」均为可用态、无错误条；
   - **反向 P1-B（先刷新后轮询，且手动与可见性双入口）**：在 `queued_check` 页先点击手动刷新（或触发 `visibilitychange`）并挂起其 GET（携带较早的 `pending_quality_review` 快照）；等待 2000ms 后发自动轮询 GET 返回 `published_deliverable` 并显示已发布证据；随后放行较早挂起的刷新 GET，验证界面**保持 `published_deliverable` 与固定证据下载入口**（绝不退回 `pending_quality_review`），刷新按钮恢复可用且无后续泄漏定时；
   - **正向保留验证**：复跑“先轮询后刷新（续排存活）”与“下载回查抢占手动刷新（按钮恢复）”，确认两项原有修复零回归。
4. 完整清理临时服务、验证端口全空及 `55432`/`55433` 状态与精确目录统计（真实动态时间戳）。
