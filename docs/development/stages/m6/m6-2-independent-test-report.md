# M6.2 独立验收报告

2026-12-01。执行者 **DeepSeek（`dsh`，READ-ONLY 独立验收）**，本报告为 M6.2 正式独立测试报告。

## 1. 基本信息

| 项 | 值 |
| --- | --- |
| 实际执行模型 | `workbuddy/deepseek-v4.1-flash`（上一轮续接）→ `trae/deepseek-v4.1-flash`（本轮收尾，会话 `0f22c796-b9b9-436a-b5cb-740a7ba45e4f`） |
| 候选 | `M6.2/candidate-01`（31 文件冻结清单） |
| 候选清单 | `E:\Codex存储\KEICurator-m6-2\candidate-01\SHA256SUMS`，SHA-256 `52978245cfbf4830d31646ec6d29ef563fd04bebcdf80f77b82741cd28b50ad1` |
| 入场校验 | `logs/entry-candidate-verify.json`：31 文件 / **0 mismatch**，清单摘要一致 |
| 收尾校验 | `exit-candidate-verify.json`：31 文件 / **0 mismatch** / 0 missing，清单摘要与入场一致 → **前后零漂移 31/31** |
| 分支 / 基线 | `codex/m3-processing` @ `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`；工作区 33 项未提交变更（21 后端 + 8 前端 + 2 规格 + 2 交接文档，与交接声明一致） |
| 规格 | [m6-2-spec.md](m6-2-spec.md)；交接 [m6-2-handoff.md](m6-2-handoff.md) |
| 证据根目录 | `E:\Codex存储\KEICurator-m6-2\deepseek-acceptance-01\`（969 文件 / 275,624,114 字节） |
| 只读声明 | 未修改任何产品代码、测试代码、规格文档或交接文档；本轮唯一写入的仓库文件是本报告。所有日志、JSON 证据、脚本均落 E 盘。未执行 git commit / push / checkout / reset，未触碰 55432 与 KEICurator-demo 工作树 |

## 2. 必测矩阵裁定

| ID | 裁定 | 依据（真实运行证据） |
| --- | --- | --- |
| `investigation` | **passed** | `entrypoints/entrypoints-phase1.json`：调查前后 12 张业务表计数与摘要 **全为 0 且摘要一致**（`e3b0c442…b855`，即空集摘要），证明调查与待授权阶段零业务写入；候选含机构（UK Department for Business and Trade）、连接器（`official_http`）、来源地址、目标规格、覆盖范围、许可 `Open Government Licence v3.0`（`license_status=verified`）、时效（上游 2025-10-02，年度统计）、质量风险、成本说明与 `recommended=true`；`proposal_sha256=` `b29376cabd212ee5a84abcdfbac1362851d763e1f9662c35d8d6d605a3c08805`。条件变更后旧提案返回 **409**（`stale_proposal.status=409`，文案「当前调查提案已失效或用途未获授权，请重新查询。」） |
| `authorization` | **passed** | 无权限调用方 `admit` → **403** 零写入（`unauthorized_admit.status=403`，文案「当前调用方没有本项确认权限。」）；`external` 用途不进入调查（`curator_investigation.investigate` 首行 `need.purpose == "external" → return None`），套件 `test_investigation_compares_without_business_writes_and_expires` 断言 `external` 时 `investigation is acquisition is None` 且 `admit` → 409；准入后撤权 `acquire` → 409（`entrypoints-phase3.json` 的 `revoked`：状态转 `quality_blocked`、`evidence_url=null`、旧链接 409）；两步确认权限位由 `curator-access.json` 的 `portal_can_admit/portal_can_acquire` 与 `agent_permissions` 实测驱动 |
| `acquisition_lifecycle` | **passed** | 真实 GOV.UK 受控来源全链路：`runs/7610adbb8158/official-live.json` 与 `entrypoints-phase2.json`。源文件 `BPE_2025_detailed_tables.xlsx`，**634,622 字节**，源 SHA-256 `223790dfd61d41d5866b747f2ea24535cef0db754ee261ae9a2d88bba9f478d7`，解析 33 个可见工作表、首表 `Contents`、1,570 项质量要求；阶段序列 `awaiting_admission → source_admitted → queued_check → discovered → acquiring → pending_quality_review → published_deliverable`。阻断验证：隔离期原件 `version_status=quarantined`、原件下载 **409**、未发布取证据 **409**、未复核发布 **409**；正式发布后 `evidence_url` 带 `?sha256=665a79e2…a1279a`，下载 200，响应头 `x-content-sha256` 与 URL 摘要、实际字节摘要三者一致（`matches_url=true`、`equals_result=true`）；撤回后 `quality_blocked`「派生发布已撤回。」旧链接 409 |
| `idempotency_recovery` | **passed** | 重复 `admit` → 200 且 `same_source=true`（未新建来源）；`entrypoints-phase1.json` 的 `ledger_after_acquire` 各表计数为 1（sources/assets/subscriptions/checks/check_attempts 各 1，`acquisition_tasks` 为 0 因排队阶段尚未建单）；`entrypoints-phase3.json` 重启 API（新 PID 42556，`healthy=true`）后 `turns=3`、`same_turns=true`、`same_check=true`、`same_derived=true`，`evidence_url` 完全一致；取消实测 `cancelled` + 重复取消仍 `cancelled` + 审计轮次 2 条；`test_revoke_roll_back_replay_and_restart`、`test_acquire_is_atomic_if_check_enqueue_fails` 覆盖原子性与重放 |
| `entrypoints` | **passed（Roboflow 现场凭据项 not run）** | 真实本机模型 `Qwen3-4B-Q4_K_M.gguf`（llama.cpp，:59361）作为父 Agent 走 function calling 8 次真实工具调用：`request_data → get_data_task → admit_data_source → submit_data_acquisition`（`entrypoints-metering.json` 逐轮记录）。两层用量：父 Agent 层 **8 次调用 / 21,095 ms / prompt 27,466 tokens / completion 2,240 tokens**；规划器层 **4 次 / 4,200 ms / prompt 2,104 / completion 360**；计费 `CNY 0`（本地推理，无外部计费字段）。与直接 M5 查询对照 `equal=true`（12 行一致，最终证据同一，`entrypoints-comparison.json`）。门禁对照四项 409：发布前取证、原件下载、撤回后、撤权后 |
| `regression_ui` | **passed（浏览器量测为本轮补测）** | 后端 `runs/7610adbb8158`：`ruff check` exit 0（All checks passed）、`ruff format --check` exit 0（124 文件）、`mypy` exit 0（61 源文件 0 问题）、Alembic `0010→0009→head` exit 0（保留 0009 行）、`pytest` exit 0（**638 passed / 0 failed / 0 skipped / 0 errors，188.04s**，含 13 项 M6.2 测试全 passed）；前端 `logs/frontend-check.log`：`oxlint` 0 warning 0 error（86 文件）、`node --test` **19 passed / 0 failed**、`tsc --noEmit && vite build` exit 0。浏览器：`dsh-browser-cdp` 25 张截图 + 本轮三档视口实测 `ui-measurements.json` |

**矩阵合计：6 项 passed（其中 `entrypoints` 的 Roboflow 现场凭据子项 not run），0 failed，0 blocked。**

## 3. 执行过的真实命令与退出码

| # | 命令（要点） | 退出码 | 证据路径 |
| --- | --- | --- | --- |
| 1 | 入场候选校验（31 文件 SHA-256 比对 SHA256SUMS） | 0 | `logs/entry-candidate-verify.json` |
| 2 | 隔离库启动 + 一次性 schema `m62_7610adbb8158` | 0 | `runs/7610adbb8158/lifecycle.json`、`pg_ctl-start.log` |
| 3 | `ruff check .` | 0 | `runs/7610adbb8158/ruff-check.log` |
| 4 | `ruff format --check .` | 0 | `runs/7610adbb8158/ruff-format.log` |
| 5 | `mypy` | 0 | `runs/7610adbb8158/mypy.log` |
| 6 | Alembic `0009 → 0010 → 0009 → head` 往返 | 0 | `runs/7610adbb8158/migration-cycle.log` |
| 7 | 真实 GOV.UK XLSX 受控获取 + 隔离 + 解析 + 派生发布 + 固定下载 + 撤回 409 | 0 | `runs/7610adbb8158/official-live.json`、`official-live.log` |
| 8 | `pytest`（全量） | 0 | `runs/7610adbb8158/pytest.log`、`pytest.xml` |
| 9 | 隔离库回收 schema + `pg_ctl -m fast stop` | 0 | `runs/7610adbb8158/lifecycle.json`、`pg_ctl-stop.log` |
| 10 | `scripts/frontend.ps1 -Action check`（lint + test + build） | 0 | `logs/frontend-check.log` |
| 11 | 双入口阶段一：父 Agent 工具链 + 调查/403/409/幂等 | 0 | `entrypoints/entrypoints-phase1.json` |
| 12 | 双入口阶段二：worker 排队→获取→加工→复核→发布→固定交付 + M5 对照 | 0 | `entrypoints/entrypoints-phase2.json` |
| 13 | 双入口阶段三：API 重启恢复 + 取消审计 + 撤权/撤回/恢复 | 0 | `entrypoints/entrypoints-phase3.json` |
| 14 | Portal 发布链路（隔离 schema，M3/M5 普通端点） | 0 | `entrypoints/ui-publish.json` |
| 15 | 本轮续接：重启隔离 55433（`pg_ctl start`，marker `kei_m62_deepseek_01`） | 0 | `runs/entrypoints/postgres-resume.log` |
| 16 | 本轮续接：启动隔离 API :8001（schema `m62_deepseek_ui`）与 Vite :5174 | 0 | `logs/api2.log`、`logs/api2.err.log`、`logs/vite2.log` |
| 17 | 本轮续接：`dsh-browser-cdp` 三档视口实测 + 固定证据 `?sha256=` 校验 | 0 | `ui-measurements.json` |
| 18 | 本轮续接：销毁 6 个 `m62_*` 临时 schema + 停回 55433 离线 | 0 | `cleanup-verify.json`、`logs/pg_ctl-stop-final.log` |
| 19 | 本轮续接：收尾 31 文件零漂移校验 | 0 | `exit-candidate-verify.json` |

## 4. 两层模型调用、耗时与 M5 对照

| 层 | 调用次数 | 耗时 | prompt tokens | completion tokens | 计费 |
| --- | --- | --- | --- | --- | --- |
| 父 Agent 层（真实 function calling） | 8 | 21,095 ms | 27,466 | 2,240 | 本地推理，CNY 0 |
| 规划器层（Curator 有界规划） | 4 | 4,200 ms | 2,104 | 360 | 本地推理，CNY 0 |
| **合计** | **12** | **25,295 ms** | **29,570** | **2,600** | — |

逐轮明细（`entrypoints-metering.json`）：`request_data` 2,601 ms / 787+298 → `get_data_task` 2,800 ms / 2,088+337 → `admit_data_source` 4,440 ms / 3,346+490 → `submit_data_acquisition` 3,443 ms / 4,859+362，另有 4 轮纯文本收尾（1,115 / 869 / 5,311 / 516 ms）。

与 M5 直接查询对照（`entrypoints-comparison.json`）：`direct_m5.equal = true`、`rows = 12`、`measured_at = publication`、`final_evidence_same_as_direct = true`；门禁对照 `evidence_before_publication / raw_version_download / after_withdrawal / after_revocation` 全部 **409**。规格要求的 token/费用字段均取自本机服务响应；provider 为本地 llama.cpp，无外部账单字段，如实记 CNY 0。

## 5. dsh-browser-cdp 截图清单、溢出实测与目视结论

### 5.1 25 张截图（shots/）

| # | 文件 | 视口 | 内容 |
| --- | --- | --- | --- |
| 01 | `01-desktop-welcome-1440x900.png` | 1440×891 | 欢迎页 + 三条快捷示例 |
| 02 | `02-desktop-quick-prompt-filled-1440x900.png` | 1440×891 | 快捷示例回填输入框 |
| 03 | `03-desktop-first-turn-noresults-1440x900.png` | 1440×891 | 首轮无结果 |
| 04 | `04-desktop-clarification-1440x900.png` | 1440×891 | 追问澄清 |
| 05 | `05-desktop-quickprompt-deadend-1440x900.png` | 1440×891 | **快捷示例路径死胡同（见 6.1）** |
| 06 | `06-desktop-investigation-candidates-1440x900.png` | 1440×891 | 候选对比卡（不可准入分支） |
| 07 | `07-desktop-candidate-recommended-1440x900.png` | 1440×891 | 推荐候选 |
| 08 | `08-desktop-admission-form-1440x900.png` | 1440×891 | 来源准入表单 |
| 09 | `09-desktop-acquisition-confirm-card-1440x900.png` | 1440×891 | 提交获取确认卡 |
| 10 | `10-desktop-progress-queued-1440x900.png` | 1440×891 | 进度卡（已排队） |
| 11 | `11-desktop-reload-restored-1440x900.png` | 1440×891 | 刷新后恢复多轮历史 |
| 12 | `12-desktop-reload-history-top-1440x900.png` | 1440×891 | 刷新后历史顶部 |
| 13 | `13-desktop-progress-pending-review-1440x900.png` | 1440×891 | 待质量复核 |
| 14 | `14-desktop-deeplink-acquisition-1440x900.png` | 1440×891 | 深链跳转获取页 |
| 15 | `15-desktop-published-deliverable-1440x900.png` | 1440×891 | 已发布可交付 |
| 16 | `16-desktop-published-progresscard-1440x900.png` | 1440×891 | 已发布进度卡四阶段 |
| 17 | `17-desktop-evidencecard-download-1440x900.png` | 1440×891 | 证据卡 + 下载固定证据 |
| 18 | `18-narrow-390x844-collapsed.png` | 780×1688（DPR 2） | 390 窄屏摘要栏折叠 |
| 18b | `18-narrow-390x844-published.png` | 390 窄屏 | 390 窄屏已发布态 |
| 19 | `19-narrow-390x844-expanded.png` | 780×1688 | 390 窄屏展开 |
| 19b | `19-narrow-390x844-summary-expanded.png` | 390 窄屏 | 390 摘要栏展开 |
| 20 | `20-narrow-320x640.png` | 640×1280（DPR 2） | 320 极窄屏 |
| 21 | `21-narrow-320x640-progress.png` | 320 窄屏 | 320 进度卡 |
| 22 | `22-desktop-1440-evidencecard-download.png` | 1440 | 证据卡下载（桌面复测） |
| 23 | `23-desktop-revoked-blocked-1440x900.png` | 1440×900 | 撤权/许可阻断态 |

> 如实说明：目录内共 25 个 PNG，其中 390 窄屏存在 4 个变体（`18…collapsed`、`18…published`、`19…expanded`、`19…summary-expanded`）。**`18-narrow-390x844-collapsed.png` 与 `19-narrow-390x844-expanded.png` 字节完全相同**（SHA-256 均为 `732ef724953726e1a8982a885d3b9b04f425927990243f8ad76eb142188e8be8`），即该「展开」截图实际仍是折叠态，属取证冗余，不影响视觉结论（另两张 `…published`/`…summary-expanded` 为真实不同画面）。

### 5.2 横向溢出实测（ui-measurements.json，本轮补测）

| 视口 | innerWidth | document.documentElement.scrollWidth | body.scrollWidth | 溢出 | 判定 |
| --- | --- | --- | --- | --- | --- |
| 1440×900 | 1440 | 1440 | 1440 | 0 px | **pass** |
| 390×844 | 390 | 390 | 390 | 0 px | **pass** |
| 320×640 | 320 | 320 | 320 | 0 px | **pass** |

测量页面 `http://127.0.0.1:5174/portal/curator`，任务 `394eab5c-…`（`published_deliverable`）恢复态。窄屏下候选对比表 `TABLE.min-w-max` 实际宽度约 958 px（right=1019），但被自身 overflow-x 容器裁剪，**不产生文档级横向滚动**——390 与 320 两档均复核一致。

