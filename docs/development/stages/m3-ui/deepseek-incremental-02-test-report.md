# M3-UI candidate-02：增量独立测试报告

2026-11-12 至 2026-11-13。执行者：**Deepseek（deepseek-v4.1-flash），DSH 会话**。状态：**增量全量测试完成，未发现阻断缺陷**；本报告不宣布阶段通过，最终技术复核仍由 GPT 执行。

## 身份与独立性

- 本人未参与 M3-UI 开发：初期首页与 Portal 由 GPT 实现，额度中断后由 Deepseek 接续补全并冻结 candidate-01，本轮 candidate-02 的修复补丁由 GPT 实现。**本轮修复非本人所写，故本次为对 GPT 补丁的独立测试**，不构成「开发者自测」。
- 历史 DS 接续开发身份另见[原测试报告](deepseek-test-report.md)；本报告不覆盖、不改写该记录，也不把本轮结果外推为 candidate-01 已被独立验收。
- 本文与 `DEEPSEEK_TEST_REPORT.md` 的执行主体虽同为 Deepseek，但对象不同（candidate-01 由 DS 自测，candidate-02 由 DS 独立测试 GPT 补丁），不可混为一次验收。

## 固定对象与一致性核对

| 项目 | 实际结果 |
|---|---|
| 候选 | `E:/Codex存储/KEICurator-audits/M3-UI/candidate-02` |
| metadata 冻结时间 | `2026-11-12T13:31:02.088608+00:00`（即 21:31:02+08:00），与目录时间戳一致 |
| 文件数与字节 | **252 文件 / 2,521,812 字节**，与 manifest 自身登记一致 |
| manifest SHA-256 | `715dc6961b8b9b3e9bc6432ee1344655661ee0688b9eb626842845bfba61485e`，与 `metadata.json.manifest_sha256` 一致 |
| 逐文件哈希 | 252 份全部核对：**missing=0，mismatch=0** |
| 工作区漂移 | 测试前 **drift=0/252**；18 组浏览器用例与后端 pytest 全部结束后再次核对，**drift=0/252**，实现未在测试中被改动 |
| 分支／HEAD | `main`，`f10f4d3f3293274c19f7bfb1807d1642e7ee157e`，无新增 commit |
| 增量范围 | `changes.json` 263 条＝19 changed＋5 added＋4 deleted＋235 `scope_omitted_existing_reference` |
| 范围收窄项 | 235 条被排除项在工作区**全部仍存在**（gone=0），其中 233 条 `design-demos`、2 条 `.huashu-design`；**无一条属于产品源码/测试/脚本**，与交接说明一致 |
| 后端是否改动 | 与 candidate-01 逐文件比对：**backend 目录 0 个文件变化**，佐证「后端源码未变」的说法 |

基线对照：`candidate-01/files`（486 文件 / 33,451,154 字节，manifest `47c630fe…`）。

## 环境

Windows；Node.js 24.21.0；Python 3.12（`backend/.venv`）；PostgreSQL 18.6 @ `127.0.0.1:55432`；Edge（Playwright `channel: msedge`）；`dsh-browser-cdp 1.7.5`（DSH 内实际加载）。测试库仅 `kei_curator_test`，业务库 `kei_curator` 未连接、未写入、未重置。

隔离链路：`scripts/browser-api.ps1 -ResetTestDatabase -Port 8012`（脚本内断言库名必须是 `kei_curator_test`）＋ `scripts/frontend.ps1 dev -Port 5173 -BackendPort 8012`。开始前已确认 5173/8012/8000 无其它监听进程，全程单人串行，未与其它会话并发。

## 执行记录

| 用例／套件 | 实际命令 | 结果 | 证据 |
|---|---|---|---|
| 前端工程检查 | `scripts/frontend.ps1 check` | **pass**：oxlint 53 文件 0 警告 0 错误；单元 **15/15**；`tsc --noEmit` 与 Vite 生产构建通过 | `evidence/codex-incremental-02/frontend-check.log` |
| 后端工程检查 | `scripts/backend.ps1 check` | **pass**：ruff check 通过、ruff format 24 文件已格式化、mypy strict 16 文件无问题、pytest **128 passed**（11.35s） | `evidence/codex-incremental-02/backend-check.log` |
| 浏览器全量回归 | `KEI_E2E_ISOLATED=1 npx playwright test` | **pass：18/18，54.3s，一次执行**（lifecycle 10＋home 6＋scene-recovery 2） | `evidence/codex-incremental-02/browser-full.log` |
| DSH 浏览器核对 | `dsh-browser-cdp` 实际工具调用 | **pass**，明细见下节 | `dsh-quality-1440.png`、`dsh-quality-empty.png`、`dsh-csv-390.png` |

计数单位：前端单元 15（node:test 用例）、后端 128（pytest 用例）、浏览器 18（Playwright test）、DSH 核对按场景计，**互不相加**。

