# M3-UI 双轴代码审查（Deepseek）

> 依据本地 [code-review 技能](../../../../.agents/skills/code-review/SKILL.md)，对 `baseline-20261112/files` → `candidate-01/files` 的冻结差异做 Standards / Spec 两轴审查。**角色例外见[测试报告](deepseek-test-report.md)**：Deepseek 参与了本轮开发，故本审查为开发者自审 + 双轴结构化复核，**不是跨模型独立审查**。

## ⚠ 补记：本审查针对 candidate-01，21:08 后工作区已改动

本审查完成于 2026-11-12 19:00，对象为 `candidate-01`。当日 21:08–21:10 工作区再次被修改（12 项漂移，详见[测试报告补记](deepseek-test-report.md)），且**未生成新候选**。经我逐一复核，这些改动**正是针对本审查下列发现**，且实现方式与我建议一致：

| 本审查原发现 | 当前改动的落实 |
| --- | --- |
| Standards 硬性①：`chart/select/progress/input-group` 0 引用、`recharts` 被 `chart.tsx` 拖入 | **已修**：`recharts` 从 `package.json` 移除，4 个组件文件删除（`src/components/ui/` 下已不存在） |
| Standards 硬性②：`.text-preview/.csv-preview/.hash-value` 无 CSS 定义 | **已修**：保留类名作测试选择器，等价样式改用 Tailwind（`font-mono`/`whitespace-pre-wrap`/`overflow-auto`）补齐。实机确认 SHA-256 恢复等宽 |
| 生命周期缺口：缺 `forceContextLoss()`、初始化失败不摘监听 | **已修**：抽出 `releaseRenderer()` + `rendererReleased` 幂等守卫，初始化失败与卸载共用；`forceContextLoss()` 在 `isContextLost()` 为假时调用。并**新增 `scene-recovery.spec.ts` 2 组**覆盖分块失败与中途失败恢复 |
| Spec a①：隔离列表硬编码 8 条无翻页、筛选链接不带状态 | **已修**：列表加「显示前 N 份，共 M 份」；链接改 `?status=quarantined`，`AssetLibraryPage` 支持从 URL 读 status 并写回 |
| Spec a②：统计卡名实不符 | **已修**：改名「最新版本已隔离/待发布/已发布的资产」，加「份资产」单位与「按资产的最新版本状态计数」说明 |
| Spec c③：质量页点击不定位质量页签，且测试手动点页签掩盖 | **已修**：`AssetDetail` 加 `initialSection?: Section`，`QualityPage` 传 `'quality'`；测试改为断言 `aria-selected=true`，不再手动点击 |
| Spec c①：16 组构成算术不实 | **未修**（文档未更新；且测试实为 18 组，见测试报告） |
| Spec c②：证据字节数三处不一致 | **未修**（文档未更新） |
| Spec b①：候选混入 design-demos 与非源码物 | **未处理**（仍在工作区） |

**因此**：本审查对 candidate-01 有效，但**不覆盖当前工作区**。当前工作区仍缺候选 manifest，无法做逐文件哈希一致性证明，也未能确认 21:08 那批改动的作者与冻结时间——这需要 GPT 或用户确认。

我已在改动后重跑工程检查与浏览器套件：前端 check 通过（52 文件、15/15、构建成功）、Playwright **18/18 通过（53.7 秒）**，含新增的 2 组 `scene-recovery`。

## 范围与前置核验

