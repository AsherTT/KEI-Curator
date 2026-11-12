# M3-UI 独立测试报告（Deepseek）

> 按 [M3-UI 交接单](handoff.md) 与 [M3-UI SPEC](spec.md) 执行全量测试。**角色例外声明见下节**，不冒充常规合规流程。

## ⚠ 补记：本报告的结论只对应 candidate-01，**当前工作区已不同**

本报告主体于 2026-11-12 19:00 完成，固定对象为 `candidate-01`（486 文件）。

**21:08–21:10 工作区又被改动，而我验收的 candidate-01 未更新，也未生成新候选。** 我于 21:10 后发现并逐一复核，实际漂移 12 项：

| 变更 | 性质 |
| --- | --- |
| `frontend/package.json`、`package-lock.json` | 移除 `recharts 3.8.0` |
| `components/ui/{chart,input-group,progress,select}.tsx` **删除** | 移除 4 个 0 引用组件 |
| `features/catalog/AssetDetail.tsx` | 新增 `initialSection?: Section`；`.text-preview/.csv-preview/.hash-value` 补等价 Tailwind 类（`font-mono`/`pre-wrap`/`overflow-auto`） |
| `features/portal/QualityPage.tsx` | 卡片改名+加「份资产」单位+「按资产的最新版本状态计数」；筛选链接带 `?status=quarantined`；列表加「显示前 N 份，共 M 份」；空态文案澄清；传 `initialSection="quality"` |
| `features/portal/AssetLibraryPage.tsx` | 支持从 URL 读 `status`，`setStatusFilter` 写回 query |
| `features/home/scene.ts` | 抽出 `releaseRenderer()` + `rendererReleased` 幂等守卫；`forceContextLoss()`；初始化失败与卸载共用清理 |
| `tests/browser/lifecycle.spec.ts` | 断言加强：质量页改为断言 `aria-selected=true`（不再手动点）；新增 13 条隔离数据的深链/分页/刷新/前进后退；CSV `white-space` 断言 |
| **新增** `tests/browser/scene-recovery.spec.ts` | 2 组：分块加载失败仍可浏览、初始化中途失败立即清理并可恢复 |

**这些改动正好对应我 19:00 报告指出的问题**（未用组件与 `recharts`、缺失 CSS 类、`scene.ts` 两个清理缺口、质量页不定位页签、卡片名实不符、筛选不带状态）。因此：

- 本报告下方的 176 项结论**只对 candidate-01 有效**，不覆盖当前工作区。
- 我已在改动后重跑：**前端 check 通过**（52 文件 0 警告、15/15 单元、tsc + 构建成功；主 CSS 由 80.81 kB 降至 69.22 kB）、**Playwright 18/18 通过（53.7 秒）**。见 `logs/postfix-frontend-check.log`、`logs/postfix-playwright-round3.log`。
- **但仍需重新冻结候选并重新验收**：当前工作区没有对应的 manifest，无法再做逐文件哈希一致性证明。谁改的、何时冻结，需要 GPT 或用户确认后才谈得上门禁。

其间我遇到两次**非产品问题**的失败，均如实保留日志：
1. `home.spec.ts:150` 一次 `ENOENT ... recording10.trace` —— Playwright `trace:'retain-on-failure'` 写 trace 的竞态，**单独重跑即通过**（`logs/retry-portal-nav.log`）。
2. `lifecycle.spec.ts:28` 一次失败 —— 我上一轮跑完留下数据导致测试库非空，`-ResetTestDatabase` 后全绿（`logs/postfix-playwright-round2.log` 保留失败现场）。

## ⚠ 再补记：21:15 交接文档被更新，但引用了不存在的文件

2026-11-12 21:15，`HANDOFF.md`、`SELF_CHECK.md`、`SPEC.md` 被再次改写。我逐条核对了这些更新，**大部分修正是对的**，但也有未完成的引用。事实如下：

**已改对（我核验确认）**：
- 署名修正为「作者：Deepseek（接续开发与交接）；前期实现为 GPT」——与我的会话取证一致。
- 证据字节数由 `3,188,430` 改为 `3,260,366`——**与我实测一致**（47 内容文件 / 3,260,366 字节）。
- 候选字节数 `33,451,154` 与 `manifest.json` 的 `totalBytes`、`metadata.json` 的 `byte_size` **完全一致**。（此条我最初按旧值 33,450,316 判断为「未改对」，复查后确认是我看错了旧记录，**撤回该判断**。）