固定证据下载校验（同文件）：`?sha256=722dcc8a…5f20f18` → 200，14,459 字节，URL 摘要 / 响应头 `x-content-sha256` / 实际计算摘要三者一致；篡改为 `ffff…` 后返回 **409**「该轮固定证据当前不可交付。」

### 5.3 亲自目视检查结论（本轮复核 8 张关键截图）

- **01 欢迎页**：桌面双栏成立——左侧约 220 px 导航、中间对话区、右侧「当前需求 / 获取任务」摘要栏；三条快捷示例（2026 年 8 月结构化表格 / 已发布文档质量依据 / GOV.UK 交通统计表）以描边胶囊呈现，输入框占位文案与发送按钮禁用态正常，银墨灰配色与 8898 方向一致，无错位与截断。
- **05 快捷示例死胡同（重点）**：见 6.1，**确认为真实 P2 UX 缺陷**。视觉上：右侧「当前需求」已解析为「类型 结构化表格 / 主题 英国 政府 交通 / 期间 待补充 / 用途 内部分析」，对话区最后一条 Curator 回复是「当前没有可交付的匹配结果。」+「当前发布中没有与本次范围匹配的版本。」，输入框提示变为「继续补充时间、字段、用途，或调整条件重新调查…」，但**没有任何调查候选卡、没有准入入口、也没有一键换用官方来源的引导**，用户在此页无路可走。
- **06 候选对比卡**：卡片顶部三枚徽标（备选来源 / 官方 HTTP / 许可已核实），正文给出机构、来源 URL、覆盖范围、许可依据 OGL v3.0、时效说明、成本说明、质量风险与字段提示；下方红色「当前不可准入」区块如实列出两条阻断（「该资源的表示与所需数据类型不同。」「该 JSON 摘要目前没有 M5 文档交付路径。」）并注明「仅供对比，当前条件不可准入」。信息密度高但不拥挤，红色阻断与灰色正文层级清晰。
- **08 准入表单**：「推荐首选 / 官方 HTTP / 许可已核实」徽标 + 明细表标题与来源，「确认许可名称」输入框预填 `Open Government Licence v3.0`，下方说明「确认准入仅在平台登记并批准该来源与许可，尚不创建订阅或获取任务。」——两步授权语义在 UI 上说清了。
- **09 提交获取确认卡**：「来源已准入 / 待确认获取」双徽标、候选标题、「已准入来源」ID、「交付规则」（明确「正式发布后才交付固定证据」）、「更新计划」下拉（单次受控获取·手动计划），底部「提交获取任务」主按钮 + 「取消任务」次按钮，危险动作与主动作视觉分离正确。
- **11 刷新恢复**：整页刷新后多轮历史（来源准入已确认 → 受控获取提交 → 受控检查已排队）完整回放，进度卡四阶段「1.来源准入 2.检查获取 3.质检发布 4.固定交付」高亮在第 2 步，「查看订阅 / 刷新任务进度 / 取消任务」三个动作可用，右侧摘要栏同步为「已排队检查上游」。服务端 turns 恢复生效。
- **17 证据卡下载**：表格预览区呈现真实 XLSX 前几行（第 7–13 行，含 Methodology and Quality notes、Section 1/2/3 等），右侧缺值列显示「缺值」，底部「下载固定证据」按钮与「版本标识与摘要」折叠区；右侧摘要栏为绿色「已正式发布，可交付证据」+ 深链。预览表在自身滚动容器内横向滚动（截图可见水平滚动条），文档级无溢出。
- **23 撤权阻断**：红色「质量或许可门禁阻断」徽标、「来源许可已撤销或与准入确认不一致。」阻断说明、四阶段进度条中「3.质检发布」标红，四个深链（查看获取任务 / 查看订阅 / 前往加工与质量 / 查看资产版本）保留可回查，右侧摘要栏同步红色阻断态。**未出现 evidence_url 或下载按钮**，符合「绝不提前交付」。
- **18/20 窄屏**：390 与 320 两档摘要栏均收纳为顶部折叠条「当前需求与获取任务 · 已正式发布，可交付证据」（320 档文字换行成两行仍完整），对话区单列铺满，候选卡与进度卡改为纵向堆叠，无横向滚动条，触控目标间距充足。