- 审查角色／模型：Deepseek（用户授权例外）／`deepseek-v4.1-flash`；时间 2026-11-12 18:35–19:00。
- 固定点及来源：交接单指定的 candidate-01（无新增 commit）。
- baseSHA／merge-base／headSHA：同为 `f10f4d3f3293274c19f7bfb1807d1642e7ee157e`；三点 diff 为空，改用冻结快照比对。
- 基线／候选：`baseline-20261112/files`（201）→ `candidate-01/files`（486）。
- diff 证据：`candidate-01/diff.patch`（1,627,499 B）、`diff-stat.txt`（309 文件 +22059/−794）。**非空**。
- dirty：`git status -uall` 478 行、staged 0；审查期间 HEAD 未变。
- 执行方式：两个**独立并行子代理**分别执行两轴（`b0fa2b57…` Standards、`82323ad4…` Spec），各自只读冻结 `diff.patch` 并输出独立结论；由我汇总、复核关键项并补做实测。这次两轴确实是并行独立产出，未重演 candidate-03 的中断失误。

## Standards

状态：完成。**硬性 2 条、判断项 10 条**。`components/ui/*` 25 个生成组件仅核 provenance：**25/25 SHA-256 与 `COMPONENTS_PROVENANCE.json` 完全一致，无手改**。

| 严重性 | 类型 | 文件与行号 | 标准出处 | 发现与影响 |
| --- | --- | --- | --- | --- |
| 低 | **明确违规** | `frontend/src/components/ui/chart.tsx`(373 行)、`select.tsx`、`progress.tsx`、`input-group.tsx`；`frontend/package.json:27` | `AGENTS.md`「使用最小、直接的实现，只添加当前需求所需能力」 | 四个组件全仓 **0 import**；`chart.tsx` 唯一作用是引入 `recharts 3.8.0`，而 `frontend/README.md` 明说不使用官方示例曲线。**我已独立核实**：4 个组件引用数均为 0，`package.json` 含 `recharts`。建议 `chart.tsx` + `recharts` 退出，其余说明保留理由或移除。 |
| 低 | **明确违规** | `frontend/src/features/catalog/AssetDetail.tsx:80,81,190` | 同上 | 仍使用 `.text-preview`/`.csv-preview`/`.hash-value`，但 `styles.css` 已删除（242 行），`index.css` 与 `home.css` 均**无该三个类的定义**。**我独立核实并实机验证**：三者在 CSS 中定义数为 0；在真实浏览器中 `.hash-value` 元素存在但**没有任何匹配的 CSS 规则**（遍历 `document.styleSheets` 确认），字体回退成 `"Geist Variable", "Microsoft YaHei"` 普通正文字体而非等宽，SHA-256 长串靠通用 `word-break: break-all` 换行。功能不受影响，但失去等宽可读性与原设计意图。建议改 `data-testid` 或补回等价样式。 |
| 中 | possible Duplicated Code | `frontend/src/features/home/scene.ts:256-274` vs `frontend/src/features/home/DataScene.tsx:63-67` | 同一逻辑形状两处实现 | **两套** WebGL 回退：前者 DOM 注入（「本设备暂不显示 3D 效果」），后者 React 渲染（「当前环境暂不显示三维模型」）。**我实测澄清**：二者是**不同故障模式**——`scene.ts` 处理 WebGL 不可用（实测命中，`fallbackEl:false` 说明走的是这套且注入进 `[data-testid=home-scene]` 内，断言可匹配）；`DataScene.tsx` 只在 `import('./scene')` **分块加载失败**时触发。因此不是重复渲染，但 `home.spec.ts:127` 的正则 `/3D\|图形\|示意\|WebGL/` **只覆盖前者**——若 chunk 加载失败，React 回退文案不含这四词之一，该断言会失败。属真实测试脆弱点+可统一的两套文案。 |
| 中 | possible Duplicated Code | `features/portal/OverviewPage.tsx:32-39`、`QualityPage.tsx:32-43`、`features/portal/AssetLibraryPage.tsx:82-86` | 同形结构三处 | 统计卡 + 错误重试 + 选中详情三页同形，可抽 `StatCards`/`ErrorRetry`。判断项，成本中等。 |
| 中 | 生命周期缺口 | `features/home/scene.ts:546-563`、`:499-515` + `:516-524` | 资源管理正确性 | `dispose()` 已含 stopFrame、两个 observer disconnect、5 个监听移除、releaseScene（几何/材质/贴图/阴影图）、`renderer.dispose()`、移 canvas、移除回退。仍缺：(a) 未 `forceContextLoss()`，反复进出首页会累积 WebGL 上下文；(b) `:499-515` 若中途抛错，`catch` 不摘已挂监听与 observer，且实例未返回，**无人能 dispose**。这是本轮最值得修的真问题。 |
| 低 | possible Middle Man | `features/portal/index.ts` | 只做转发 | 无消费者（`App.tsx` 直接按文件懒加载）。 |
| 低 | possible Duplicated Code | `hooks/use-mobile.ts` vs `features/home/useMediaQuery.ts` | 两套 media 钩子 | 可合并为一个。 |
| 低 | possible Primitive Obsession | `features/home/scene.ts:77,79,80` + `:57-85` | 0/1/2 + 三组平行数组 + if 链 | 宜 `Record<kind, {label, excerpt, draw}>`。 |
| 低 | possible Shotgun Surgery | `features/home/HomePage.tsx:16-20` vs `scene.ts:12` | 三阶段文案两份 | 改一处需同步另一处。 |
| 低 | 死代码 | `features/portal/QualityPage.tsx:27-29`（`card.icon` 从不渲染，AlertTriangle/ShieldQuestion 白导入）、`FlowSteps.tsx:8`（`FLOW_STEPS` 无外部引用） | — | 清理即可。 |
| 低 | 命名/惯例 | `index.css:95-104`（`.dark` 只覆盖 4 个 sidebar 变量且无启用路径）；`scene.ts:9-11,51,224,375,425`、`useHomeMotion.ts:97`、`HomePage.tsx:50`（10 处英文注释） | 仓库中文文档惯例 | 低优先。 |

