# M6 大阶段增量复验交接 · M6/candidate-03

- **日期**：2026-12-02
- **分支与基线**：`codex/m3-processing`（HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`，未提交增量改动）
- **上一轮裁定**：[m6-major-gpt-tech-review-02.md](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-02.md) 确认后端 SPX-1/SPX-2、OpenAPI、672 项后端测试与 14 张截图回执全部通过；裁定 `needs_fix_before_human_review`，仅要求修复两处前端问题、补验 S-1 真实键盘滚动与长文本换行、并更正两个 HF 任务的下载证据归属。
- **冻结候选身份（`M6/candidate-03`）**：
  - 清单路径：`E:\Codex存储\KEICurator-m6-major\candidate-03\SHA256SUMS`（40 文件）
  - 清单 SHA-256：`40c444fff96a6f64fe91c371891667456679c34bf710e2e7816baab6490c7070`
  - 差异清单：`E:\Codex存储\KEICurator-m6-major\candidate-03\manifest.json`
  - 相对 `M6/candidate-02`：**新增 0，修改 3，未变 37**（100% 后端文件、迁移 `0010`、`frontend/openapi.json`、`table.tsx`、`EvidenceCard.tsx` 均逐字节未变，直接继承 `candidate-02` 已核实的后端/OpenAPI/SPX-1/SPX-2 后端与 Qwen3-4B 实测证据）。

## 1. 相对 M6/candidate-02 的精确变更（仅 3 个前端文件）

| 路径 | 修复项 |
|---|---|
| `frontend/src/features/curator/curator-session-guard.ts` | 1) 为 `CuratorSessionGuard` 引入单调写序号 `MutationToken`（`beginMutation` / `isLatestMutation` / `endMutation`），抽离生产写处理函数 `executeCuratorSubmit` 与 `executeCuratorCancel`；取消启动时立即递增写序号并清理 `sending`/`pending`，使任何晚到的追问成功或失败回包均无法覆盖取消态或恢复旧进度/下载入口。<br>2) 修正 `investigationAnchorIndex`：在 `admit`/`acquire` 将 `task.step_id` 更新为确认动作 ID 后，向前定位生成当前提案的需求 `message` 轮次（优先匹配 `investigation.summary` 且排除 `failed`），同时覆盖确认前追问、确认后正常/失败追问与真实范围变更产生新提案。 |
| `frontend/src/features/curator/CuratorPage.tsx` | 接入 `executeCuratorSubmit`、`executeCuratorCancel` 及 `handleAdmit`/`handleAcquire` 的 `isLatestMutation` 保护；在 `MessageScrollerItem` 上透传 `data-turn-step-id` 与 `data-turn-index` 便于精准定位归属轮次容器。 |
| `frontend/tests/unit/curator-delivery.test.ts` | 使用真实区分的 `message`/`admit`/`acquire`/`followup` UUID 覆盖 `investigationAnchorIndex` 全部场景（含确认前追问、确认后追问与范围变更），并直接测试生产函数 `executeCuratorSubmit` 与 `executeCuratorCancel` 的三种逆序交叠场景（取消先成后追问返回待质检/已发布、取消先成后追问失败、取消在途时旧追问先返）。前端单测升至 **30/30**。 |

## 2. 前端开发自检
- `pwsh -NoProfile -ExecutionPolicy Bypass -File scripts/frontend.ps1 -Action check` 退出码 **0**：
  - `oxlint src tests`：87 文件，0 warning，0 error；
  - `node --experimental-strip-types --test tests/unit/*.test.ts`：**30/30 passed，0 failed，0 skipped**；
  - `tsc --noEmit && vite build`：2395 模块，242ms 构建通过。

## 3. 独立增量复验范围（DeepSeek `dsh`，严格只读）
1. 入场/收尾复算 `candidate-03/SHA256SUMS`（40 文件 0 mismatch），确认相对 `candidate-02` 仅上述 3 个前端文件变化、37 文件未变（含 100% 后端与 OpenAPI）。
2. 独立复跑 `scripts/frontend.ps1 -Action check`（确认 oxlint 0/0、30/30 单测、build 退出 0）。
3. 使用 `dsh-browser-cdp` 插件（`bcdp_*`，`direct_websocket_cdp_used=false`）在构建产物 `vite preview` + 本地隔离可控桩上实测四项：
   - **调查卡锚点稳定**：真实不同 `message`/`admit`/`acquire` step ID 下，检查调查卡最近一层 `[data-slot="message-scroller-item"]` 的 `data-turn-step-id` / `data-turn-index`，验证正常追问、失败追问、刷新后仍属于原需求轮次，仅在范围变更产生新提案后切换并稳定在新提案轮次；
   - **追问晚到不覆盖取消**：待质检（及已发布回包）任务先发进度追问挂起，再点取消并先返回 `cancelled`，再放行旧追问成功/失败回包，确认页面保持 `cancelled`、不恢复进度卡或旧下载入口、无污染错误条；
   - **S-1 真实键盘聚焦滚动与真实多行换行**：在 M6.1 与 HF 表格的窄屏可横滚视口（`390×844`）中，用真实 Tab 键进入 `role="region"` 容器后发送真实可信 `ArrowRight` 键（严禁脚本赋值 `el.scrollLeft` 或 `el.focus()`），记录同一元素的 `activeElement`、按键前后 `scrollLeft` 增量与页面 `overflow_x=0`；对含长文本单元格用 `Range.getClientRects()` 行数 ≥ 2 与清晰原图实证真实多行换行；
   - **证据归属更正**：在 `docs/development/stages/m6/m6-major-acceptance-report-03.md` 中明确更正上一轮两个 HF 任务下载证据归属（浏览器三值 `d03f5dba…` 与 19,163 B 落盘归 `84899d34` step `187f7f5d`；`0e90679e` step `6e5da4ae` 为独立发布/HTTP 头与展示记录），保留原报告 `m6-major-acceptance-report-02.md` 不改动。
4. 对本轮全部最终截图逐张调用 `read_image` 目视核对并保留原生回执，干净停掉临时服务与端口，产出正式增量报告 `docs/development/stages/m6/m6-major-acceptance-report-03.md` 与证据目录 `E:\Codex存储\KEICurator-m6-major\deepseek-major-03\`。