## 6. 问题与缺陷分级

### 6.1 P2 — 快捷示例「GOV.UK 公开交通统计表」进入无出路死胡同

- **现象**：点击欢迎页第三条快捷示例「找一份英国政府（GOV.UK）公开交通统计表用于内部分析」，首轮解析出需求（类型 结构化表格 / 主题 英国 政府 交通 / 用途 内部分析），随后 Curator 追问是否需特定月份；用户答「不需要特定月份，请直接给出可用的官方统计表」后返回 `no_results`「当前发布中没有与本次范围匹配的版本。」，页面停在死胡同。
- **复现证据**：`shots/05-desktop-quickprompt-deadend-1440x900.png`；数据库现场 `curator_tasks` 中对应任务 `a48a1c1e-17ae-4926-bdaf-b2687858360e` 的 `investigation IS NULL`、候选数 0、`result.status = no_results`（`m62_deepseek_ui` 快照，已随 schema 清理销毁，结论来自清理前查询）。
- **根因**：`curator_investigation.investigate()` 只对受控官方目录中命中关键词的资源生成候选，命中为空时直接 `return None`（第 504–505 行）；而受控官方目录 `official.RESOURCES` 目前仅登记 `bpe-2025-release` 与 `bpe-2025-table` 两条 GOV.UK 企业人口资源，交通类无任何登记项，因此「无匹配发布 → 无候选 → 无调查卡 → 无准入入口」。
- **影响**：快捷示例本身引导用户走向一个平台当前不支持的主题，用户点完即撞墙，且页面没有任何「当前不支持该主题，可换用 XX」的说明或回退建议；容易让用户误判为系统故障。
- **建议**（不在本轮修复范围）：或把第三条快捷示例换成受控目录已覆盖的主题（如 GOV.UK 企业人口统计），或在 `no_results` 且调查为空时由 UI 明确提示「当前受控来源目录未覆盖该主题」并给出可用示例。