**特别核查点结论（10 项，均通过或已在上表说明）**：
1. Three.js 生命周期：主体通过，两缺口见上。
2. GSAP/ScrollTrigger 清理：**通过**。`useHomeMotion.ts:90-95` 含 `cancelAnimationFrame`/`resize.disconnect()`/`context.revert()`；`media.revert()` 随 context 回收；`:33`、`:89` 有 `cancelled` 守卫。
3. React 正确性：**通过**。`useMediaQuery.ts` 用 `useSyncExternalStore`，快照为布尔原语；无 render 副作用；依赖数组完整，回调由 `HomePage.tsx:35-40` 的 `useCallback` 固定（我也独立核实了这两处）。
4. `paint()` 稳定性：**通过**。`paint` 在 effect 内定义，不随渲染重建；`phase` 取整后 setState，React 跳过同值渲染。
5. `prefers-reduced-motion` 一致性：**通过**。`HomePage.tsx:31` 与 `scene.ts:298` 同为 `(prefers-reduced-motion: reduce)`；`useHomeMotion.ts:27` 在早退前已 `paint(1)`。
6. 删除文件残留：**通过**。全 frontend grep 无 `styles.css`/`components/Icon` 残留（我独立核实）。
7. `index.css` 残留旧样式：**通过**（仅 `.dark` 半套，见上）。
8. 命令式 DOM 越界：**通过**。`scene.ts` 只写自有容器；`DataScene.tsx:61` 容器无 React 子节点。
9. `QualityPage` 三查询：**判断项（可接受）**。三个 `useQuery` 互异，`limit:1`/`limit:8` 仅为取 `total`，多 2 次轻请求；当前无统计端点，暂无更省做法；隔离列表与卡片 total 同源。
10. 测试时序：**判断项（有 flaky 风险）**。`home.spec.ts:49,57` 用固定 `waitForTimeout(800/650)` 等 `scrub:0.35` 收敛；`:46` 的 `/\d/` 恒真；`:127` 断言偏弱。其余使用 `expect`/`expect.poll` 且检查 `apiRequests` 为空。

## Spec

