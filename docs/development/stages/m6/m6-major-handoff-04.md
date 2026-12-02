# M6 大阶段增量复验交接 · M6/candidate-04

- **日期**：2026-12-02
- **分支与基线**：`codex/m3-processing`（HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`，未提交增量改动）
- **上一轮裁定**：[m6-major-gpt-tech-review-03.md](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-03.md) 确认后端继承、晚到追问与取消竞态、S-1 真实键盘滚动与多行换行、HF 下载归属更正及 12/12 截图回执全部通过；裁定 `needs_fix_before_human_review`，仅要求收口两项：
  1. 修复待准入状态下发送同摘要进度追问（`status="awaiting_admission"` 且 `summary === investigation.summary`）在准入/获取后导致调查卡由原需求轮次移位至追问轮次的问题；
  2. 在新报告中按真实任务分列 `candidate-03` 两次浏览器运行（`6cefbffd` 对应图 `01–06` 与刷新；`fce20a95` 对应图 `06b`），保留原图与旧报告不改动。
- **冻结候选身份（`M6/candidate-04`）**：
  - 清单路径：`E:\Codex存储\KEICurator-m6-major\candidate-04\SHA256SUMS`（40 文件）
  - 清单 SHA-256：`6f169f01b2667ff2aed35aaff0f4c607dd5376c674fdd07e97c0a407e87e1980`
  - 差异清单：`E:\Codex存储\KEICurator-m6-major\candidate-04\manifest.json`
  - 相对 `M6/candidate-03`：**新增 0，修改 2，未变 38**（100% 后端源码与测试、迁移 `0009`/`0010`、`frontend/openapi.json`、`CuratorPage.tsx`、`EvidenceCard.tsx`、`table.tsx`、`executeCuratorSubmit`/`executeCuratorCancel` 均逐字节未变，直接继承 `candidate-02`/`candidate-03` 已核实结果）。

## 1. 相对 M6/candidate-03 的精确变更（仅 2 个前端文件）

| 路径 | 修复说明 |
|---|---|
| `frontend/src/features/curator/curator-session-guard.ts` | 在 `investigationAnchorIndex` 中引入与后端 `curator_tasks.py` 严格互斥的提案状态集合 `PROPOSAL_TURN_STATUSES = {'needs_authorization', 'partial', 'no_results'}`（`_finish` 产生提案只写入上述 `ResultStatus`，而 `_followup` 在待准入/已准入/获取中回显进度只写入 `AcquisitionPhase` 如 `'awaiting_admission'` 或 `'failed'`，两者零交集）。确认后向前定位提案需求轮次时严格限定 `PROPOSAL_TURN_STATUSES.has(item.status)`，彻底杜绝同摘要的待准入进度追问抢占锚点。 |
| `frontend/tests/unit/curator-delivery.test.ts` | 使用与真实后端一致的 `status='awaiting_admission'` 且 `summary === investigation.summary` 追问轮次，覆盖「原需求 → 待准入同摘要追问 → 准入 → 获取 → 失败追问 → 序列化重载」及「范围变更新提案 → 新提案前同摘要追问 → 准入 → 获取 → 追问 → 序列化重载」全序列回归。 |

## 2. 前端开发自检
- `pwsh -NoProfile -ExecutionPolicy Bypass -File scripts/frontend.ps1 -Action check` 退出码 **0**：
  - `oxlint src tests`：87 文件，0 warning，0 error；
  - `node --experimental-strip-types --test tests/unit/*.test.ts`：**30/30 passed，0 failed，0 skipped**；
  - `tsc --noEmit && vite build`：2,395 模块，246 ms 构建通过。

## 3. 独立增量复验范围（DeepSeek `dsh`，严格只读）
1. 入场复算 `candidate-04/SHA256SUMS`（40 文件 0 mismatch），确认相对 `candidate-03` 精确为 0 新增 / 2 修改 / 38 未变；独立复跑 `scripts/frontend.ps1 -Action check`（oxlint 0/0、30/30 单测、build 0）。
2. 使用 `dsh-browser-cdp` 插件（`bcdp_*`，`direct_websocket_cdp_used=false`）在构建产物 `vite preview` + 本地隔离可控桩上，以**同一单条任务 ID**一气呵成实测完整同摘要追问序列并读取调查卡最近一层 `[data-slot="message-scroller-item"]` 的 `data-turn-step-id`、`data-turn-index` 与 `data-message-id`：
   - (a) 初始待准入（`turns[0]` 原需求 `S0`，`status="needs_authorization"`，`summary=inv1.summary`）→ 锚定 `0 / S0`；
   - (b) **准入前发送有效进度追问「现在到哪一步了」**（`turns[1]` `S1`，`status="awaiting_admission"`，`summary === inv1.summary` 逐字相同！）→ 锚定仍为 `0 / S0`；
   - (c) **真实点击确认准入**（`turns[2]` `admit` `S2`，`task.step_id=S2`）→ 锚定仍为 `0 / S0`（绝不移至 `1`）；
   - (d) **真实点击提交获取**（`turns[3]` `acquire` `S3`，`task.step_id=S3`）→ 锚定仍为 `0 / S0`；
   - (e) **真实页面刷新 `page.reload()`** → 恢复后仍为 `0 / S0`；
   - (f) **发送范围变更产生新提案**（`turns[4]` `S4`，`status="needs_authorization"`，新 `proposal_sha256` 与新 `summary=inv2.summary`，`task.step_id=S4`）→ 锚点切换至 `4 / S4`；
   - (g) **新提案准入前再次发送同摘要进度追问「现在到哪一步了」**（`turns[5]` `S5`，`status="awaiting_admission"`，`summary === inv2.summary` 逐字相同！）→ 仍锚定 `4 / S4`；
   - (h) **新提案真实点击准入（`S6`）+ 获取（`S7`）+ 真实刷新 `page.reload()`** → 锚定始终稳定在 `4 / S4`（绝不移至 `5`）！
3. 对本轮全部最终帧逐张调用 `read_image` 目视核对并保留原生回执；停掉临时服务确认端口清空，**最后**生成 `exit-candidate-verify.json` 与 `cleanup-verify.json`（不得在收尾复算后再重启服务）。
4. 写入正式报告 `docs/development/stages/m6/m6-major-acceptance-report-04.md`（保留 `02`/`03` 旧报告原样不动），并单列 `candidate-03` 两条任务轨迹（`6cefbffd` 对应图 `01–06` 与刷新、`fce20a95` 对应图 `06b`）的准确归属表。
