# M6 大阶段全量验收报告（`M6/candidate-01`）

2026-12-02。执行者 **DeepSeek（`dsh`，READ-ONLY）**。对象为覆盖 M6.1 + M6.2 的冻结候选 `M6/candidate-01`（38 文件，清单 SHA-256 `172d2dd70489dc3367e251dd1067d5a873393204f6da54080dbc434bfef368f6`）。全部临时脚本、日志、证据 JSON 与截图落盘 `E:\Codex存储\KEICurator-m6-major\deepseek-major-01\`；本轮仅写入两份仓库报告，未改动任何产品代码、测试、构建配置或历史证据。

## 0. 结论

**通过，可进入 GPT 只读技术复核。** 入场与收尾 38 文件零漂移（0 mismatch）；隔离 `55433` 后端全量回归 `ruff check` / `ruff format --check` / `mypy` / Alembic `0009→0010→0009→head` / 全量 pytest（**638 passed / 0 failed / 0 skipped**）全部 exit 0；前端 `oxlint` 87 文件 0/0、`node --test` **27/27**、`tsc --noEmit && vite build` exit 0；M6.1 + M6.2 整合真实浏览器冒烟（`bcdp_*` 插件 + 真实隔离 API + `vite preview`）走通 M6.1 已有数据检索与固定证据下载、M6.2 两步授权与刷新恢复、Hugging Face 真实远端全链路交付至 `published_deliverable`，1440×900 与 390×844 均 `overflow_x = 0`；收尾后全部临时进程停止、跟踪端口无监听、`55433` 为 `shut down`、`55432` 控制文件与 PID 摘要逐字节未变。

发现的实质问题集中在双轴审查（另见 [M6 双轴代码审查](m6-dual-axis-code-review.md)），本轮验收本身未发现阻断项；需要如实记录的边界见第 8 节。

## 1. 入场与收尾零漂移校验

| 校验项 | 结果 |
| --- | --- |
| 入场复算 | **38 文件 / 0 mismatch**，`entry-candidate-verify.json`，真实动态时间戳 `2026-12-02T04:18:25+08:00` |
| 收尾复算 | **38 文件 / 0 mismatch**，`exit-candidate-verify.json`，时间戳 `2026-12-02T05:22:32+08:00`（写完两份报告后生成） |
| 清单文件本身 | `SHA256SUMS` 的 SHA-256 = `172d2dd70489dc3367e251dd1067d5a873393204f6da54080dbc434bfef368f6`，与交接声明一致 |
| Git | 分支 `codex/m3-processing`，HEAD `b59ebaacc7edb1d1a50897369dc2d2510a6e77e0`，与交接声明一致 |
| `git status --porcelain` | 入场 **46** 项 → 收尾 **48** 项，新增的正是本报告与 [双轴审查](m6-dual-axis-code-review.md) 两项 `??`，其余 46 项逐条未变 |

两次复算逐文件比对，`mismatch = 0`，说明本轮约 64 分钟的验收过程（`04:18:25` → `05:22:32`）未对候选范围产生任何字节级影响。

## 2. 隔离 `55433` 后端全量回归

运行方式：复用 `E:\Codex存储\KEICurator-m6-2\guarded-run.py` 的守护逻辑，改写为 `deepseek-major-01/backend_guard.py`，证据与运行目录全部落 E 盘。脚本在开始前强制断言 `55432` / `55433` 均无监听、测试集群与原审计集群均为 `shut down`，运行期使用一次性 schema `m6major_49e5d61858ec`，结束前 `DROP SCHEMA … CASCADE` 并核对 `public` 指纹前后一致、无其他客户端连接，最后 `pg_ctl stop -m fast`。

| 检查 | 命令 | 退出码 | 证据 |
| --- | --- | ---: | --- |
| Ruff lint | `ruff check .` | **0** | `backend-run/49e5d61858ec/ruff-check.log`（`All checks passed!`） |
| Ruff format | `ruff format --check .` | **0** | `ruff-format.log`（`124 files already formatted`） |
| mypy（strict） | `mypy` | **0** | `mypy.log`（`Success: no issues found in 61 source files`） |
| Alembic 往返 | `0009 → 0010 → 0009 → head` | **0** | `migration-cycle.log`（`0010 upgrade -> 0009 downgrade -> head upgrade verified with preserved 0009 row`） |
| 全量 pytest | `pytest`（全仓） | **0** | `pytest.log` + `pytest.xml` |

pytest 汇总（`pytest.xml` 的 `testsuite` 属性）：`tests=638, failures=0, errors=0, skipped=0, time=190.672`，控制台尾行 `638 passed in 190.72s (0:03:10)`。覆盖 M1–M6.2 全仓，达到交接要求的「638+ passed / 0 failed / 0 skipped」。

Alembic 往返的额外断言（`deepseek-major-01/migration_check.py`）：`0009` 阶段 `curator_tasks` 无 `turns/investigation/acquisition` 三列；插入一条 0009 形态的既有任务后升级到 `0010`，三列出现且默认值分别为 `[]` / `NULL` / `NULL`，旧行 `project/need/result` 不变；写入 JSONB 后降级回 `0009`，三列消失且旧行仍不变；再次升级到 `head` 后旧行仍不变、新列恢复默认值。这证明 `0010` 对既有数据是**向后兼容的纯增列**迁移。

生命周期断言（`lifecycle.json`）：

- 启动前 `55432` / `55433` 均无监听；`55433` 与原审计集群均为 `shut down`。
- 启动后 postmaster PID `57540`，`cluster_name` 标记匹配；`public` schema 指纹前后完全一致。
- 停止后 `55433` 磁盘状态 `shut down`、`listener_after=false`；`55432` 仍 `in production`，`pg_control` / `postmaster.pid` 摘要与运行前逐字节相同。

## 3. 前端工程全检

`pwsh -NoProfile -File scripts/frontend.ps1 -Action check`，退出码 **0**，日志 `deepseek-major-01/logs/frontend-check.log`（6,609 字节）：

- `oxlint src tests`：**Found 0 warnings and 0 errors.** `Finished in 10ms on 87 files with 96 rules using 20 threads.` — 与交接声明的 87 文件 0/0 一致。
- `node --experimental-strip-types --test tests/unit/*.test.ts`：`tests 27 / pass 27 / fail 0 / skipped 0`，`duration_ms 76.72` — 与交接声明的 27/27 一致。用例覆盖 `curatorEvidencePath` 的路径白名单、`curatorEvidenceBlob` 的三值一致性、`admitDataSource`/`submitDataAcquisition` 载荷透传、轮询与手动刷新的新旧回包取舍、下载失败回查抢占、可见性刷新与 `published_deliverable` 不回退。
- `tsc --noEmit && vite build`：退出码 0，`✓ 2395 modules transformed`，`✓ built in 249ms`，产出 `CuratorPage-CabJAt9d.js 62.27 kB / gzip 18.29 kB`。

## 4. 整合真实浏览器冒烟

### 4.1 环境与合规

| 组件 | 地址 | 说明 |
| --- | --- | --- |
| PostgreSQL | 隔离 `55433` / `kei_curator_test` / schema `m6_major_smoke` | system ID `7712719795111669484`，一次性 schema，收尾已 `DROP … CASCADE` |
| 后端 API | `http://127.0.0.1:8003` | 真实 `kei.bootstrap:create_app`，未改产品代码 |
| 规划器 | `http://127.0.0.1:8014/v1/chat/completions` | 确定性测试桩（OpenAI-compatible），仅按关键词产出 `updates` |
| 前端 | `http://127.0.0.1:4178` | `vite preview`，`KEI_API_TARGET=http://127.0.0.1:8003` |

**浏览器工具合规**：全部导航、交互、断言与截图均通过 `dsh-browser-cdp` 插件完成——`bcdp_status`（1 次，`available: true`、`toolFace.live = 24`）、`bcdp_navigate`、`bcdp_page_info`、`bcdp_js`、`bcdp_cdp`（仅 `Emulation.*` / `Browser.*` / `Input.dispatchMouseEvent` / `Page.captureScreenshot`）、`bcdp_script`（全部页面驱动）、`bcdp_screenshot`（1440×900 证据帧）。**未写任何独立 Node 脚本直连 Chrome WebSocket CDP 端口**（`direct_websocket_cdp_used: false`）。

视口：1440×900 经 `Browser.setWindowBounds(1456×995)` 校准，页面实测 `innerWidth=1440, innerHeight=900, dpr=1`；390×844 经插件内 `Emulation.setDeviceMetricsOverride` 生效（`innerWidth=390, innerHeight=844`），并用 `Page.captureScreenshot` 的 `clip` 裁剪出 390×844 的真实帧——因为 `bcdp_screenshot` 走窗口表面捕获，在本机最小窗口宽度（500 px）下无法产出 390 px 宽的图，这一点在证据中如实标注。

### 4.2 M6.1 路径：已有数据检索 + `EvidenceCard` + 固定证据下载

预置 1 条已发布表格（真实 API 导入 + 发布，非直接写库）：来源「松湾园区能耗台账（内部分析样例）」，许可「内部授权 - 仅限内部分析」，`songwan-monthly.csv` 3 数据行，`content_sha256 = e4810ac784c1ff0d69457d9aa68bb87c95dab78aef6d33daa0f8125110d97355`。

在 Portal 输入「帮我查一份 2026 年 8 月的松湾园区用电量表，仅供内部使用。」后：

- 规划器把需求解析为 `kind=table, query="松湾 用电量", month=2026-08, purpose=internal`，右侧摘要栏四项全部命中（类型/主题/期间/用途）。
- 返回 `status=satisfied`，`EvidenceCard` 呈现固定版本 `v1`、发布日 `2026-12-02`、来源、许可（含 usage_notes）、质量范围「仅验证文件基础完整性，不证明事实、来源或标签语义正确。」、源行 2/3/4 的完整表格、以及可展开的「版本标识与摘要」。
- 证据与直接 M5 接口**逐字段相等**（`JSON.stringify(direct) === JSON.stringify(evidence.result)` → `true`）。
- 「下载固定证据」按钮触发真实下载：HTTP **200**，`Content-Disposition: attachment; filename="kei-curator-09e09123-….json"`，`X-Content-SHA256` 与浏览器端 `crypto.subtle` 复算值均为 `1f7256b3f6785577a171d700c691861c7c8a90905755b984b9e8f05186627836`，5,809 字节，三值一致。

截图：`shots/01-m6-1-existing-evidence-1440.png`（1440×900，174,419 B）。目视核对：卡片标题「松湾 用电量月度表」、副行「固定版本 v1 · 发布于 2026-12-02」、来源/许可/质量范围三行、3 行源行表、折叠的「版本标识与摘要」、「下载固定证据」按钮可用，右侧「当前需求」四项齐全、「获取任务」显示「暂无获取任务」，无横向溢出、无错误条。

### 4.3 M6.2 路径：缺口调查 → 候选对比 → 两步授权 → 刷新恢复

**第一步：新对话触发外部缺口调查。** 输入「请找英国商业人口的官方统计表，仅用于内部分析。」→ `status=needs_authorization`、`acquisition.phase=awaiting_admission`、`evidence_url=null`、`result.evidence=[]`。返回 2 条官方候选：推荐首选「英国 2025 企业人口估计明细表」（`connector_kind=official_http`、`license_status=verified`、`Open Government Licence v3.0`、覆盖/时效/成本/质量风险齐全、`proposal_sha256=67bd613e…`）；备选「统计摘要」因「该资源的表示与所需数据类型不同」+「该 JSON 摘要目前没有 M5 文档交付路径」被正确标为不可准入。

截图：`shots/02-m6-2-controlled-flow-1440.png`（1440×900，198,308 B）。目视核对：推荐首选卡带「推荐首选 / 官方 HTTP / 许可已核实 / 来源已准入，待提交获取」四枚徽标，标题、发布机构 + 原始 URL、覆盖范围、许可依据、时效说明、成本说明、质量风险六行，右侧「获取任务」显示「来源已准入，待提交获取 · 5c744597」。

**第二步：来源准入（动作一）。** 点「核对来源与许可」展开内联表单，许可名预填 `Open Government Licence v3.0`，用途说明预填「内部分析」→ 点「确认来源准入」→ `phase=source_admitted`，`admitted_source_id=9554bbdc-…`，出现「提交受控获取任务」确认卡。

截图：`shots/02b-m6-2-acquire-confirm-1440.png`（1440×900，185,955 B）。目视核对：确认卡标题「提交受控获取任务」、候选标题、已准入来源 UUID、「平台按 M4 流程检查与取回原件，经质量核对并正式发布后才交付固定证据。」交付规则、「更新计划」下拉（单次/每日）、「提交获取任务」与「取消任务」按钮。

**第三步：提交受控获取（动作二）。** → `status=processing`、`phase=queued_check`、`check_id=6363c0be-…`、`subscription_id=de7037d7-…`、`evidence_url=null`、`result=null`。进度卡出现四段徽标（1.来源准入 / 2.检查获取 / 3.质检发布 / 4.固定交付），第 2 段高亮；深链「查看获取任务 / 查看订阅」出现（`asset_version_id` 尚为空，故加工/资产深链按条件不渲染，符合实现）。

**第四步：M4 派发与质量门禁。** 用 `AcquisitionDispatcher.run()` 驱动真实调度：`check → succeeded` → `curator → queued` → `fetch → succeeded` → 无更多工作。最终 `phase=pending_quality_review`，`status_detail="原件已取回并隔离，须经加工质检与人工核对后发布派生版本。"`，`asset_version_id=72d21ef4-…`，`evidence_url=null`、`result=null`。取回原件 `BPE_2025_detailed_tables.xlsx` 634,622 B，M1 基础检查判定 `text.utf8=false`、`quality.passed=false`、`status=quarantined` —— 与 M6.2 规格「未通过质量检查绝不提前交付」一致。对未发布的固定 URL 直接请求返回 **409**「该轮固定证据当前不可交付。」。

**第五步：整页刷新恢复。** `Page.reload` 后 `sessionStorage` 中的 `task_id` 使页面重新拉取任务：3 条 turn（`message` / `admit` / `acquire`）完整重放，历史气泡带各自 summary，最新轮渲染 `AcquisitionProgressCard`（徽标「原件已取回，待质量核对发布」、单次计划、四段进度第 3 段高亮、四条深链、刷新与取消按钮），右侧摘要栏同步为同一阶段与任务短 ID `d178390f`。

截图：`shots/03-m6-2-reload-restored-1440.png`（1440×900，188,762 B）。目视核对：多轮历史（用户气泡 + Curator 回复 + 来源准入确认 + 受控获取提交）全部保留，进度卡与右侧栏状态一致，无错误条，`overflow_x = 0`。

**第六步：真实外部来源全链路交付（Hugging Face）。** 为验证「正式发布后自动交付固定证据」而非止步于隔离，另起一条对话：「请从 https://huggingface.co/datasets/scikit-learn/iris/blob/main/Iris.csv 取一份内部分析用的表格。」→ 调查命中 `connector_kind=huggingface`、`repo_id=scikit-learn/iris`、`path=Iris.csv`、`revision=0bda0ce801be0fa2f464ff845a9d5ceae99aad7d`、`license=cc0-1.0`、`license_status=verified`、`cost="只获取单文件，元数据标示 5107 字节。"`（以上元数据均来自真实 `huggingface.co/api/datasets/...`，非 fixture）→ 两步授权 → 派发 `check/curator/fetch` 全部 succeeded → 原件 5,107 B、`text.utf8=true`、`csv.records=150`、`quality.passed=true`、`status=ready` → `POST /versions/{id}/publish` 返回 200 → `get_data_task` 变为 `status=partial`、`phase=published_deliverable`、`status_detail="已核对正式发布和固定证据，可下载。"`，`evidence_url=/api/v1/curator/tasks/2c0a12fe-…/evidence/353f3a32-…?sha256=9034f01d…`。

固定证据校验：HTTP **200**，19,173 字节，`Content-Disposition: attachment; filename="kei-curator-353f3a32-….json"`；URL 钉扎值、`X-Content-SHA256`、浏览器复算值三者均为 `9034f01ddf646c7b4c261e25a270f7de948ac31e7cf739ad8d2de20bf0e13708`；去掉 `?sha256` 的同一 URL 返回 **409**；证据内的表格结果与直接 M5 查询逐字段相等；`result.gaps=["当前固定查询页只覆盖部分匹配源行。"]` 如实说明分页边界。

截图：`shots/05-m6-2-hf-published-delivery-1440.png`（1440×900，170,183 B）。目视核对：「已正式发布，可交付证据」徽标、四段进度第 4 段高亮、Iris 固定查询页 12 行（源行 2–13，含 Id/SepalLengthCm/…/Species 七列）、右侧「获取任务」同阶段与任务短 ID `2c0a12fe`、底部「下载固定证据」可用、无错误条、表格自身有横向滚动条但文档级 `overflow_x = 0`。

### 4.4 窄屏 390×844 复核

| 指标 | 折叠态 | 展开态 |
| --- | ---: | ---: |
| `innerWidth` / `innerHeight` | 390 / 844 | 390 / 844 |
| `documentElement.scrollWidth` | 390 | 390 |
| `overflow_x = scrollWidth − clientWidth` | **0** | **0** |
| 顶部 `<details>` 高度 | 46 px | 233 px |
| 桌面 `<aside>` 的 `display` | `none` | `none` |

`<summary>` 可点击切换（`open: false → true → false`），展开后内容为「当前需求」四项 + 分隔线 + 「获取任务」阶段徽标与任务短 ID。折叠态与展开态各留一张 390×844 截图。

截图：`shots/04-m6-narrow-390x844.png`（57,258 B，折叠态）与 `shots/04b-m6-narrow-390x844-expanded.png`（56,706 B，展开态）。目视核对：顶部折叠条显示「▶ 当前需求与获取任务 · 来源已准入，待提交获取」，对话区与候选卡纵向堆叠，卡片内文字自动换行，无横向溢出。

### 4.5 截图清单（逐张 `read_image` 目视核对）

| 文件 | 尺寸 | 字节 | SHA-256 |
| --- | --- | ---: | --- |
| `01-m6-1-existing-evidence-1440.png` | 1440×900 | 174,419 | `5a19cf6d99ae39dd4767568aa3c4e3ca0c9193ccb92faf1c8386bd5b6b0e584e` |
| `02-m6-2-controlled-flow-1440.png` | 1440×900 | 198,308 | `f511f3183fdc4125bdff57f7960a4b918d163189d0b12978a84c8bb560f96df2` |
| `02b-m6-2-acquire-confirm-1440.png` | 1440×900 | 185,955 | `37e00ced1db50a17c946031d058adc7f573d6efa1aa479437f62104f5af0b6e3` |
| `03-m6-2-reload-restored-1440.png` | 1440×900 | 188,762 | `5590ba46c139fab5597236804fde2d56a2ffc81aa5e66589983b10f4863abda9` |
| `05-m6-2-hf-published-delivery-1440.png` | 1440×900 | 170,183 | `23fad6e8394862314a0047f88136d283361a9ff73211146f7d0e12ab23783887` |
| `04-m6-narrow-390x844.png` | 390×844 | 57,258 | `4799113848acabcc69a8a50f203aa86663e76c994cc3c2d531a4e05beb76c662` |
| `04b-m6-narrow-390x844-expanded.png` | 390×844 | 56,706 | `0f6f8a8232ebb8be18aa12286ed2c5f425ff920c60ca949259c3c390307d6bd8` |

7 张截图与 `ui-smoke-major.json` 的清单严格 1 对 1（文件名、尺寸、字节、SHA-256 全部一致），`all_overflow_zero = true`、`all_viewport_match = true`。

## 5. 规格矩阵逐项裁定

### M6.1（`m6-1-spec.md:9-14`）

| ID | 裁定 | 依据 |
| --- | --- | --- |
| `conversation` | **pass** | 多轮自然语言提出/补充/修改需求实测；`needs_clarification` / `partial` / `no_results` / `needs_authorization` 四态均可达 |
| `evidence` | **pass** | 表格实查与直接 M5 逐字段相等；`EvidenceCard` 含发布、版本、来源、许可、覆盖（源行）、质量范围、原始位置 |
| `access` | **pass** | 服务端按 `project + caller` 绑定；撤权后 `evidence_url` 变 `null`、旧固定 URL 409 |
| `limits` | **pass** | 幂等重放不重复建单；`cancel` 留痕且重放稳定；轮次与模型调用上限由 `_message_count` / `model_calls` 强制 |
| `entrypoints` | **partial** | Portal 走完整 UI；业务 Agent 走真实 Bearer + 同一组端点验证权限矩阵与幂等，但**未启动真实 LLM 父 Agent**（见 8.2） |
| `regression` | **pass** | 后端 638 pytest / Ruff / format / mypy / Alembic 全过；前端 87 文件 0/0、27/27、build 通过；浏览器交互实测（真实模型计量见 8.3） |

### M6.2（`m6-2-spec.md:44-49`）

| ID | 裁定 | 依据 |
| --- | --- | --- |
| `investigation` | **pass** | 结构化多候选（机构/连接器/地址/目标/覆盖/许可及状态/时效/风险/成本/推荐/阻断）齐全；`proposal_sha256` 绑定需求，改条件后旧提案 `admit` 返回 409；调查与待授权阶段 10 张业务表计数前后完全一致（`zero_write = true`） |
| `authorization` | **pass** | `allow_admit`/`allow_acquire` 双权限：仅 `admit` 权限的调用方 `admit` 200 / `acquire` 403；无权限 `403`；准入后撤权 `acquire` **409**「来源许可已撤销或与准入确认不一致。」；`external` 用途 `status=needs_authorization`、`investigation=null`、`acquisition=null`、零写入 |
| `acquisition_lifecycle` | **pass** | HF 真实远端走通「发现 → 准入 → 受控获取 → 质量发布 → 固定证据交付」；GOV.UK 链路验证「隔离 → 未发布 → 拒绝交付 409」；撤回后 `phase=quality_blocked`、`blocked_reason="资产版本已撤回发布。"`、`evidence_url=null`、旧 URL 409 |
| `idempotency_recovery` | **pass** | 4 线程并发 `admit` 只产生 1 个 source、4 线程并发 `acquire` 只产生 1 个 check；API 重启后 `get_data_task` 完整恢复 3 条 turn 与 `check_id`/`subscription_id`，重放 `acquire` 返回同一 `check_id`，6 张业务表计数前后一致（`no_duplicate_rows = true`） |
| `entrypoints` | **partial** | 同 M6.1，真实父 Agent 本轮未复跑（见 8.2） |
| `regression_ui` | **pass** | 隔离 55433 全量 pytest / Ruff / format / mypy 通过；前端 lint/test/build 通过；`bcdp_*` 实测 1440 与 390 零横向溢出，逐张目视核对 |

### M6 总规格（`spec.md:35-44`）

`spec.md:39-40` 的两条完成条件均已覆盖；`spec.md:42` 的「双入口验收」中 Portal 侧完成、父 Agent 侧仅契约层（见 8.2）；`spec.md:44` 的「来源发现、准入、获取和发布各有明确状态，正式下载复用现有平台的许可与完整性校验」由 12 状态机与三值 SHA 校验实测满足。

## 6. 清理与隔离

`cleanup-verify.json`（真实动态时间戳 `2026-12-02T05:01:08+08:00`）判定 **pass**：

- 临时服务全部停止：`8003`（API）、`8014`（规划器桩）、`4178`（vite preview）。
- 收尾后跟踪端口 `55432 / 55433 / 8003 / 8014 / 4178` **均无监听**（`listening_ports_after: []`）。
- 测试集群 `55433`：一次性 schema `m6_major_smoke` 已 `DROP … CASCADE`（`schema_removed=true`，剩余 schema 仅 `public`），无其他客户端连接（`other_clients=0`），`pg_ctl stop -m fast` 退出码 0，磁盘状态 **`shut down`**。
- 生产集群 `55432`：未连接；system ID `7705865858197347132`、状态 `in production`、`global/pg_control` SHA-256 `90d30b87672fcc015ad99de74c0688da7e6d912fa89c4293074daab2c5ac7896`、`postmaster.pid` SHA-256 `b66234ff81446b353a74e845c81a01c4c57604256a6e00791b650d63b7b201a1` —— 与入场时逐字节一致，**未被触碰**。
- 原审计集群 `7708048035022225280`：前后均为 `shut down`。
- `KEICurator-demo` 工作树全程未进入、未读写。
- 全部临时文件写 E 盘 `E:\Codex存储\KEICurator-m6-major\deepseek-major-01\`；已复查 C 盘 `TEMP` 无本轮日志残留（唯一 C 盘写入是 DSH 运行时自身的工具输出溢出文件，非本轮证据）。

## 7. 目录统计

`directory-stats-major.json`（写完所有证据后统计）：

| 范围 | 文件数 | 总字节 |
| --- | ---: | ---: |
| 证据正文（不含 `tmp/` 临时缓存） | **75** | **2,694,267** |
| `tmp/`（mypy/pytest 缓存，单列不计入证据） | 811 | 20,941,487 |
| 全目录合计 | 886 | 23,635,754 |

证据正文按目录：`shots/` 7 文件 1,031,591 B、根目录 34 文件 893,366 B、`backend-run/49e5d61858ec/` 10 文件 92,981 B、`logs/` 21 文件 36,496 B、`smoke-objects/` 3 文件 639,833 B（取回的原件样本，含 634,622 B GOV.UK XLSX 与 5,107 B Iris CSV）。

## 8. 残余边界与如实记录项

**8.1 Roboflow 现场凭据实测仍为 `not run`。** 本机 `KEI_ROBOFLOW_API_KEY` 未配置，`CuratorInvestigation.roboflow_key` 为 `None`，无凭据时调查走占位候选降级路径。代码层由 `test_roboflow_metadata_candidate_pins_version_and_blocks_restricted_license` 用固定响应覆盖（`All rights reserved` → `blocked`、换许可 `admit` 409 零写入、`rf-version-1` 固定进台账），但**未经真实 Universe API 验证**。

**8.2 真实父 Agent 双入口本轮未复跑。** Portal 侧为完整 UI 实测；业务 Agent 侧用真实 Bearer 直调同一组 HTTP 端点，验证了权限矩阵（`allow_admit`/`allow_acquire` 组合）、`403` 零写入、`409` 撤权阻断与幂等重放，属**契约层等价**。candidate-05 轮次的 Qwen3-4B 父 Agent 实测（9 次父模型 + 1 次规划器、`33,618.38 ms`、`CNY 0`）本轮未复跑，沿用既有证据。

**8.3 本轮规划器为确定性桩，`usage` 字段不具计量意义。** 桩返回固定 `{"prompt_tokens": 12, "completion_tokens": 8}`，因此 `ModelUsage` 不可用于费用结论；`spec.md:42` 要求的「记录两层模型的总调用次数、耗时和费用」在本轮不成立。

**8.4 GOV.UK 全链路止步于质量门禁，原因在环境而非代码。** 取回的 `BPE_2025_detailed_tables.xlsx`（634,622 B）被 M1 基础检查隔离（非 UTF-8），需要 `xlsx-semantic` 加工 + 人工核对 + 派生发布才能交付；本机隔离环境无该加工运行时（`openpyxl` 未安装、`Processing.tables.identity()` 无固定 manifest），因此「原件隔离 → 派生发布 → 固定交付」这一段本轮未走通。这是**符合规格的阻断**（`evidence_url=null`、未固定 URL 409），不是缺陷。

**8.5 证据 URL 钉扎在新旧两条路径上不对称。** M6.2 acquisition 路径的 `evidence_url` 带 `?sha256=`，M6.1 旧路径不带；前端对无钉扎的 URL 只校验响应头与字节自洽。后端仍执行 `revalidate` + `X-Content-SHA256`，内容可信，缺的是「URL 即承诺」这一层。已在双轴审查 SPX-4 记录。

**8.6 本轮未验证「获取进行中再发消息」会清空 `acquisition` 关联。** 该行为来自 `curator_tasks.py:205` 的静态路径判定，本轮未发起真实追问复现；已作为 SPX-2 在双轴审查中列为逻辑偏差，建议 GPT 复核时确认是否为预期设计。

## 9. 证据索引

| 文件 | 内容 |
| --- | --- |
| `entry-candidate-verify.json` / `exit-candidate-verify.json` | 38 文件逐项 SHA-256 比对（入场 / 收尾） |
| `backend-run/49e5d61858ec/` | `ruff-check.log`、`ruff-format.log`、`mypy.log`、`migration-cycle.log`、`pytest.log`、`pytest.xml`、`postgres.log`、`pg_ctl-*.log`、`lifecycle.json` |
| `logs/frontend-check.log` | 前端 `oxlint` / `node --test` / `tsc + vite build` 原始输出 |
| `ui-smoke-major.json` | 浏览器冒烟全量断言、视口实测、截图清单与 SHA-256 |
| `shots/` | 7 张证据截图（5 张 1440×900 + 2 张 390×844） |
| `smoke-state.json` / `smoke-teardown.json` | 一次性 schema 与集群生命周期 |
| `cleanup-verify.json` | 端口、集群状态、`55432` 控制文件摘要、Git 身份 |
| `directory-stats-major.json` | 证据目录文件数与字节数（统计时间 `2026-12-02T05:22:32+08:00`） |
| `backend_guard.py` / `migration_check.py` / `smoke_up.py` / `smoke_down.py` / `drive_dispatcher.py` / `probe_*.py` / `restart_part_*.py` / `planner_stub.py` / `seed_asset.py` / `aggregate_major.py` | 本轮全部临时脚本，可复跑 |
| `diff-backend-src.txt` / `diff-frontend-src.txt` / `diff-generated.txt` / `diff-docs-full.txt` | 双轴审查使用的完整 diff 快照 |
| `openapi-exported-lf.json` | 从 `create_app().openapi()` 重导出，与 `frontend/openapi.json` **逐字节一致**（同 SHA-256 `3d20b25b538c223fa9501d3826cd1a41c36adc824c157820ace8603f94ba0a45`） |

## 10. 下一步

1. 交 **GPT（`codex`，READ-ONLY）** 执行大阶段技术复核，重点确认双轴审查中的 SPX-1（许可判定过宽）与 SPX-2（新轮次清空台账）是否为预期设计。
2. 复核通过后生成 `m6-human-review.md`，交由用户大阶段人工审查。
3. 按授权拆分中文提交；提交前需补登记 `docs/development/stages/README.md` 的 `m6-major-handoff.md` 与两份大阶段报告（双轴审查 S-2）。