状态：完成。**a=2 / b=2 / c=4**。

### (a) 缺失或部分实现

| 严重性 | Spec 原句 | 文件与行号 | 发现 |
| --- | --- | --- | --- |
| 低 | SPEC:24「按 `quarantined`/`ready`/`published` 统计最新版本、列出被隔离版本并可打开详情」 | `QualityPage.tsx:16`、`:45` | 隔离列表写死 `limit:8, offset:0` 且**无翻页**；「在资产库中筛选」链接为 `to="/portal/assets"`，而 `AssetLibraryPage.tsx:35-41` 只识别 `?import=1`，不预选 `status=quarantined`。影响：隔离超过 8 条时无法在本页看全，点「筛选」也不带状态。 |
| 低 | SPEC:24 同上 | `QualityPage.tsx:27-29`；`backend/src/kei/modules/catalog.py:148-176` | 统计卡读 `/catalog/assets?status=` 的 `total`，后端按**资产最新版本状态**计数，故「已发布版本」实为「最新版本已发布的资产数」。卡片未标注单位，名实略有偏差（非错误计数）。 |

### (b) 未被要求却做了

| 严重性 | 发现 |
| --- | --- |
| 中 | **候选混入设计原型与非源码物**：`diff-stat.txt` 310 条中 120 条属 `design-demos/*`、134 个二进制（含整套 `shadcn-preview` 应用与 4402 行 `package-lock.json`、多轮全量截图），并含 `.huashu-design/experience.md`、`ledger.jsonl`——**已被 `.gitignore` 排除却仍纳入冻结候选**，与 SELF_CHECK 为 `.impeccable` 补忽略的处置自相矛盾。影响：候选 486 文件里近半数与产品无关，增加复核噪音，也可能被误当作交付物。 |
| 低 | **未使用组件与依赖**：`recharts 3.8.0`、`chart.tsx`、`input-group.tsx`、`progress.tsx`、`select.tsx` 全仓 0 引用（`label.tsx` 有 1 处，不在此列）；`OverviewPage.tsx:40-42` 反而用空态。 |

**越界核查（判合规）**：后端 27 个文件 SHA-256 与基线 0 差异；无 Next/SSG/第二套动效库/账号系统；未把 M3.1、M4～M7 能力写成已实现。

### (c) 与 Spec 冲突或明显错误

| 严重性 | 发现与依据 |
| --- | --- |
| 中 | **完成度自述算术不实**：SPEC:51 与 SELF_CHECK:15 称「16 组＝9 业务 + 5 首页 + 1 质量页」= 15。**我独立核实**：`lifecycle.spec.ts` **10** 个 test、`home.spec.ts` **6** 个，合计 16。总数对、构成错，说明自检未按实际套件核对。 |
| 中 | **证据字节数三处互不一致**：HANDOFF:28 记「46 文件/3,263,198 字节」，HANDOFF:87 记「3,188,430」，manifest 记 47 项/3,260,366。**我独立核实**：`codex-final` 实为 **47 个内容文件 / 3,260,366 字节**（含 `manifest.json` 共 48 / 3,268,878）。三处都与实测不符。 |
| 中 | **质量页点击不定位到质量页签**：`QualityPage.tsx:45` 文案「打开资产查看具体未通过的检查项」，但 `AssetDetail.tsx:148` 签名仅 `{item, onClose}`、`:154` `section` 硬编码 `'preview'`，三个调用点均无法指定初始页签。**Q1 专项裁决**：SPEC:24 只要求「可打开详情」，已满足，故**不是 SPEC 缺陷**；但 HANDOFF:77 与 SELF_CHECK:77 写「打开资产详情质量页签」超出 SPEC 且未实现，属**交接声明不实**。且 `lifecycle.spec.ts:402` **手动点击「质量」页签**，恰好掩盖了这一点。低成本修复：加 `initialSection?: Section`，QualityPage 传 `'quality'`。 |
| 低 | **导航去掉「加工与质量（规划）」** 与批准稿 `design-demos/shadcn-official/src/components/kei/app-sidebar.tsx:57` 不一致；靠页内 `QualityPage.tsx:48` 明示「尚未接入的加工检查」兜底，未造成误导。 |