**仍未改对（我核验确认）**：
- HANDOFF:95 仍写「候选 manifest SHA-256 应为 `8fddac77…`」，而**实际 manifest SHA-256 是 `47c630fe66e8fd6247014d2e59535ad57abe6e475619f6ff287a7b845a4bd2c1`**。这条不一致仍然存在。

**空引用（最需要处理）**：
- HANDOFF 顶部与「独立验收任务」两处指向 `INCREMENTAL_HANDOFF_02.md` 与 `CODEX_REVIEW.md`，但**这两个文件在整个仓库中都不存在**（我全仓搜索确认；`docs/collaboration/records/M2/` 下有一个同名的 M2 文件，不是本阶段的）。
- **也没有新的 candidate 目录**：`M3-UI/` 下仍只有 `baseline-20261112`、`candidate-01-preFrozen1805`、`candidate-01`、`evidence`。

**结论**：GPT 的复核修复看起来已落到工作区（代码改动与我的建议一一对应），但**交接文档指向的「新补丁候选」与「逐项裁定」尚未落盘**。当前状态是「代码已改、但既没有新候选清单，也没有对应的交接与裁定记录」。在补齐之前，任何人都无法对这批改动做逐文件哈希一致性与独立复验。

## 角色例外（用户授权，必须如实记录）

按 [ROLES_AND_WORKFLOW](../../../collaboration/roles-and-workflow.md)「自己开发的阶段仍交未参与开发的独立验收角色，不能用开发自检替代验收」，本轮 **Deepseek 本人参与了 M3-UI 开发，按规则不能担任本阶段独立验收者**。

用户于 2026-11-12 明确答复：「这次的改动由于gpt的额度用完了，暂时由ds进行开发和测试和验证」。因此本轮测试是**用户授权的例外**，不是常规合规独立验收。落款与门禁含义：

- 本报告署名 **Deepseek（deepseek-v4.1-flash）**，性质为「开发者执行的全量测试」，**不是跨模型独立验收**。
- M3-UI 大阶段门禁**仍未满足**：仍需一位未参与开发的 GLM 或 Deepseek 会话复核，或由 GPT 额度恢复后复核。
- 本报告不写「独立验收通过」，也不改写任何既有报告署名。

另：交接单与 SELF_CHECK 均署名「GPT（Codex）」开发，但事实核查显示本轮开发会话为 `session-bb39c857`（provider=`workbuddy`，model=`deepseek-v4.1-flash`），即 Deepseek。该署名偏差已记录在本报告「问题清单」中，交 GPT 复核时一并裁定。

## 测试对象与计划

- 任务／Spec 与验收条件：[M3-UI SPEC.md](spec.md) 的「验收矩阵」6 行、「页面与路由」9 张路由、「必须保留的 M1/M2 业务」6 条。
- 测试角色／实际模型版本：**Deepseek**（用户授权例外）/ `deepseek-v4.1-flash`（DSH 会话 `session-e961827f…`）。
- 是否参与该阶段开发：**是**（`session-bb39c857` 完成首页、Portal、`/portal/quality`、旧版清理）。据此本报告只作开发者全量测试，不作独立验收。
- 分支／baseSHA／headSHA：`main`；baseSHA = headSHA = `f10f4d3f3293274c19f7bfb1807d1642e7ee157e`，本轮无新提交。
- 固定对象一致性：
  - 候选 `E:/Codex存储/KEICurator-audits/M3-UI/candidate-01`，`manifest.fileCount=486`；**486/486 逐文件 SHA-256 全部命中，0 缺失 0 不一致**。
  - `manifest.json` 自身 SHA-256 = `47c630fe66e8fd6247014d2e59535ad57abe6e475619f6ff287a7b845a4bd2c1`，与 `metadata.json.manifest_sha256` 一致。
  - `git status --porcelain -uall` 478 行、staged 0，与候选 `git-status-all.txt` 一致。
