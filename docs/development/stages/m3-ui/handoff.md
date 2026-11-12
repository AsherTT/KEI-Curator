> 2026-11-12更新：本文保留candidate-01交接。初期GPT实现、Deepseek接续补全并冻结；测试性质为用户授权例外下的DS开发自测。GPT复核已产生修复，当前对象见[增量交接](incremental-handoff-02.md)和[逐项裁定](codex-review.md)。原DS报告及冻结清单保持不改，过时数字以下方更正及metadata为准。

# M3-UI 独立验收交接

2026-11-12。作者：Deepseek（接续开发与交接）；前期实现为GPT。**candidate-01最终于18:13:05冻结，最终工程检查与16组浏览器自检全部通过；状态为`awaiting_glm`，等待独立验收。** 本文不是GLM/Deepseek测试或审查报告，DS开发者测试已完成；GPT复核后的新补丁另交复测。

## 任务与范围

权威矩阵为[SPEC.md](spec.md)。用户已批准按shadcn/ui + Three.js + GSAP正式开发首页与Portal；M3-UI属于M3.0的独立前端交接节点，不表示M3加工能力完成。

本轮包含首页三维与滚动交互、固定模块示例、已批准Portal布局、总览及七模块路由，以及现有来源/许可、资产导入、版本、基础质量、预览、摘要校验、下载、发布和撤回的UI迁移。保留相对`/api`、同源代理及本机访问保护。

未实现的获取/调度、加工、知识、Curator及运行能力显示建设态；没有真实任务或Curator后端。首页合成示例不调用业务API或模型、不持久化。不能将可点击示例、建设态页面或固定截图验收为上述业务已完成；不将官方曲线冒充真实统计。本轮不包含M3.1加工、M4～M7、SSG、账号/token系统或部署。

设计依据为[首页第二轮提案](../../../../design-demos/home-motion-proposal/PROPOSAL.md)与[已批准KeiDashboard](../../../../design-demos/shadcn-official/src/KeiDashboard.tsx)。Standards读取根[AGENTS.md](../../../../AGENTS.md)、[角色规则](../../../collaboration/roles-and-workflow.md)、[中文提交规范](../../../collaboration/commit-convention.md)及适用的本地shadcn skill；当前发现的仓库规范入口为AGENTS.md，若候选新增CODING_STANDARDS.md或CONTRIBUTING.md也须纳入。双轴审查使用`.agents/skills/code-review/SKILL.md`，源码许可见[第三方声明](../../../../frontend/THIRD_PARTY_NOTICES.md)。

## 固定对象

| 项目 | 实际记录 |
|---|---|
| 工作区 | `E:/Codex存储/KEICurator` |
| 分支、HEAD | `main`，`f10f4d3f3293274c19f7bfb1807d1642e7ee157e`；本轮无新增commit |
| 工作区状态 | dirty，包含M2遗留未提交实现及M3-UI改动；不能用HEAD差异替代全部候选 |
| 开发前基线 | `E:/Codex存储/KEICurator-audits/M3-UI/baseline-20261112/files`；同级`manifest.json`登记201文件 |
| 验收候选 | `E:/Codex存储/KEICurator-audits/M3-UI/candidate-01/files`；**2026-11-12 18:13:05 最终冻结**（取代18:05首冻，原因：冻结后文档有更新） |
| 候选清单、文件数及SHA-256 | `candidate-01/manifest.json`，**486文件 / 33,451,154字节**；manifest自身的SHA-256记录在`candidate-01/metadata.json`的`manifest_sha256`字段（该文件在`files/`之外，避免文档改写造成哈希自引用） |
| 冻结时间、dirty逐文件记录 | 重新冻结于2026-11-12T18:13:05+08:00；`candidate-01/git-status.txt`（46条）与`git-status-all.txt`（478条，展开未跟踪） |
| 相对基线差异 | `candidate-01/diff.patch`与`diff-stat.txt`：**309文件变化，+22059/−794** |
| 上一版快照 | `candidate-01-preFrozen1805`保留备查；其与现候选的差别**仅文档与`frontend/README.md`，无实现代码变化** |
| 最终GPT证据归档 | `E:/Codex存储/KEICurator-audits/M3-UI/evidence/codex-final/manifest.json`，**47内容文件 / 3,260,366字节**（含manifest自身共48文件）；manifest SHA-256 记录在该目录 `manifest.json` 旁的同级记录中）；证据摘要以 `codex-final/manifest.json` 自身核算 |
| 实际独立验收者 | **未认领**。用户将在新会话中调度独立验收；本文件不自动启动其他模型 |

冻结后核对：486份候选文件与工作区逐文件SHA-256比对**drift=0**，未跟踪实现全部纳入。清理后`frontend.ps1 check`再次通过（lint 0警告、unit 15/15、生产构建成功），证明确实可重复构建。