### 专项裁决（交接单要求逐项判断的 6 处）

| 问题 | 裁决 |
| --- | --- |
| Q1 质量页点击是否该定位质量页签 | **不是 SPEC 缺陷，是 HANDOFF/SELF_CHECK 声明不实**。SPEC:24 只要求「可打开详情」，已满足；HANDOFF:77 超出 SPEC 且未实现。建议加 `initialSection` 或改交接措辞。 |
| Q2 `AssetDetail`/`DialogShell` 迁到 shadcn Dialog 后焦点规则 | **满足 SPEC:38**。Radix 焦点陷阱；`aria-labelledby` 由 DialogTitle 自动接线；`onCloseAutoFocus` 回焦 opener；`busy` 阻断 Esc/外点，等价基线 `onCancel`。我另实测：Esc 关闭后焦点回到触发按钮。 |
| Q3 `lifecycle.spec.ts` 56 行改动是否削弱断言 | **未削弱**。删 13 行仅为适配新布局（`goto('/')`→`/portal/assets`、`button`→`tab`/`radio`、evidence 目录改名），`expect` 由 95 增至 106，真实下载与 SHA 断言（`:68/:73/:167`）保留。 |
| Q4 `serve_api.py` 2 行改动 | **保护未变**。仅改 `storage_root` 为 `.tmp/m3-ui-browser/objects`；测试库名校验 `kei_curator_test` 未动。 |
| Q5 建设态模块是否如实 | **合格**。`PlannedModulePage.tsx:8-13,20` 明示「正在规划/当前没有接入相应业务服务」；`PortalLayout.tsx:43,49` 四处「（规划）」；与 `FEATURE_MAP.md:14-19` 一致。 |
| Q6 首页固定示例 | **合格**。`ModuleExplorer.tsx:15-22,121-141`、`FlowSteps.tsx:28-46` 全为常量；`features/home` 全目录 `fetch`/`localStorage`/`IndexedDB` **0 命中**；多处明示合成示例。我另实测交互后四类副作用均为 0。 |

## 分轴结论与交接

- Standards：**硬性 2 条（均低）、判断项 10 条**。最严重为「WebGL 回退两套实现不一致 + 初始化失败路径泄漏监听/observer」。限制：子代理为静态阅读未运行测试；但我对 25 个 UI 组件哈希、未使用组件引用数、缺失 CSS 类、GSAP/Three 清理项做了独立复核。
- Spec：**a=2 / b=2 / c=4**。最严重为「质量页不定位页签却由交接声明为已实现，且被测试手动点页签掩盖」。限制：未运行后端/前端套件（我在测试报告中另行执行并通过）。
- 测试证据引用：[DEEPSEEK_TEST_REPORT.md](deepseek-test-report.md)，176 项全部 pass。
- 需修复项／复审固定范围：
  - **建议修（低风险高收益）**：① 移除 `chart.tsx`/`recharts` 与其余 3 个未使用组件或说明理由；② 修 `.text-preview/.csv-preview/.hash-value` 定义缺失；③ `scene.ts` dispose 补 `forceContextLoss()` 与初始化失败时的监听清理；④ 统一两套 WebGL 回退文案或让测试同时覆盖；⑤ 更正 SPEC/SELF_CHECK 的 16 组构成与证据字节数；⑥ 质量页加 `initialSection` 或改交接措辞。
  - 下一角色：**GPT 最终复核**。复审固定范围：`features/home/scene.ts`、`features/portal/QualityPage.tsx`、`components/ui/` 依赖集、三份 M3-UI 文档的计数。其余 486 文件已核未变，可复用本次结论。