### 6.2 P2 — 取证冗余：18 与 19 两张 390 窄屏截图字节完全相同

`18-narrow-390x844-collapsed.png` 与 `19-narrow-390x844-expanded.png` SHA-256 均为 `732ef724…e8be8`，所谓「展开态」实为折叠态重拍。真正的展开态由 `19-narrow-390x844-summary-expanded.png` 承担。仅为证据整理瑕疵，不影响 `regression_ui` 裁定，但建议后续截图命名与内容一一对应。

### 6.3 观察项（不计入缺陷）— 候选卡与准入表单在 1440×891 视口下需滚动

`06/08` 截图中卡片高度超过对话区可视高度，需滚动才能看到完整的「确认许可名称」与「用途与限制说明」字段。功能无碍（对话区为独立滚动容器），但首屏信息完整度略低，可作为后续微调项。

### 6.4 残余边界

- **Roboflow 现场凭据：not run**。依据：`KEI_ROBOFLOW_API_KEY` 在进程环境、User 与 Machine 级环境变量中均未设置（False/False/False），`E:\Codex存储\KEICurator-data\config\backend.env` 中无 ROBOFLOW 字段。因此 M6.2 的 Roboflow 真实凭据链路本轮**未实测**；相关逻辑由套件 `test_roboflow_metadata_candidate_pins_version_and_blocks_restricted_license`、`test_roboflow_discovery_only_and_executing_explicit_export` 等 8 项（含 URL 策略与受控存储边界）覆盖并通过，但**不能替代**真实凭据实测。
- **真实外部获取仅覆盖 GOV.UK 一条链路**：Hugging Face 真实远端未在本轮以真实网络凭据走通（套件使用本地 HTTP fixture 覆盖完整生命周期），规格要求的「至少一条真实受控外部来源全链路」已由 GOV.UK 满足。
- **前端视觉终审归属**：本报告只做功能与视觉的独立验收取证，审美门禁终审仍归 Gemini。