> 说明：GPT 交接记录本轮为「17＋1 两次执行」，原因是同源保护用例硬编码 `127.0.0.1:8012` 与 `5173`。本次在 5173→8012 的链路上，该用例与其余 17 组同源，故**一次 18 组全部通过**；两者不矛盾，均指同一 18 个不同用例。

## DSH 浏览器测试（dsh-browser-cdp 实际执行）

插件与入口：`dsh-browser-cdp 1.7.5`，工具经 `bcdp_*` 实际调用（`bcdp_status`/`bcdp_doctor`/`bcdp_navigate`/`bcdp_js`/`bcdp_script`/`bcdp_screenshot`/`bcdp_cdp`）。入口 `http://127.0.0.1:5173`，浏览器 Chrome（ego runtime），无账号体系（本轮本机无 token/登录）。

| 场景 | 前置 | 实际步骤与结果 | 结论 |
|---|---|---|---|
| 质量页统计口径 | 测试库 15 份隔离、16 份待发布、5 份已发布 | 三卡实读 `15 份资产`/`16 份资产`/`5 份资产`，卡片描述「按资产的最新版本状态计数」，徽标「当前记录」 | pass |
| 前 N 份与总数 | 同上 | 标题区显示「这里显示前 8 份，共 15 份资产」，列表实际渲染 8 行 | pass |
| 入口带筛选 | 同上 | 点「在资产库中筛选」→ `/portal/assets?status=quarantined`，状态下拉值 `quarantined`，`找到 15 份资料`，`第 1 / 2 页` | pass |
| 全量分页 | 同上 | 点「下一页」→ `第 2 / 2 页`，可见 `…-10`/`…-11`/`…-12`；即 8 条预览之外的记录可达 | pass |
| URL 刷新保持 | 同上 | 刷新后下拉仍为 `quarantined`、`找到 15 份资料`；改选「全部状态」后 URL 去掉参数，后退恢复 `quarantined` | pass |
| 状态白名单 | 手工构造 URL | `?status=bogus` 被忽略（下拉为空、显示全部）；`ready/quarantined/published/withdrawn/empty` 五值均被接受，与后端 `latest_status` 的五个取值一致 | pass |
| 质量入口直达页签 | 隔离资产 | 从质量页打开详情：`质量` 页签 `aria-selected=true`，标题「基础完整性检查未通过」，无需手动切换 | pass |
| 空态语义 | 清空 `kei_curator_test`（仅测试库） | 显示「当前没有最新版本被隔离」＋「这里只统计资产的最新版本状态，不代表所有资料都已检查或没有历史隔离版本」，不再宣称全部通过 | pass（文案）；见缺陷 D-3（图标） |
| CSV 换行与限高 | 新建含多行单元格的 CSV 并发布 | `td`/`th` 计算样式 `white-space: pre-wrap`；`.csv-preview` `max-height: 384px`、`overflow-y: auto`；`hash-value` 计算字体为 monospace | pass |
| 390 宽 CSV | 同上，视口 390×844 | 页面 `scrollWidth=390`＝`innerWidth`，无横向溢出；对话框 358px，CSV 容器 client=scroll=291px，单元格仍 `pre-wrap` | pass |
| 三尺寸 | 1440/768/390 × `/`、`/portal`、`/portal/assets`、`/portal/sources`、`/portal/quality` | **15 次**核查：`scrollWidth ≤ innerWidth`，每页单一 `main` | pass |
| 七模块导航 | `/portal` | 七个链接逐一点击，路径与 `h1` 全部正确；`history.back()`/`forward()`/刷新后路径与标题一致 | pass |
| 首页示例隔离 | `/` | 滚动与阶段交互前后：资产 22→22、来源 6→6，**无业务写入** | pass |
| 减少动态 | `prefers-reduced-motion: reduce` | `matches=true`，场景 `data-scene-ready=true`、`phase=0`，标题与 3 个 Portal 入口可用 | pass |
| WebGL 不可用 | 注入 `getContext('webgl*')→null` | `canvas` 数 0、`data-scene-ready=false`、回退文案「本设备暂不显示 3D 效果」可见，`h1` 与 3 个 Portal 入口仍可用 | pass |
| 初始化中途失败 | 注入：`ResizeObserver.observe(home-scene)` 在监听已挂载后抛错 | 立即清理：探针 `listeners=0`、`disconnects=2`、`contexts=1`、`lost=1`（上下文实际已丢弃）；显示回退 | pass |
| 失败后重入 | 同上，续行 | 重新进入首页 `data-scene-ready=true`、`canvas=1`；再离开后 `listeners=0` | pass |
| 真实下载 | 发布后取件 | `GET /versions/{id}/download` → 200，`content-disposition: attachment; filename*=utf-8''…`，**55 字节与响应头一致，实测 SHA-256 与版本 `content_sha256` 一致**，UTF-8 正文（含 emoji）完整 | pass |
| 许可撤销／恢复 | PATCH approval | 撤销后「获取 vN」禁用并显示「来源尚未批准或许可不明确…」；恢复后重新可用 | pass |
| 撤回 | UI 完整操作 | 提交原因后提示「该版本已撤回，不能再次发布」，按钮禁用；API 复发布 **409**、下载 **409** | pass |
| 坏新版保留旧版 | v1 已发布 + v2 隔离 | 目录 `latest=quarantined`、`deliverable=v1`；**v1 下载 200**，v2 禁用 | pass |
| 对话框焦点 | 质量页 | 打开后焦点进入对话框（落在「关闭」），Esc 后对话框移除且**焦点回到触发按钮** | pass |

