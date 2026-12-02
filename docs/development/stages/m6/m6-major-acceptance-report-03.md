# M6/candidate-03 大阶段增量验收报告（DeepSeek / dsh 独立只读复验）

- **日期**：2026-12-02
- **验收角色**：DeepSeek（`dsh`）独立只读测试与真实浏览器验收
- **交接基线**：[m6-major-handoff-03.md](m6-major-handoff-03.md)
- **冻结候选**：`M6/candidate-03`（`E:\Codex存储\KEICurator-m6-major\candidate-03\SHA256SUMS`，40 文件）
- **上一轮裁定**：[m6-major-gpt-tech-review-02.md](file:///E:/Codex存储/KEICurator-m6-major/m6-major-gpt-tech-review-02.md)（`needs_fix_before_human_review`）
- **本轮证据目录**：`E:\Codex存储\KEICurator-m6-major\deepseek-major-03\`
- **本报告未改动**：[m6-major-acceptance-report-02.md](m6-major-acceptance-report-02.md) 保持原样（31,451 字节，SHA-256 `6ace1d52428b0905494536548534452750634be4ab17bf748f37ec4070c8edc5`）

## 0. 结论摘要

| 验收项 | 结果 |
|---|---|
| 入场 `candidate-03` 40 文件复算 | **40/40 ok，0 mismatch，0 missing**；清单 SHA-256 `40c444fff96a6f64fe91c371891667456679c34bf710e2e7816baab6490c7070` |
| 相对 `candidate-02` 差异 | **新增 0、修改 3、未变 37、移除 0**（与交接声明一致） |
| 独立 `frontend.ps1 -Action check` | **退出码 0**：oxlint 87 文件 0 warning / 0 error；`node --test` **30/30 passed，0 failed，0 skipped**；`tsc --noEmit && vite build` 成功（2,395 模块，253 ms） |
| 场景 1 §1.1 调查卡锚点 | **通过**：正常追问、失败追问、真实刷新后均锚定 `index=0 / S0`；仅真实范围变更后切换 `index=5 / S5`，并在新 admit/acquire/追问后保持 |
| 场景 2 §1.2 晚到追问不覆盖取消 | **通过**：待质检成功、已发布成功、HTTP 500 三类晚到回包均未覆盖已成功取消 |
| 场景 3 §4 S-1 真实键盘与换行 | **通过**：真实 Tab 第 7 步命中 region；真实 ArrowRight 使 `scrollLeft` 0 → 461（M6.1）/ 698（HF）；`Range.getClientRects()` 行数 7/10 与 3/7/8；页面 `overflow_x=0` |
| 收尾复算 | **40/40 ok，0 mismatch**；临时端口 4173/4318 已关闭；55432/55433 全程未监听、未触碰 |
| 截图回执 | 12 张最终帧，逐张原生 `read_image` 成功回执 |

**继承声明（不重跑）**：因后端源码、迁移 `0010`、`frontend/openapi.json` 与生成类型在本候选相对 `candidate-02` 逐字节未变（见 §1），本轮**完整继承** `candidate-02` 已由 GPT 复核通过的后端结论：672 项 pytest 全量（0 failed/errors/skipped）、Ruff/format/mypy、SPX-1 与 SPX-2 后端 HTTP 探针、Qwen3-4B 真实模型计量（本轮定向 3,967.84 ms / 2,747 prompt / 437 completion / CNY 0）。本轮**未启动 55433 数据库、未运行后端 pytest、未访问 55432**。

## 1. 入场零漂移与相对 candidate-02 精确差异

### 1.1 入场复算（`entry-candidate-verify.json`）

- 清单文件：`E:\Codex存储\KEICurator-m6-major\candidate-03\SHA256SUMS`
- 清单 SHA-256：`40c444fff96a6f64fe91c371891667456679c34bf710e2e7816baab6490c7070`（与交接预期一致）
- `manifest.json` SHA-256：`c4f43da7cbd26ff8df2a3f2e076aad703d4b0a6ab56ee1d6067b8bdb27869373`
- 行数 40、唯一路径 40、重复 0；逐行复算 **ok=40 / mismatch=0 / missing=0**

### 1.2 相对 candidate-02（`candidate-diff-vs-02.json`）

| 类别 | 数量 | 明细 |
|---|---|---|
| 新增 | **0** | — |
| 修改 | **3** | `frontend/src/features/curator/curator-session-guard.ts`、`frontend/src/features/curator/CuratorPage.tsx`、`frontend/tests/unit/curator-delivery.test.ts` |
| 未变 | **37** | 含 100% 后端源码与测试、迁移 `0009`/`0010`、`frontend/openapi.json`、`frontend/src/api/generated/schema.ts`、`frontend/src/components/ui/table.tsx`、`EvidenceCard.tsx`、`InvestigationCards.tsx` |
| 移除 | **0** | — |

对照基线 `candidate-02/SHA256SUMS`（SHA-256 `582aef70f1610b1cd5a6828939510e8b5696f7e5267e9316c9d33a8810aaf0cc`）逐键比对得出。**结论**：`candidate-03` 仅含交接声明的 3 处前端修复，后端与契约零改动，故后端/OpenAPI/672 pytest/SPX-1/SPX-2 与 Qwen3-4B 实测结论均**完整继承自 `candidate-02`**，本轮不重复执行。

## 2. 独立前端工程检查

命令：`pwsh -NoProfile -ExecutionPolicy Bypass -File scripts/frontend.ps1 -Action check`
日志：`deepseek-major-03/logs/frontend-check.log`（7,070 字节）

| 步骤 | 结果 |
|---|---|
| `oxlint src tests` | `Found 0 warnings and 0 errors`，**87 文件**，96 rules，10 ms |
| `node --experimental-strip-types --test tests/unit/*.test.ts` | `tests 30 / pass 30 / fail 0 / cancelled 0 / skipped 0 / todo 0`，104.19 ms |
| `tsc --noEmit && vite build` | 成功，**2,395 modules transformed**，`built in 253ms` |
| 整体退出码 | **0** |

单测覆盖的两条新增用例（与交接 §1 对应）在日志中可见：
- `模型额度用尽但已绑定获取时仍允许状态追问，且确认后真实不同 step_id 下调查锚点与失败摘要均正确`
- `先发状态追问再点击取消时，晚到的追问成功或失败响应均不能覆盖已取消态或恢复进度/下载入口`

## 3. 真实 `bcdp_*` 插件三项场景实测

**测试台**：以刚构建的 `frontend/dist` 启动临时 `vite preview`（`127.0.0.1:4173`），其 `/api` 反向代理到 `127.0.0.1:4318` 的**本地隔离可控 HTTP 桩**；桩脚本与种子数据全部位于 `deepseek-major-03/stubs/`，不出该目录。
**工具合规**：所有浏览器导航、点击、文本输入、真实键盘按键与截图**均通过 `dsh-browser-cdp` 插件原生工具**（`bcdp_script` / `bcdp_js` / `bcdp_click` / `bcdp_fill` / `bcdp_navigate` / `bcdp_screenshot`）完成；`direct_websocket_cdp_used=false`，未直连 Chrome WebSocket CDP。截图前统一隐藏插件光标遮罩 `#ego-agent-cursor-overlay`，不改变应用 DOM 语义。
**结构化证据**：`deepseek-major-03/probes/bcdp-scenarios-03.json`。

### 3.1 场景 1 — §1.1 调查卡锚点稳定（真实区分 step ID）

任务 `fce20a95-6374-4c5c-847e-f6e519e66bf6`，真实服务端轮次结构：

| index | step_id | action |
|---|---|---|
| 0 | `675a1c74-6333-4f43-8cdf-dc069981303d` | `message`（原需求，summary = investigation.summary） |
| 1 | `06352b84-46ec-43cb-889f-380163914515` | `admit` |
| 2 | `01f10f2f-0c38-4408-871d-960cf2c1aec0` | `acquire`（`task.step_id` 同为该 ID） |

判定方式：DOM 查询包含「提案摘要」/ `InvestigationPanel` 的**最近一层** `[data-slot="message-scroller-item"]`，读取其 `data-turn-step-id`、`data-turn-index`、`data-message-id`。

| 子步 | 操作 | 锚点 step | `data-turn-index` | `data-message-id` | 提案摘要 | 轮次数 | 关键断言 |
|---|---|---|---|---|---|---|---|
| a | 初始已排队态 | `675a1c74…303d` | **0** | `675a1c74…303d:message:0` | `e0c3d5e2b765` | 3 | 面板在锚点容器内 |
| b | 发送「任务进度怎么样」（新增 `turns[3]`=`3c76a5ca…`） | `675a1c74…303d` | **0** | 同上 | `e0c3d5e2b765` | 4 | 未漂移到 3 |
| c | 发送失败追问（新增 `turns[4]`=`ff989346…`，`status=failed`） | `675a1c74…303d` | **0** | 同上 | `e0c3d5e2b765` | 5 | 红色 Alert「本轮追问暂时失败，请稍后再试。」可见且**不在锚点容器内**；**未漂移到 4** |
| d | 真实页面刷新（`page.reload`） | `675a1c74…303d` | **0** | 同上 | `e0c3d5e2b765` | 5 | 恢复后仍锚定 0 |
| e | 真实范围变更（新增 `turns[5]`=`f7ba5cd5…`，新 `proposal_sha256` 与新 summary） | `f7ba5cd5…e2fa` | **5** | `f7ba5cd5…e2fa:message:5` | `c9ef7e3742df` | 6 | 切换到 5，提案摘要已变更 |
| e2 | 新提案 `admit`(S6=`fad87172…`) + `acquire`(S7=`83f0f3b8…`，`task.step_id`=S7) + 进度追问(S8=`fbbff96f…`) | `f7ba5cd5…e2fa` | **5** | `f7ba5cd5…e2fa:message:5` | `c9ef7e3742df` | 9 | 仍稳定锚定 5，未漂移到末条 |

**截图**：`01-s1-initial-anchor-1440x900.png`（a）、`02-s1-progress-anchor-1440x900.png`（b）、`03-s1-failed-alert-1440x900.png` + `04-s1-failed-anchor-panel-1440x900.png`（c，失败追问锚定帧）、`05-s1-after-reload-anchor-1440x900.png`（d）、`06-s1-scope-change-anchor-1440x900.png`（e，范围变更锚定帧）、`06b-s1-after-s6-s8-anchor-1440x900.png`（e2）。

**判定**：上一轮 §1.1 缺陷已修复。锚点不再随追问移动，也不会因失败追问或刷新漂移到末条；只有真实范围变更产生新提案后才切换，并在其后的确认动作与追问中保持稳定。

### 3.2 场景 2 — §1.2 晚到状态追问不覆盖已成功取消

流程：加载 `pending_quality_review` 任务 → 输入框发送「任务进度怎么样」→ 可控桩**挂起**该 POST → 挂起期间真实点击进度卡「取消任务」，桩**立即先返回** `status=cancelled`、`acquisition.phase=cancelled`、`evidence_url=null` → 界面进入已取消态 → 释放挂起的旧追问。

| 子项 | 晚到回包 | 任务 ID | 挂起 step | 挂起时输入框 | 取消后卡片 | 取消后状态行 | 晚到后卡片 | 晚到后状态行 | 下载按钮 | 红色错误条 | 发送/输入态 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| a | 成功（`processing / pending_quality_review`） | `445deb91-f84b-46f9-89c7-eea27bf8eaed` | `41b07c24…` | `readOnly=true` | 已取消 | 已停止本次 Curator 流程… | **已取消** | **已停止本次 Curator 流程…** | 不出现 | 无 | 恢复可用 |
| b | 成功（`published_deliverable` + `evidence_url`） | `d33bfe1e-33e4-4845-88dc-8bf7dfc76b3d` | `c6abc07d…` | `readOnly=true` | 已取消 | 同上 | **已取消** | 同上 | 不出现 | 无 | 恢复可用 |
| c | 失败（HTTP 500） | `3f5492d6-a275-40b0-8c7b-de38ada30b21` | `cb2cd24a…` | `readOnly=true` | 已取消 | 同上 | **已取消** | 同上 | 不出现 | 无 | 恢复可用 |

三种情形均在释放后 2,200 ms 复测，状态不再变化（`settled_same=true`）。**未恢复待质检进度卡、未复活旧「下载固定证据」按钮、未出现污染性红色错误条，按钮与输入态无卡死。**

**截图**：`07-s2-late-success-kept-cancelled-1440x900.png`、`08-s2-late-published-kept-cancelled-1440x900.png`、`09-s2-late-500-kept-cancelled-1440x900.png`（均 1440×900）。

**判定**：上一轮 §1.2 缺陷已修复。

### 3.3 场景 3 — §4 S-1 真实 Tab + ArrowRight 键盘滚动与真实长文本换行

视口：**390×844**（窄屏可横滚）。方法：插件 `page.keyboard.press('Tab' | 'ArrowRight')` 派发**真实可信按键事件**；**未调用 `el.focus()`，未赋值 `el.scrollLeft`**。目标容器：`div[data-slot="table-container"][role="region"][aria-label="固定表格源行"]`。

**真实 Tab 步进（两表一致，共 7 步命中）**

| 步 | `document.activeElement` |
|---|---|
| 1 | `BUTTON` 切换导航 |
| 2 | `BUTTON` 显示偏好 |
| 3 | `A` 导入资料 |
| 4 | `BUTTON` 新对话 |
| 5 | `SUMMARY` 当前需求与获取任务 |
| 6 | `DIV[data-slot="message-scroller-viewport"] role=region aria-label=取数对话` |
| **7** | **`DIV[data-slot="table-container"] role=region aria-label=固定表格源行`**（命中） |

**真实 ArrowRight 滚动**

| 表 | `scrollWidth` / `clientWidth` | 按键前 `scrollLeft` | 逐次 `scrollLeft` | 按键后 `scrollLeft` | 最大可滚 | activeElement 是否同一容器 | 页面 `overflow_x` |
|---|---|---|---|---|---|---|---|
| **M6.1 `EvidenceCard`** | 729 / 268 | **0** | 39, 79, 119, 159, 199, 239, 279, 319, 359, 399, 439, 461, 461… | **461（> 0）** | 461 | **是** | **0** |
| **HF `EvidenceCard`** | 966 / 268 | **0** | 39, 79, 119, 159, 199, 240, 280, 320, 359, 399, 439, 479, 519, 558, 599, 639, 680, 697, 698, 698… | **698（> 0）** | 698 | **是** | **0** |

**真实多行换行（`Range.getClientRects()`，非高度猜测）**
对长文本 `td` 内文本节点执行 `document.createRange(); range.selectNodeContents(textNode); range.getClientRects()`，统计**不同 `top` 的行数**：

| 表 | 文本片段 | 字符数 | `td` 宽度 | `max-width` | `white-space` | rects | **不同 top 行数** | 横向溢出 |
|---|---|---|---|---|---|---|---|---|
| M6.1 | 备注：本行为英国商业人口年度统计的地区细分说明… | 107 | 256px | 256px | normal | 7 | **7（≥2）** | 0 |
| M6.1 | Note: the row records the annual business population… | 329 | 256px | 256px | normal | 10 | **10（≥2）** | 0 |
| HF | 采集批次 HF-iris-2026-08-A，鉴定人 Zhang Wei… | 147 | 256px | 256px | normal | 7 | **7（≥2）** | 0 |
| HF | Iris-setosa (field collected, batch HF-iris-2026-08-B…) | 100 | 256px | 256px | normal | 3 | **3（≥2）** | 0 |
| HF | Row exported from the pinned Hugging Face dataset revision… | 280 | 256px | 256px | normal | 8 | **8（≥2）** | 0 |

**截图**：`10-s3-m61-table-390x844-scrolled.png`、`11-s3-hf-table-390x844-scrolled.png`（均 390×844，可直观读出多行换行与横滚后的内容）。

**判定**：上一轮 §4 指出的「键盘滚动与多行换行证据需补」已补齐。真实 Tab 聚焦、真实方向键横滚、真实多行换行三项均为实测，不依赖脚本赋值或高度推断。

## 4. 明确更正上一轮 HF 下载证据归属（不改旧报告）

**本轮更正如下，原报告 `m6-major-acceptance-report-02.md` 保持原样不改动，更正仅在本报告生效。**

| 证据 | 正确归属 | 事实 |
|---|---|---|
| 浏览器三值一致 SHA `d03f5dbaa52a2b355febd142ea48237ccc5491fb5d5782991dbe954de92865dc`、去参 409、19,163 字节落盘文件 | **任务 `84899d34-250c-4a84-a12b-ac330a91a889`，step `187f7f5d-4d14-4a12-8a5a-5b3991058844`** | 旧报告 §6.2 把「URL 钉扎值 + 响应头 + 浏览器响应字节」三值一致、去参 409 与 `bcdp_download` 落盘 19,163 字节回执写在 `0e90679e` 名下，属**错配**。上述四项证据全部来自 `84899d34` / `187f7f5d`（seq 1875 的 URL pin、响应头与浏览器响应字节 SHA 均为 `d03f5dba…65dc`；seq 1889 的下载文件名含相同 step，磁盘重算 19,163 字节、摘要相同）。 |
| 独立发布 / HTTP 头与展示记录 | **任务 `0e90679e-652d-435f-8715-cc72022865ed`，step `6e5da4ae-439c-4c19-a71a-ba20fba75aa1`** | `0e90679e` 只承载**发布后的界面展示**（seq 2085 / 2102 的「已正式发布，可交付证据」与固定下载入口可见性）及其**独立发布 / HTTP 头记录**；**不得**接用前一任务（`84899d34`）的浏览器三值复算与落盘回执。 |

**边界**：撤权 409、撤回 409 各自归属 §3 中的独立任务，不与上述两条混用；GOV.UK 与双入口身份仍按上一轮表格分行（`d178390f` / `5c744597` / 本轮 OGL 正例 `caf04312`）。

## 5. 本轮全部最终截图（12 张，逐张原生 `read_image` 回执）

目录：`E:\Codex存储\KEICurator-m6-major\deepseek-major-03\shots\`；清单：`shot-manifest-03.json`。

| # | 文件名 | 尺寸 | 字节 | SHA-256 | `read_image` 目视结论 |
|---|---|---|---|---|---|
| 1 | `01-s1-initial-anchor-1440x900.png` | 1440×900 | 192,884 | `9dab2ed955b7195f6efefbc45befe46554203219a84beef743c7140687197a93` | 初始已排队态；调查卡提案摘要 `e0c3d5e2b765` 挂在原需求轮次下，锚点 index=0 |
| 2 | `02-s1-progress-anchor-1440x900.png` | 1440×900 | 194,081 | `e2144fc7039b7a1c0a1f0ff26413b05718271cb53b429ae75db9f68bf09c3e35` | 正常进度追问后调查卡与提案摘要位置不变，新增追问在下方 |
| 3 | `03-s1-failed-alert-1440x900.png` | 1440×900 | 176,045 | `dfcc225bfefee1a322f58f414ef3bcd903c2dd2a3658fb84ff1ed6d7e26f661d` | 失败追问态：末条红色 Alert 可见，进度卡正常，无锚点漂移 |
| 4 | `04-s1-failed-anchor-panel-1440x900.png` | 1440×900 | 194,027 | `c07da4cb8ca6921b25cdc9d168fd36faf57e5b49b358e061c455d11476e18b06` | 同一失败态下调查卡对齐视口，提案摘要 `e0c3d5e2b765` 仍属 index=0 |
| 5 | `05-s1-after-reload-anchor-1440x900.png` | 1440×900 | 192,849 | `ed5be0a8318acb30df0cc0e2380f208c22029bc9f9a4f9cab055315bb3270e1f` | 真实刷新后布局与刷新前一致，锚点保持 index=0 |
| 6 | `06-s1-scope-change-anchor-1440x900.png` | 1440×900 | 190,471 | `d93bce17aecf7889a18b4461540ee2d2c0a7946a4453308f2cd149dee48e2f40` | 范围变更后新提案摘要 `c9ef7e3742df`，锚点切换到 index=5 |
| 7 | `06b-s1-after-s6-s8-anchor-1440x900.png` | 1440×900 | 194,862 | `2e0827e8320762dd9a4a71f8aa10aa4ba3bcc15ebc6ca3582173043da67876dc` | S6/S7/S8 之后仍稳定锚定 index=5 / `c9ef7e3742df` |
| 8 | `07-s2-late-success-kept-cancelled-1440x900.png` | 1440×900 | 183,810 | `984664b1af06ee9c86af89ed808b4f6009c25fbabe617e99b3cdb987efc1942c` | 晚到待质检成功后仍「已取消」，无下载入口、无红色错误条 |
| 9 | `08-s2-late-published-kept-cancelled-1440x900.png` | 1440×900 | 183,804 | `b6e46dc53cf6308590e5d5b0858678a517d286fe64d1bc37af33e36563e1d984` | 晚到已发布成功后仍「已取消」，未出现交付态 |
| 10 | `09-s2-late-500-kept-cancelled-1440x900.png` | 1440×900 | 183,886 | `929a2e83b8f45ec1653d2851102cd248f7f29177062dedd559642baf258eafbd` | 晚到 HTTP 500 后仍「已取消」，无污染错误条，控件可用 |
| 11 | `10-s3-m61-table-390x844-scrolled.png` | 390×844 | 53,753 | `0cc2f2b7e0566d6245fba27f779d5d432f31e16a5b39b4850d734a8eac8af45b` | M6.1 表：真实方向键横滚至右端，备注列中英文长文本多行换行清晰 |
| 12 | `11-s3-hf-table-390x844-scrolled.png` | 390×844 | 52,405 | `87660d84574a0a8cf661483c45edb01cbb7ec294e1f45e5f5d43469db57f4dee` | HF 表：横滚至右端，remark / species 长文本多行换行完整可读 |

12/12 张均以原生 `read_image` 打开并逐张目视核对，`attachment_id` 与上表 SHA-256 一一对应，**100% 最终帧具备原生回执**。

## 6. 干净收尾

| 项目 | 证据 |
|---|---|
| 临时 `vite preview`（4173） | 已停止；`Get-NetTCPConnection -State Listen` 无监听 |
| 本地可控桩（4318） | 已停止；无监听 |
| 残留监听计数（4173/4318/55432/55433） | **0** |
| `55432`（生产留存库） | 全程未监听、未连接、未读写 |
| `55433`（隔离测试库） | 全程未启动、未连接；本轮按任务书不重跑后端 pytest |
| `KEICurator-demo` 工作树 | 未触碰 |
| 写入位置 | 仅 `docs/development/stages/m6/m6-major-acceptance-report-03.md` 与 `E:\Codex存储\KEICurator-m6-major\deepseek-major-03\`；**未向 C 盘写入任何文件** |
| Git 操作 | 未执行 `commit / push / merge / checkout`；分支仍为 `codex/m3-processing`，HEAD 仍为 `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0` |
| 收尾零漂移 | `exit-candidate-verify.json`：40 文件 **0 mismatch / 0 missing**，清单 SHA-256 仍为 `40c444fff96a6f64fe91c371891667456679c34bf710e2e7816baab6490c7070` |

## 7. 证据索引

| 证据 | 路径 |
|---|---|
| 入场复算 | `deepseek-major-03/entry-candidate-verify.json` |
| 相对 candidate-02 差异 | `deepseek-major-03/candidate-diff-vs-02.json` |
| 前端检查日志 | `deepseek-major-03/logs/frontend-check.log` |
| 三项场景结构化实测 | `deepseek-major-03/probes/bcdp-scenarios-03.json` |
| 截图清单与回执 | `deepseek-major-03/shot-manifest-03.json` |
| 最终截图 | `deepseek-major-03/shots/`（12 张） |
| 可控桩脚本 | `deepseek-major-03/stubs/curator-stub.mjs` |
| 桩运行日志 | `deepseek-major-03/logs/stub.log`、`stub2.log`、`preview.log`、`preview2.log` |
| 收尾复算 | `deepseek-major-03/exit-candidate-verify.json` |
| 收尾清理记录 | `deepseek-major-03/cleanup-verify.json` |

## 8. 最终判定

**本轮三项精准增量验证全部通过**：

1. `M6/candidate-03` 40 文件首尾各一次复算均为 0 mismatch，相对 `candidate-02` 精确为 **0 新增 / 3 修改 / 37 未变**，后端、迁移、OpenAPI 与生成类型逐字节未变，**后端 672 pytest、SPX-1/SPX-2 后端与 Qwen3-4B 实测结论完整继承 `candidate-02`**；
2. 独立 `frontend check` 退出码 0（oxlint 0/0、30/30 单测、tsc + build 成功）；
3. 三项真实 `bcdp_*` 场景实测通过：调查卡锚点在正常/失败追问与真实刷新后均稳定于原需求轮次、仅范围变更后切换并在后续确认与追问中保持；三类晚到追问回包均未覆盖已成功取消；M6.1 与 HF 表格均以真实 Tab 命中 region、真实 ArrowRight 完成横滚、长文本经 `Range.getClientRects()` 实证多行换行；
4. 上一轮 HF 下载证据归属已在本报告 §4 明确更正，旧报告保持原样。

**建议**：`M6/candidate-03` 可进入人工审查。上一轮 `needs_fix_before_human_review` 所列四项（§1.1 锚点、§1.2 晚到覆盖、S-1 键盘与换行证据、HF 证据归属）均已闭环。