冻结应纳入全部`frontend/`实现：源码、首页素材、组件、配置、依赖锁文件、API类型、测试和许可说明；同时纳入本Spec、交接及相关协作文档、开发计划和运行脚本。依赖目录、构建缓存、运行数据库与原件不当作源码候选；实际包含/排除文件以冻结清单为准，未跟踪实现不能遗漏。不得覆盖M2遗留或他人工作。

没有M3-UI新增提交，代码审查比较完整快照，不将空的`HEAD...HEAD`差异当作无改动：

```powershell
git diff --no-index -- "E:/Codex存储/KEICurator-audits/M3-UI/baseline-20261112/files" "E:/Codex存储/KEICurator-audits/M3-UI/candidate-01/files"
```

此命令在候选冻结后执行。退出码1表示存在差异，属于预期；退出码大于1才需排查命令/路径错误。审查前核对两边manifest及文件摘要，用冻结差异分别执行Standards和Spec两轴。不能只审已跟踪文件或只审当前HEAD；GitHub issue不是本任务的必需来源，本地Spec即明确需求来源。

## 环境与运行

- Windows / PowerShell 7，本机Node.js 24.21.0；React Router 8.5.1要求Node≥22.22.0。React + TypeScript + Vite，shadcn CLI 4.23.0 / new-york-v4 / Radix、Three.js 0.186.1、GSAP 3.15.0；准确依赖以候选锁文件为准，运行时本地加载，无CDN前提。
- GSAP使用Standard No Charge自定义许可，**不是MIT**；保留许可声明。Geist使用OFL-1.1。来源、版权和组件摘要分别见`frontend/THIRD_PARTY_NOTICES.md`与`frontend/COMPONENTS_PROVENANCE.json`。
- 当前日常页面`http://127.0.0.1:5173`已恢复代理业务API 8000，首页HTTP、API health与catalog均返回200；8012隔离测试API已停止。独立验收需另启8012并明确使用`-BackendPort 8012`，接手时先核对代理目标，不能对当前业务服务运行测试。
- 仅使用独立`kei_curator_test`，不得以业务库测试。测试启动入口会核对测试库名称，`-ResetTestDatabase`仅用于清理这个可丢弃测试库；不要重置业务库。浏览器链路与后端pytest串行，不共享运行中的测试库。
- 运行配置由既有脚本读取；不在报告粘贴连接串、密码或其他凭据。所有下载、原件、日志、缓存与证据保存在E盘。

按[前端运行说明](../../../../frontend/README.md)，从仓库根目录在各自终端执行：

```powershell
# 终端一：核对隔离环境后启动测试API
./scripts/browser-api.ps1 -ResetTestDatabase

# 终端二：5173必须明确代理到测试API 8012
./scripts/frontend.ps1 dev -BackendPort 8012

# 终端三：工程检查及浏览器链路
./scripts/frontend.ps1 check
$env:KEI_E2E_ISOLATED='1'
./scripts/frontend.ps1 browser
```

若端口已有服务，先核对其用途和目标，不自动结束不明进程。Playwright复用已有Edge；DSH实际浏览器操作使用`dsh-browser-cdp`，保留真实插件调用与浏览器证据，不用手写工具状态或模型名单冒充执行轨迹。

## 已执行的GPT自检与当前限制

以下为GPT本轮实际执行并留有原始日志的开发自检，不是跨模型验收：

| 检查 | 实际结果及适用边界 |
|---|---|
| 前端unit | **15/15通过**；日志`evidence/codex-final/logs/`，两次独立复跑结果一致 |
| lint、tsc、生产构建 | 通过：oxlint 56文件**0警告0错误**，`tsc --noEmit`与Vite生产构建成功；依赖按锁文件，未跳过类型检查 |
| 最终浏览器 | **16/16通过，49.1秒**（`logs/m3-ui-browser-round2b.log`）：既有9组真实业务+5组首页/动效/路由/模块导航+1组新增质量页；0 failed、0 skipped |
| 新增质量页 | `/portal/quality`由建设态占位改为真实基础质量页：三张统计卡读实时`/catalog/assets`状态计数、被隔离最新版本列表、打开资产详情质量页签、未接入加工检查单列。浏览器组16实证真实数据与空态隔离 |
| 窄屏表格 | 390宽下`AssetTable`在容器内横向滚动（client 356 / scroll 592），页面`documentElement.scrollWidth=390`无溢出；这是shadcn既定响应式行为，与既有Portal一致，非缺陷 |
| 视觉与语义 | 四卡及趋势区域匹配批准几何：1440宽首卡`x312/y80/262×204`，趋势区域`x312/y308/1096×392`；**12张**截图覆盖`/portal`、`/assets`、`/sources`、`/quality` × 1440/768/390，均无页面横向溢出、仅一个main |
| 首页增量 | 带hash首页刷新与Three三阶段渲染仍在最终套件中覆盖 |
| 构建体积提示 | 按需加载scene分块约573.53KB触发warning；如实保留，不当作首页首包或构建失败，也不据此宣称所有设备性能达标 |
| 后端 | 本轮后端**未改**：27个后端基线文件SHA-256全部一致；故后端pytest **not run**，不扩大范围。真实API链路已在浏览器9组中实际执行 |
| DSH `dsh-browser-cdp` | **not run**，留给实际独立验收者按角色文档执行 |