未在 DSH 独立执行：滚动文字渐变颜色往返的具体断言（由 `home.spec.ts:41` 覆盖，本人未在 DSH 复现颜色变化）、Firefox/Safari、低端真机性能、非 390 宽度的对话框内部尺寸。

## 发现

**本轮未发现阻断级缺陷。** 以下为记录质量与判断项，均不影响已测功能行为：

| 编号 | 级别 | 位置 | 事实与证据 |
|---|---|---|---|
| D-1 | 中（文档） | `HANDOFF.md:28`、`:95` | 同一候选 diff-stat 记 `+22058/−794`，而 `candidate-01/diff-stat.txt` 与 `SPEC.md:58` 均为 `+22059/−794`；`:95` 仍写 manifest 应为 `8fddac77…`，实测 candidate-01 为 `47c630fe…`（`8fddac77…` 属已被取代的 `candidate-01-preFrozen1805`）。故 `CODEX_REVIEW.md:35`「旧时间与字节叙述已校正」的表述过宽。 |
| D-2 | 中低（文档） | `AGENTS.md:17` | 仍写「首页获准沿同主题制作可运行稿，具体设计待评价」，与本批 `README.md:6`、`FEATURE_MAP.md:3`、`FRONTEND_BRIEF.md:27`（首页已获批并迁入正式前端）矛盾。AGENTS.md 是接手第一入口，口径不一致会误导后续角色。 |
| D-3 | 低（判断项） | `QualityPage.tsx:46` | 空态标题与说明已按裁定改写，但图标仍为 `CheckCircle2` 对勾，视觉上仍可能被读成「全部通过」。属判断项，非硬缺陷。 |
| D-4 | 低（覆盖缺口） | `lifecycle.spec.ts:412` | 只断言 `/显示前 8 份/`，未断言「共 N 份资产」与统计卡的「份资产」单位；这两处修复目前**只有本次人工 DSH 核对**，无自动化回归。 |
| D-5 | 低（噪声） | `scene.ts`、`.gitignore` | `scene.ts` 由全 CRLF（565/0）变为 539 CRLF＋41 bare LF 混行；`.gitignore` 整文件 CRLF→LF，550→547 字节而规范化后内容完全相同。与修复无关的字节噪声，增大逐字节复核成本。 |
| D-6 | 低（记录） | `scene.ts:496` | `PCFSoftShadowMap`→`PCFShadowMap` 未见于 `CODEX_REVIEW`/`INCREMENTAL_HANDOFF_02` 任何裁定项。实测 three 0.186.1 `three.module.js:9150-9152` 对该枚举 `warn('… has been removed. Using PCFShadowMap instead.')` 并回落为 `PCFShadowMap`，故属**消除运行期警告的等价改动**，不是行为回退；仅缺记录。 |

## 结论与门禁

- 对 candidate-02 增量验收条件的结论：**通过（未发现阻断缺陷）**。D-1/D-2 建议在交接文档中修正，D-4 建议补断言；D-3/D-5/D-6 为判断项或记录项，可按成本取舍。
- 「全量」对应：前端 15 单元＋lint/类型/构建；后端 128 pytest＋ruff/mypy；浏览器 18 组；DSH 22 个场景（见上表）。
- 未覆盖：Firefox/Safari、低端真机性能、DSH 滚动渐变颜色断言、非 390 宽度对话框内部尺寸、真实公网/多用户场景（本轮无账号与部署）。
- 本报告为**独立测试**，不替代 GPT 的最终技术复核；D-1/D-2 若修正会产生新候选，须按影响重新核对清单。

## 产物

- 证据目录：`E:/Codex存储/KEICurator-audits/M3-UI/evidence/codex-incremental-02/`，`manifest.json` 登记 6 份文件的字节与 SHA-256（`api-8012.log`、`vite-5173.log` 因服务仍在写入未纳入哈希清单）。
- 候选对象：`E:/Codex存储/KEICurator-audits/M3-UI/candidate-02`，manifest `715dc696…`。
- 未提交、未 push、未部署；未启动 M3.1。