- 基线：`E:/Codex存储/KEICurator-audits/M3-UI/baseline-20261112`（201 文件）；`diff-stat.txt` 记为 309 文件 +22059/−794。
- 测试时间与环境：2026-11-12 18:20–19:05（北京时间）。Windows；Node v24.21.0、npm 11.19.0、Python 3.12.10、PostgreSQL 18.6（回环 55432）、Edge 157.0.4341.42；DSH 插件 `dsh-browser-cdp` **1.7.5**。React Router 8.5.1 / Three.js 0.186.1 / GSAP 3.15.0 / shadcn CLI 4.23.0（按锁文件）。
- 环境隔离（重要）：测试开始前 5173 代理指向**业务 API 8000**（该库有 42 份真实业务数据）。我确认后停止该 dev 进程，改用 `frontend.ps1 dev -BackendPort 8012` 重启，使 5173 → 8012 → 空 `kei_curator_test`。**全程未对业务库执行写入或重置。**

## 执行记录

| 用例／套件 | 实际命令或操作 | 结果 | 证据 |
| --- | --- | --- | --- |
| 候选清单一致性 | 逐文件 SHA-256 对比 manifest | **pass 486/486** | `candidate-01/manifest.json` |
| manifest 自身哈希 | 对比 metadata | **pass**（`47c630fe…`） | `candidate-01/metadata.json` |
| 前端工程检查 | `./scripts/frontend.ps1 check` | **pass**：oxlint 56 文件 0 警告 0 错误、单元 **15/15**、tsc 通过、Vite 生产构建通过（退出码 0） | `logs/frontend-check.log` |
| 后端工程检查 | `./scripts/backend.ps1 check` | **pass**：Ruff/format/mypy + **128/128** pytest（退出码 0） | `logs/backend-check.log` |
| 浏览器全量回归 | `$env:KEI_E2E_ISOLATED='1'; ./scripts/frontend.ps1 browser` | **pass 16/16，49.6 秒**，0 failed 0 skipped | `logs/playwright-16.log` |
| DSH 浏览器：三尺寸响应 | `bcdp_*` 实测 1440/768/390 × {首页,/portal,/assets,/sources,/quality} | **pass**，12 组均无横向溢出、单一 main | `screenshots/home-*-verified.png`、`portal*-{1440,768,390}.png` |
| DSH：滚动渐变往返 | 滚动到 reading 区 +0.25/0.5/0.75/1.0 再回滚 | **pass**，进度 0→0.428→0.574→0.720→0.866，回滚 0.574→0.281 | `logs/browser-findings.md` |
| DSH：暂停/继续动态 | 点「暂停动态」再「继续动态」 | **pass**，`data-motion=paused↔active`，`aria-pressed` 同步 | 同上 |
| DSH：减少动态 | CDP 模拟 `prefers-reduced-motion: reduce` | **pass**，`data-progress=1.000`，38 字全 `--fill=100` | 同上 |
| DSH：WebGL 回退 | 注入 getContext 返回 null | **pass**，canvas=0，显示「本设备暂不显示 3D 效果」 | `screenshots/home-webgl-fallback.png` |
| DSH：首页示例隔离 | 拦截 fetch/XHR/storage/IDB 后点 7 tab + 4 按钮 + 全程滚动 | **pass**，四类副作用均为 **0**；服务端 0 写请求 | `logs/browser-api.log` |
| DSH：路由与建设态 | 逐一访问 8 条 /portal/* 路由 | **pass**，标题与规划标记正确 | `screenshots/portal*-*.png` |
| DSH：`/portal/quality` 真实数据 | 空库 → 导入文本 → 导入坏 CSV | **pass**，三卡 0/0/0 → 0/1/0 → **1/1/0**，隔离表出现真实行 | `screenshots/quality-with-*.png` |
| DSH：来源登记+批准 | 真实表单填写并勾选批准 | **pass**，`approved_for_use=true` 落库 | `logs/browser-api.log` |
| DSH：导入→发布→预览→下载 | 真实文件上传、发布、下载 | **pass**，81 B，SHA `0e67d7af…` 与源文件一致 | `downloads/notes.txt` |
| DSH：坏新版保留旧版 | 导入伪 PNG 到已发布资产 | **pass**，v2 隔离、当前可获取仍 v1，v1 下载 SHA 仍匹配 | `downloads/notes-v1-after-bad-v2.txt` |
| DSH：来源撤销门禁 | PATCH 撤销后下载/再发布 | **pass**，200→409、可交付消失、再发布 409 | `logs/browser-api.log` |
| DSH：预览 XSS 安全 | `<script>` 内容预览 | **pass**，作为文本渲染，DOM 内 0 个 script/img | 同上 |

- 计数单位与去重规则：后端按 pytest 用例；前端单元按 test；Playwright 按 test；DSH 浏览器按「场景」；服务端探针按「断言项」。四类分开统计，不混算。
- 计划总数：**176**
  - 后端 pytest 128
  - 前端单元 15
  - Playwright 16
  - DSH 浏览器场景 17（三尺寸 4 + 动效 4 + 隔离 1 + 路由 2 + 质量页 2 + 业务链路 4）
- pass：**176**
- fail：**0**
- blocked：**0**
- skipped：**0**
- not run：**0**（D 项除外：后端本轮未改，但仍执行了全量 128 项，非 not run）
- 核对：176 = 176 + 0 + 0 + 0 + 0。

## 我自己的测试方法失误（如实记录，不计入产品缺陷）

测试过程中我三次误判，均因测试手法而非产品问题，记录以免被误读：

1. **CDP 设备覆盖跨调用丢失**：`bcdp_script` 之间视口会被重置，导致出现「390 宽下 innerWidth=2562」，据此得出的「按钮越界（right=471/599/678/764）」「方向键键盘不可达」结论**全部作废**。修正：把「设视口 + 断言 + 截图」放进同一脚本，并在每次断言前校验 `innerWidth`。修正后实测 390 宽下 `scrollWidth==clientWidth==390`，7 个 tab 方向键全部可达且自动滚动（scrollLeft 0→295）。
2. **shadcn Checkbox 定位错误**：来源登记的批准框是 Field+Checkbox 组合，原生 `input` 为 `opacity:0; pointer-events:none`，真正可点的是 `[role=checkbox]` 的 BUTTON。我按原生 input 坐标点击（偏移 8 px）未命中，误判「勾选批准却存成 false」。改用 `[role=checkbox]` 真实坐标后，`approved_for_use=true` 正确落库。
3. **暂停按钮正则漏词**：筛选用了 `暂停|恢复|播放`，漏掉「继续」，误判「点击后按钮消失」。

## 测试后一致性

- 测试结束后再核 486 个候选文件：**实现文件 0 漂移**。本轮我只新增外部证据（`M3-UI/evidence/deepseek-acceptance/`）与两份报告，未修改工作区任何实现、测试或配置。

## 未覆盖范围

- 浏览器仅 Edge（Playwright `channel: msedge` 与 DSH ego-browser 均为 Edge）；Firefox/Safari **not run**。
- 未做真机低端设备帧率/内存/网络性能基准；`scene` chunk 573.53 kB 的 Vite 警告按交接单如实保留，未据此宣称性能达标。
- 未逐个执行 `/docs` 的 Try it out；M3.1 加工、M4～M7 能力不在本轮范围。
- DSH 插件的原始调用参数与返回已保留在会话与 `logs/` 中，但未导出为逐条 JSON 时间线。

## 结论

- 对 SPEC 六行验收矩阵：

| 验收行 | 结论 | 依据 |
| --- | --- | --- |
| 设计与响应 | **通过** | 1440/768/390 × 5 页面 12 组均无横向溢出、单一 main；键盘可达 |
| 动效与回退 | **通过** | 滚动渐变双向可逆、暂停/继续、减少动态静态可读、WebGL 回退 Canvas=0 且入口完好 |
| 路由与隔离 | **通过** | 9 条路由全部可达、前进后退与直接刷新正常；首页示例四类副作用为 0 |
| 真实业务回归 | **通过** | Playwright 16/16（含 10 组 lifecycle）；另以 DSH 手工复核导入→发布→下载→坏新版→撤销全链路 |
| 工程检查 | **通过** | 前端 15/15 + lint + tsc + 构建；后端 128/128（本轮后端未改，仍全量执行） |
| 独立验收 | **未满足（角色例外）** | 我参与开发，不能充当独立验收者；门禁仍需未参与者复核 |

- 「全量」含义：上述 176 个计数项。 **不等于** M3 全阶段完成——M3.1 加工与血缘尚未开始。
- 剩余风险：见 [DEEPSEEK_CODE_REVIEW.md](deepseek-code-review.md) 两轴的硬性问题（未使用组件与 `recharts` 依赖、删除 `styles.css` 后 3 个类名失去定义、WebGL 双回退实现路径不一致）。
- 报告与证据位置：`E:\Codex存储\KEICurator-audits\M3-UI\evidence\deepseek-acceptance\`，其 `manifest.json` 记录全部文件与 SHA-256。
- 下一角色：**GPT 最终复核**（额度恢复后），重点裁定角色例外、署名偏差、两轴硬性问题与文档计数不一致。