本轮开发处置记录（详见[SELF_CHECK](self-check.md)）：删除旧版遗留死代码`src/styles.css`与`src/components/Icon.tsx`（新版已改用`index.css`与lucide），并补记`.gitignore`的`/.impeccable/`。曾误删新版已登记的4个shadcn组件（chart/input-group/progress/select），已用官方CLI 4.23.0恢复并**逐字节还原`"use client"`指令与`package.json`版本号**，25/25个组件SHA-256与`COMPONENTS_PROVENANCE.json`完全一致；该事故及修复过程如实记录，不掩盖。

原始证据归档在`E:/Codex存储/KEICurator-audits/M3-UI/evidence/codex-final/`（47内容文件/3,260,366字节，manifest SHA-256 以该目录 `manifest.json` 自身核算）：`screenshots/`、`logs/`、`downloads/`（真实下载的CSV/文本/PNG/JPEG原件）。临时对象目录`.tmp/m3-ui-browser/objects/`不纳入候选，属隔离测试原件。没有原始证据支撑的项记`not run`；环境阻塞经尝试并确认后才记`blocked`。

## 独立验收任务与交付

candidate-01已冻结、自检证据齐备（见上）。**DS开发者测试已完成；GPT复核后的新补丁另交复测**；用户将在新会话中调度GLM或Deepseek中未参与本轮开发的一位。认领后按以下顺序执行：

1. 核对HEAD、dirty范围、基线/候选manifest及关键运行配置；与交接不符时先记录差异，不能继续把旧结果套到新文件。candidate-01的manifest SHA-256为`47c630fe66e8fd6247014d2e59535ad57abe6e475619f6ff287a7b845a4bd2c1`（486文件；`8fddac77…`属于已被取代的preFrozen快照）。本轮代码有变化，**不要在未核对当前候选的情况下复用17:00前的旧结果**。
2. 按[SPEC验收矩阵](spec.md#验收矩阵)执行全量真实业务：来源/许可→导入→质量→发布→浏览器实际下载并核对文件名、字节和SHA→坏新版保留旧版→撤回；包含许可撤销、幂等/响应丢失恢复、分页、UTF-8及同源门禁。既有9组不是仅看测试代码就算通过。
3. 用DSH `dsh-browser-cdp`核对1440/768/390首页与Portal、滚动渐变往返、三阶段/四步骤、七模块示例、暂停/减少动态/WebGL回退、弹窗/键盘/焦点、桌面和手机导航、前进/后退/直接刷新；确认首页示例无API/模型/持久化副作用，未实现模块如实建设态。**新增`/portal/quality`页也须实地核对**：统计卡读真实状态计数、被隔离列表可打开详情、加工检查明确为未接入。
4. 按本地code-review skill，对同一冻结差异（`candidate-01/diff.patch`）执行Standards / Spec两轴审查，分开报告要求与实现、证据和缺口；工具或环境缺失如实记录。GPT同模型子代理自检不算GLM/Deepseek独立验收。
5. 根据实际执行模型提交`GLM_TEST_REPORT.md`与`GLM_CODE_REVIEW.md`，或`DEEPSEEK_TEST_REPORT.md`与`DEEPSEEK_CODE_REVIEW.md`，放本目录；证据在E盘对应实际验收者目录。报告署名实际模型，附固定对象、过程、原始证据、未覆盖项及问题复现，不改写旧报告署名。

**环境提醒**：隔离测试须先`./scripts/browser-api.ps1 -ResetTestDatabase`起8012，再`./scripts/frontend.ps1 dev -BackendPort 8012`把5173代理指向8012，并设`KEI_E2E_ISOLATED=1`。当前5173代理8012、8000与8893仍在运行，接手时先核对用途，不结束不明进程。测试库必须为空的`kei_curator_test`；本轮新增的质量页测试写入数据库，位于lifecycle套件末位，重置顺序不能打乱。

GPT随后逐条核对报告、需求和证据，按需复现，记录采纳/驳回/待验证/延后理由；如需修复，更新候选并按影响复测。只有独立验收与GPT复核通过才继续M3.1加工与血缘。当前尚无独立验收通过或GPT最终复核结论，不启动下一阶段，不自动提交、推送、合并或部署。