## 7. 收尾清理与 55433 / 55432 状态证据

`cleanup-verify.json`（本轮执行，`verdict = pass`）：

| 项 | 结果 |
| --- | --- |
| 停止临时进程 | `api.pid=48084`（uvicorn :8001）已停止；`vite.pid=23044`（:5174，子进程 26000）已停止；`llama-server.pid=47960` 本轮开始前已退出 |
| 端口释放 | :8001、:5174、:59361 均无监听 |
| 临时 schema 销毁 | 6 个全部 DROP CASCADE：`m62_a9c2eb926d6c`、`m62_deepseek_01`、`m62_deepseek_02`、`m62_deepseek_03`、`m62_deepseek_04`、`m62_deepseek_ui`；`schemas_remaining = []` |
| 55433 停回离线 | `pg_ctl -m fast stop` exit 0；`pg_controldata` → Database cluster state: shut down；system identifier `7712719795111669484` 未变 |
| 监听复核 | `listeners_before = [55433]` → `listeners_after = []`；**55432 全程无监听** |
| 55432 未被触碰 | `production_before == production_after`：`listener=false`、`disk_state=in production`、pg_control SHA-256 `90d30b87672fcc015ad99de74c0688da7e6d912fa89c4293074daab2c5ac7896`、postmaster.pid SHA-256 `b66234ff81446b353a74e845c81a01c4c57604256a6e00791b650d63b7b201a1` 均未变 |
| 收尾候选校验 | `exit-candidate-verify.json`：31 文件、0 mismatch、0 missing，清单 SHA-256 `52978245…b50ad1` 与入场一致 |

