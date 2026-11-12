# M3-UI 开发者自检

> 2026-11-12 GPT复核更正：本页记录candidate-01的历史开发自检。初期首页与Portal由GPT实现；额度中断后，Deepseek接续补齐质量页、清理和冻结，并执行本页18:05收口测试。原统一署名“GPT”不准确；`codex-final`仅是历史目录名，不证明执行模型。后续修复与裁定见[GPT复核](codex-review.md)，原冻结文件保持不改。

日期：2026-11-12（DS接续收口）。执行角色：Deepseek（接续开发与自检）；前期实现为GPT。本记录不构成未参与开发者的独立验收。

## 对象与结果

本轮范围见[SPEC](spec.md)，交接对象见[HANDOFF](handoff.md)。已有M2业务、后端和API契约保持；新增首页、Portal、模块路由、shadcn呈现，以及本轮补齐的`/portal/quality`真实基础质量页。工作区为main，HEAD仍为`f10f4d3f3293274c19f7bfb1807d1642e7ee157e`，包含未提交和未跟踪实现，没有提交、push或部署。候选为`candidate-01`（486文件，最终冻结以metadata的18:13:05为准）。

| 检查 | 实际结果 |
|---|---|
| `scripts/frontend.ps1 check` | passed；oxlint 56文件0警告0错误、15单元测试、严格TypeScript和Vite生产构建通过。清理后再次复跑仍通过 |
| Edge / Playwright业务链路 | passed；原有9组全部实际重跑，来源许可、导入、幂等恢复、发布、文本/CSV/PNG/JPEG预览与真实附件、坏新版/旧可用版、撤回、分页、刷新、UTF-8及同源保护断言保留 |
| 新首页与Portal | passed；6组实际运行，三尺寸、七模块、浏览器前进/后退、路由刷新、手机导航关闭、滚动文字往返/暂停、四步骤、固定示例、预览弹窗/Esc/焦点、减少动态、WebGL回退和实际Three三阶段渲染 |
| **新增质量页** | passed；1组实际运行，验证三张统计卡读取真实状态计数、被隔离最新版本出现在列表、打开资产详情质量页签显示真实检查项、未接入加工检查单列，以及1440/768/390无页面横向溢出 |
| 最终浏览器合计 | **16组passed，0 failed，0 skipped，49.1秒**；10组lifecycle（含新增质量页）+6组home，不能与15单元测试混为同一套总数 |
| 视觉与语义检查 | passed；12次截图（`/portal`、`/assets`、`/sources`、`/quality` × 1440/768/390），无文档横向溢出、单一main；1440四卡(x312/590/868/1146,y80,262×204)，图表区域(x312,y308,1096×392)，与批准稿五个主矩形一致 |
| 窄屏表格可达性 | 390宽实测`table-container` client=356/scroll=592、可横向滚动，页面`scrollWidth=390`；属shadcn既定响应式行为，非缺陷 |
| 静态迁移复核 | API客户端相对基线无变化；幂等键、响应不确定、发布/撤回、实时许可、原件摘要校验与URL清理逻辑核对未发现新增回退 |
| 组件来源 | `COMPONENTS_PROVENANCE.json` 25/25 生成文件SHA-256逐一比对一致 |
| Git差异格式 | `git diff --check`通过；候选486文件与工作区逐文件SHA-256比对drift=0 |
| 后端全量pytest | 本轮 **not run**；27个后端基线文件SHA-256全部一致，后端未改，不为UI迁移盲目扩大测试 |
| DSH / dsh-browser-cdp | 本轮 **not run**；由实际GLM/Deepseek核实插件并执行，Codex Playwright不冒称指定插件测试 |

最终工程日志：`evidence/codex-final/logs/`；最终浏览器日志：`logs/m3-ui-browser-round2b.log`。完整截图、下载原件与SHA-256清单固定到`E:/Codex存储/KEICurator-audits/M3-UI/evidence/codex-final/`（47个内容文件，按该目录`manifest.json`逐项核算）。

## 本轮开发处置

### 1. 补齐`/portal/quality`（原为规格缺口）

SPEC要求该路由“可查看已有基础质量结果”，此前只渲染建设态占位页。新增`features/portal/QualityPage.tsx`并接入真实接口：三张统计卡分别读`/catalog/assets`的`quarantined`/`ready`/`published`状态总数；下方列出被隔离的最新版本（复用`AssetTable`），点击打开`AssetDetail`并定位到质量页签；PDF/OCR、XLSX、COCO/YOLO等未实现能力单列，不展示示例结果。导航同步去掉该项的“（规划）”标记。

### 2. 旧版遗留清理

- 删除`src/styles.css`（18.9KB，A方向旧样式）与`src/components/Icon.tsx`：新版已改用`index.css`与lucide，二者无任何引用。
- `.gitignore`补充`/.impeccable/`：该设计工具状态目录此前未被忽略，会污染untracked清单与冻结候选。
- 删除可再生成缓存与产物，仓库从1065.7MB降至660.5MB，且`frontend.ps1 check`复跑仍通过：20个`__pycache__`/`.pytest_cache`/`.ruff_cache`/`.mypy_cache`、`frontend/dist`、`frontend/tsconfig.tsbuildinfo`，以及两个设计原型目录下各约185MB的`node_modules`（`dist`是自包含构建产物，删除后8893原型页仍返回200）。
- 保留`.tmp/`下全部证据目录：经哈希比对，`.tmp/m2-browser`有28个文件未进入M2归档，属报告引用证据，不得删除。

### 3. 误删与修复（如实记录）

清理死代码时**误删了4个新版已登记的shadcn组件**（chart/input-group/progress/select），错误地把“当前无引用”当成“旧版遗留”。处置：用官方CLI 4.23.0重新安装，随后发现CLI版本与provenance记录有差异——`chart.tsx`/`input-group.tsx`各差14字节（`"use client"`指令）、`package.json`的`recharts`被改为`^3.8.0`。已逐字节还原该指令与版本号，最终25/25组件SHA-256与`COMPONENTS_PROVENANCE.json`完全一致，`mismatches=0`。该事故说明“无引用”不等于“可删除”，后续清理须先查provenance与`schema`登记。

### 4. 测试顺序修正

新增的质量页测试会写入测试库，最初放在`home.spec.ts`导致`lifecycle.spec.ts`首组“空库首屏”断言失败（1 failed / 8 did not run）。已将浏览器组的写库测试移至`lifecycle.spec.ts`末位（该文件`test.describe.configure({ mode: 'serial' })`，执行顺序即声明顺序），重置测试库后16/16通过。首轮失败日志保留在`.tmp/m3-ui-browser-round2.log`，不改写为通过证据。

## 已知边界

- Vite有一个超过500kB的构建提示：Three场景独立chunk约573.53kB（gzip146.43kB），已经动态加载、按可见性启用，Portal业务不加载该场景。未隐藏提示；没有进行低端真机帧率、内存或网络性能基准，不能据此声称已满足生产性能指标。
- 视觉矩形一致不代表逐像素相同；真实文案、数据、空态与示例页面有意区分。
- 所有自动业务测试只使用`kei_curator_test`及隔离原件目录。测试结束停在5173代理8012的隔离状态；日常使用需重新以`-BackendPort 8000`启动。
- 自动采集、加工/OCR、知识服务、Curator推理与Docker/K8s尚未实现，本轮不计入通过能力。首页均为明确标注的固定示例。
- 完整候选仍需未参与开发的GLM或Deepseek独立测试与双轴审查，GPT复核后再继续M3.1。本轮实际验收者尚未认领。
