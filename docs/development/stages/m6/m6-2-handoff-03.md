# M6.2 增量候选交接 · `M6.2/candidate-03`

2026-12-02。承接 `M6.2/candidate-02`（[二轮交接](m6-2-handoff-02.md)、[DeepSeek 二轮报告](m6-2-independent-test-report-02.md)）与 GPT 二轮只读技术复核意见（`E:\Codex存储\KEICurator-m6-2\m6-2-gpt-tech-review-02.md`，总体结论 `failed`）。本候选仅改动 3 个前端文件以闭环 GPT 复现的 3 项前端竞态/控件缺陷，**其余 29 个文件（含全部 21 个后端/OpenAPI 文件、2 个规格索引与 6 个其它前端文件）零字节变更**。

- 候选 32 文件冻结清单：`E:\Codex存储\KEICurator-m6-2\candidate-03\SHA256SUMS`（SHA-256 `ae522348777f614d908970aab24bae48a6118f76c077525785036fb032f86a3f`）
- 候选 JSON 清单：`E:\Codex存储\KEICurator-m6-2\candidate-03\manifest.json`
- 相对 `candidate-02` 差异：29 未变、3 修改（`CuratorPage.tsx`、`curator-session-guard.ts`、`curator-delivery.test.ts`）、0 新增。

## 1. 本次修复内容（逐项对应 GPT 二轮复核 3 项阻断/缺陷）

1. **P1-1 — 活动任务自动轮询遇手动/可见性刷新不再停住**：
   - 将轮询、手动刷新与下载回查核心回调抽离到 [curator-session-guard.ts](../../../../frontend/src/features/curator/curator-session-guard.ts)（`executeCuratorPollTick` / `executeCuratorRefresh` / `executeCuratorDownload`）并由 [CuratorPage.tsx](../../../../frontend/src/features/curator/CuratorPage.tsx) 直接调用。
   - 在 `executeCuratorPollTick` 中，当本次自动轮询因较新的手动刷新或状态读序号变化（`guard.currentSeq() !== seqBefore`）而丢弃旧响应体时，只要当前轮询 effect 未被中止且会话 `epoch` 未重置，仍显式调度下一轮定时（`scheduleNext(modelInFlight ? 350 : 2000)`），杜绝自动轮询提前终止。
2. **P1-2 — 同对话推进新轮次后旧下载失败不再覆盖新轮次**：
   - 在 `CuratorSessionGuard` 中新增单调轮次计数 `turnVersion` 与 `advanceTurn()` / `isTurnCurrent(epoch, turnVersion)`；所有写操作（`submit` / `handleAdmit` / `handleAcquire` / `stop`）前后及 `resetSession()` 均推进 `turnVersion` 并同步复位 `downloading`。
   - `executeCuratorDownload` 启动时同时捕获 `(epoch, turnVersion)`；若下载失败时 `turnVersion` 已推进，直接退出不触发回查 GET、不污染错误提示、不覆盖新轮次、也不误改后续轮次的下载态。
3. **P2 — 下载回查抢占手动刷新不再卡住刷新按钮**：
   - 在 `CuratorSessionGuard` 中新增 `latestRefreshSeq` 与 `isLatestRefresh(token)`；仅手动/可见性刷新传入 `beginRead({ trackAsRefresh: true })`，下载失败回查调用普通 `beginRead()` 不覆盖 `latestRefreshSeq`。
   - 当下载回查中止挂起的手动刷新时，后者 `finally` 满足 `guard.isLatestRefresh(token) === true`，正确执行 `setRefreshing(false)`，刷新按钮恢复可用。
4. **生产回调级单测覆盖**：
   - [curator-delivery.test.ts](../../../../frontend/tests/unit/curator-delivery.test.ts) 新增 4 组直接驱动生产导出函数 `executeCuratorPollTick` / `executeCuratorRefresh` / `executeCuratorDownload` 的可控 Promise 乱序回归测试（总计 24 项单测）。

## 2. 开发自检结果

- `pwsh -NoProfile -File scripts/frontend.ps1 -Action check`（退出码 0）：
  - `oxlint src tests`：0 warnings, 0 errors（87 files）
  - `npm test`：24 passed, 0 failed, 0 skipped
  - `tsc --noEmit && vite build`：退出码 0（276ms）
- `git -c core.whitespace=cr-at-eol diff --check`：退出码 0
- 后端 21 文件与 `E:\Codex存储\KEICurator-m6-2\backend-candidate\SHA256SUMS` 比对：0 漂移。

## 3. DeepSeek (`dsh`, READ-ONLY) 精准收口复验范围

请保留 `deepseek-acceptance-01\` 与 `deepseek-acceptance-02\` 原始证据不动，将本轮复验证据落盘至 `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-03\`，输出报告 `docs/development/stages/m6/m6-2-independent-test-report-03.md`：
1. 入场/收尾核对 `candidate-03/SHA256SUMS` 32 文件零漂移，核对相对 `candidate-02` 仅 3 文件变化且后端 21 文件零漂移（沿用已采纳的首轮后端 638 pytest 与二轮双入口计量/直接 M5 5 次计时，无需重跑后端全量或本地 LLM）。
2. 独立复跑 `scripts/frontend.ps1 -Action check`（87 文件 lint 0/0、24/24 单测、build 退出 0）。
3. 在真实浏览器（`dsh-browser-cdp` + Vite 预览）中实测全部 5 项竞态与恢复场景并目视截图：
   - 活动轮询（`queued_check`）与手动/可见性刷新重叠返回同一阶段 → 旧轮询不覆盖且下一轮自动轮询继续触发并推进界面；
   - 同任务新轮次提交成功后旧固定证据下载失败 → 页面保持新轮次不回退为旧任务/失败态，下载控件恢复；
   - 下载失败回查抢占进行中的手动刷新 → 回查完成后刷新与下载控件均恢复可点击（不卡「正在刷新…」）；
   - 保留重跑原 P1-A（慢刷新 vs 新对话）与原 P1-B（慢刷新 vs 取消任务）。
4. 完整清理临时服务、临时 schema（如启用了 55433 则停回 `shut down`）、确认 `55432` 未变、准确统计目录文件数与字节数（使用真实动态时间戳）。