补充：后端全量运行 `runs/7610adbb8158/lifecycle.json` 自身也记录了完整起停闭环（`start_exit_code=0`、`stop_exit_code=0`、`schema_removed=true`、`after=shut down`、`listener_after=false`、55432 前后一致）；双入口运行 `runs/entrypoints/lifecycle.json` 记录了该轮 schema `m62_deepseek_01` 的启动，其回收由本轮 `cleanup-verify.json` 一并完成。

## 8. 证据索引

- 候选：`E:\Codex存储\KEICurator-m6-2\candidate-01\SHA256SUMS`、`manifest.json`
- 入场 / 收尾：`logs/entry-candidate-verify.json`、`exit-candidate-verify.json`
- 后端全量：`runs/7610adbb8158/`（lifecycle.json、ruff-check.log、ruff-format.log、mypy.log、migration-cycle.log、pytest.log、pytest.xml、official-live.json、official-live.log）
- 前端：`logs/frontend-check.log`
- 双入口：`entrypoints/entrypoints-phase1.json`、`entrypoints-phase2.json`、`entrypoints-phase3.json`、`entrypoints-metering.json`、`entrypoints-comparison.json`、`entrypoints/ui-publish.json`
- 浏览器：`shots/`（25 PNG）、`ui-measurements.json`
- 清理：`cleanup-verify.json`、`logs/pg_ctl-stop-final.log`
- 复现脚本：`scripts/`（cluster.py、entrypoints_phase1-3.py、ui_publish.py、cleanup_final.py、exit_verify.py）
