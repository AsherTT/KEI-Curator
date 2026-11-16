# 右侧工作区：成熟开源产品与组件依据

核验日期：2026-11-14。执行者：GPT Codex 调研子代理；汇总记录列表与内容检查两组调研。
范围：保留已认可左导航，改进右侧列表、预览、问题与详情组织；不改变产品事实和阶段验收门禁。
本轮没有复制第三方实现，没有安装依赖，没有替换生产或旧原型；下载源码仅保存在 E 盘作研究证据。

## 判断与采用方向

“AI 味”是主观评价，Star 不能证明审美或适配。
本轮可核实的问题是大标题、重复指标和同权重卡片挤占内容，表格和详情缺少稳定阅读轴。
优先借真实数据产品的工作结构，再沿用已选颜色、玻璃导航与 shadcn 控件。
玻璃用于应用外框和浮层；表格、原文和字段正文保留稳定底色，保证长时间阅读。

| 场景 | 首选参考 | 可借结构 |
|---|---|---|
| 资产、来源、任务、发布记录 | Twenty + Label Studio | 小页头、单工具栏、连续表格、选择后查看详情 |
| 记录属性与获取信息 | Supabase Studio | 稳定标题、分段字段、独立正文和操作脚 |
| PDF/OCR、图像与 XLSX 检查 | CVAT Review | 原内容居中，右侧问题栏，选择问题定位原内容 |
| 原件与加工结果比对 | VS Code | 并列内容窗格，可收起问题/日志面板 |
| 文档内容与记录属性分离 | AFFiNE | 长内容进入详情，表格只保留可比较字段 |

以上用于一个统一工作区；不要求将普通资料产品做成 CRM、标注平台、文档编辑器或 IDE。

## 官方 GitHub 快照与许可

Star 为本次 API 瞬时值；时间为默认分支最新 commit 的 committer UTC 时间，不用 pushed_at 代替。

| 仓库 | Star | 默认分支 / 固定提交 | 提交时间 UTC | 许可核实与边界 |
|---|---:|---|---|---|
| [Twenty](https://github.com/twentyhq/twenty) | 60,901 | main / [1dd1c24](https://github.com/twentyhq/twenty/commit/1dd1c249ad213de6883be5296deb3bbba8420a22) | 2026-11-14 00:20:56 | 主体 AGPLv3，Enterprise 标头文件为商业许可；twenty-ui 单独 MIT |
| [Supabase](https://github.com/supabase/supabase) | 114,990 | master / [33c8ab1](https://github.com/supabase/supabase/commit/33c8ab1dbf6ab4e48b560e1e343d34fc1ee07094) | 2026-11-13 20:12:07 | Apache-2.0；所查 Studio 文件无另行限制标头及更近 LICENSE |
| [AFFiNE](https://github.com/toeverything/AFFiNE) | 74,516 | canary / [9c61550](https://github.com/toeverything/AFFiNE/commit/9c615502796516da5d0ff91bed1597b1476c7978) | 2026-11-12 10:41:30 | 按目录分配；本次 BlockSuite data-view 为 MIT，不能外推 backend/native |
| [Label Studio](https://github.com/HumanSignal/label-studio) | 28,687 | develop / [8831d8b](https://github.com/HumanSignal/label-studio/commit/8831d8b9eb507ebb3ce29ab0021e494bc1893a16) | 2026-11-14 01:55:30 | 根及 datamanager LICENSE 为 Apache-2.0，但该包 package.json 写 MIT，元数据冲突 |
| [CVAT](https://github.com/cvat-ai/cvat) | 17,135 | develop / [271806d](https://github.com/cvat-ai/cvat/commit/271806df2ec87462dbb9fcdb76323a83182c8ba0) | 2026-11-13 18:01:05 | 根 MIT；本次读取 Review/Issues 文件均有 MIT SPDX 标头 |
| [VS Code](https://github.com/microsoft/vscode) | 195,354 | main / [4347d45](https://github.com/microsoft/vscode/commit/4347d45a5a71e1d3c20a953ff727fbc3a4c6b2d1) | 2026-11-14 02:38:27 | GitHub 源码 MIT；微软发行包、品牌及第三方资产另核 |

许可原文：[Twenty](https://github.com/twentyhq/twenty/blob/1dd1c249ad213de6883be5296deb3bbba8420a22/LICENSE)、[twenty-ui](https://github.com/twentyhq/twenty/blob/1dd1c249ad213de6883be5296deb3bbba8420a22/packages/twenty-ui/LICENSE)、[Supabase](https://github.com/supabase/supabase/blob/33c8ab1dbf6ab4e48b560e1e343d34fc1ee07094/LICENSE)、[AFFiNE](https://github.com/toeverything/AFFiNE/blob/9c615502796516da5d0ff91bed1597b1476c7978/LICENSE)。
其他许可：[Label Studio datamanager](https://github.com/HumanSignal/label-studio/blob/8831d8b9eb507ebb3ce29ab0021e494bc1893a16/web/libs/datamanager/LICENSE)、[CVAT](https://github.com/cvat-ai/cvat/blob/271806df2ec87462dbb9fcdb76323a83182c8ba0/LICENSE)、[VS Code](https://github.com/microsoft/vscode/blob/4347d45a5a71e1d3c20a953ff727fbc3a4c6b2d1/LICENSE.txt)。
若将来实际复制 Apache/MIT 代码，须按具体文件和依赖保留适用的版权、许可及 NOTICE；本轮未发生代码复制。

## 列表与详情：具体源码依据

### Twenty：统一视图栏与字段阅读轴

已读取[官方产品页](https://twenty.com/)中的 Companies 表格内容及固定源码；没有把营销标题当作产品交互证据。
[ViewBar.tsx](https://github.com/twentyhq/twenty/blob/1dd1c249ad213de6883be5296deb3bbba8420a22/packages/twenty-front/src/modules/views/components/ViewBar.tsx)以 TopBar 的左、右、下三个槽放视图选择、筛选/排序/选项和生效条件。
KEI 映射：左侧“全部资料/数量”，右侧搜索与筛选，下面只在有条件时显示条件条。
[RecordTableStyleWrapper.tsx](https://github.com/twentyhq/twenty/blob/1dd1c249ad213de6883be5296deb3bbba8420a22/packages/twenty-front/src/modules/object-record/record-table/components/RecordTableStyleWrapper.tsx)按整列生成宽度变量，并将首列和选择列 sticky。
KEI 映射：名称宽、状态/版本窄、日期不换行；表头与所有行共用列定义，避免各行独立 flex。
[DESIGN.md](https://github.com/twentyhq/twenty/blob/1dd1c249ad213de6883be5296deb3bbba8420a22/DESIGN.md)规定正文密度、灰阶层级、同高头栏、右侧面板以及浮层与内容面的区分。
其侧栏默认400px、范围320–600px，常规控件32px、小工具按钮24px，可作比例依据；中文字号需要本地验证。
取舍：这些 record/view 文件位于 AGPL 主体，仅借布局与行为；twenty-ui 虽 MIT，也不必引入其整套主题和状态体系。

### Supabase Studio：上下文工具与稳定详情结构

[官方更新](https://supabase.com/blog/tabs-dashboard-updates)说明多表页签与预览模式；该文发布时间为2025-04-02，细节以本次固定源码为准。
[Header.tsx](https://github.com/supabase/supabase/blob/33c8ab1dbf6ab4e48b560e1e343d34fc1ee07094/apps/studio/components/grid/components/header/Header.tsx)平常显示筛选/排序，选中行后替换为行操作；窄屏调整工具排列。
KEI 映射：相同位置服务当前任务，避免顶部、表内和底部重复出现同类按钮；未有业务支持的批量动作不加。
[Footer.tsx](https://github.com/supabase/supabase/blob/33c8ab1dbf6ab4e48b560e1e343d34fc1ee07094/apps/studio/components/grid/components/footer/Footer.tsx)将分页与视图信息收在细底栏。
[RowEditor.tsx](https://github.com/supabase/supabase/blob/33c8ab1dbf6ab4e48b560e1e343d34fc1ee07094/apps/studio/components/interfaces/TableGridEditor/SidePanelEditor/RowEditor/RowEditor.tsx)分离标题、分段字段、长文本/JSON编辑和 ActionBar。
[InputField.tsx](https://github.com/supabase/supabase/blob/33c8ab1dbf6ab4e48b560e1e343d34fc1ee07094/apps/studio/components/interfaces/TableGridEditor/SidePanelEditor/RowEditor/InputField.tsx)统一字段名与类型的主次层级。
KEI 映射：基本信息、许可与获取、版本/加工分别成段，长哈希和URL进入详情；列表保持紧凑。
取舍：Apache-2.0允许符合条件的复用，但 Studio 深依赖其数据、权限和状态模型；优先用现有组件重建结构。

### Label Studio：列表与快速查看保持上下文

调研者实际查看了官方[列表图](https://github.com/HumanSignal/label-studio/blob/8831d8b9eb507ebb3ce29ab0021e494bc1893a16/docs/themes/v2/source/images/terms/os/project--data-manager-min.png)和[快速查看图](https://github.com/HumanSignal/label-studio/blob/8831d8b9eb507ebb3ce29ab0021e494bc1893a16/docs/themes/v2/source/images/terms/os/project--data-manager--quick-view-min.png)。
它们是文档存量界面图，不能冒称本次运行最新构建的截图；[使用文档](https://labelstud.io/guide/manage_data)用于核对行为。
[DataManager.jsx](https://github.com/HumanSignal/label-studio/blob/8831d8b9eb507ebb3ce29ab0021e494bc1893a16/web/libs/datamanager/src/components/DataManager/DataManager.jsx)与[Toolbar.jsx](https://github.com/HumanSignal/label-studio/blob/8831d8b9eb507ebb3ce29ab0021e494bc1893a16/web/libs/datamanager/src/components/DataManager/Toolbar/Toolbar.jsx)已实际读取。
可借：页签旁小计数、一条列表工具栏、连续行；快速查看保留列表，同时展开内容与当前对象详情。
取舍：组件连接 MobX、task/views store、SDK和拖拽逻辑，且包许可元数据冲突；本轮仅借布局。

### AFFiNE：内容与属性分开

[table-view-style.ts](https://github.com/toeverything/AFFiNE/blob/9c615502796516da5d0ff91bed1597b1476c7978/blocksuite/affine/data-view/src/view-presets/table/pc/table-view-style.ts)将表格横滚限制在内容区域，并使用 sticky 辅助列。
[block-renderer.ts](https://github.com/toeverything/AFFiNE/blob/9c615502796516da5d0ff91bed1597b1476c7978/blocksuite/affine/blocks/database/src/detail-panel/block-renderer.ts)为记录正文提供独立详情空间。
可借：文档内容是内容，许可/来源/状态是属性；长正文不挤入每个单元格，整页不随表格横滚。
取舍：[data-view 包](https://github.com/toeverything/AFFiNE/blob/9c615502796516da5d0ff91bed1597b1476c7978/blocksuite/affine/data-view/package.json)虽MIT，却依赖 Lit、signals、Yjs和BlockSuite工作区，不适合为视觉修订整包引入React项目。

## 内容检查与问题：具体源码依据

### CVAT：源内容占主体，问题可定位

调研者实际查看[官方 Review 图](https://github.com/cvat-ai/cvat/blob/271806df2ec87462dbb9fcdb76323a83182c8ba0/site/content/en/images/review_mode_screen.jpg)及[手工QA文档](https://docs.cvat.ai/docs/qa-analytics/manual-qa/)，确认内容主体、短工具栏与 Objects/Labels/Issues 侧栏结构。
该文档图像素较低，只用于确认分区，不能当作新版像素尺寸依据。
[review-workspace.tsx](https://github.com/cvat-ai/cvat/blob/271806df2ec87462dbb9fcdb76323a83182c8ba0/cvat-ui/src/components/annotation-page/review-workspace/review-workspace.tsx)明确组合审阅主内容与侧栏。
[issues-list.tsx](https://github.com/cvat-ai/cvat/blob/271806df2ec87462dbb9fcdb76323a83182c8ba0/cvat-ui/src/components/annotation-page/standard-workspace/objects-side-bar/issues-list.tsx)连接问题计数、上一/下一问题位置、问题与已解决项显隐。
[issues-aggregator.tsx](https://github.com/cvat-ai/cvat/blob/271806df2ec87462dbb9fcdb76323a83182c8ba0/cvat-ui/src/components/annotation-page/review/issues-aggregator.tsx)连接内容坐标、问题弹层、冲突高亮与解决/重开。
KEI 映射：视频帧改成页码、表/行/列和记录位置；点问题同步定位原内容，依据与操作随当前问题出现。
取舍：所查文件MIT，但依赖 Ant Design、Redux、CVAT Canvas/core/actions；只借布局联动，保持KEI数据模型。
边界：部分自动质检属于 Online/Enterprise，不能把营销页全部质量能力当作社区版已实现。

### VS Code：比对窗格与可收起辅助面板

调研者实际查看[官方界面图](https://code.visualstudio.com/assets/docs/editing/userinterface/hero.png)与[界面说明](https://code.visualstudio.com/docs/editing/getting-started/userinterface)，确认编辑区为主体、底部Panel为辅助。
[editorGroupView.ts](https://github.com/microsoft/vscode/blob/4347d45a5a71e1d3c20a953ff727fbc3a4c6b2d1/src/vs/workbench/browser/parts/editor/editorGroupView.ts)提供内容窗格组织依据。
[markersView.ts](https://github.com/microsoft/vscode/blob/4347d45a5a71e1d3c20a953ff727fbc3a4c6b2d1/src/vs/workbench/contrib/markers/browser/markersView.ts)提供问题过滤、数量和资源定位依据。
KEI 映射：原件/结果并列，日志/问题按需展开，轻状态放底部一行，避免同一状态多次画成卡片。
取舍：源码MIT但依赖内部Workbench服务、DOM、URI及生命周期；只借分区和交互，无需引入IDE框架。

## 本地 shadcn 适配核实

已读前端 package.json/锁文件、components.json、组件目录、AssetTable 和 Sheet 源码；没有安装或升级。
当前是 React19、Vite、Tailwind4、radix-ui，shadcn 为 new-york-v4 / neutral；继续沿用这套底座。

| 能力 | 当前事实 | 最小适配 |
|---|---|---|
| Table | 已有table.tsx，AssetTable正在使用 | 先统一整列宽度、对齐、行高和截断；普通表格可先满足布局 |
| TanStack Table | 未声明/锁定react-table；已有react-query不等于Table | 真实排序、列显隐、选择状态复杂时再引入；headless库不会自动改善排版 |
| Resizable | 无包装文件，无react-resizable-panels | 先用桌面约360–420px详情aside；确有拖拽需求再加 |
| Sheet | 已有，基于Radix Dialog，默认带模态遮罩 | 窄屏详情与独立操作使用；桌面常驻检查器用普通aside |
| ScrollArea | 无包装文件；radix-ui已导出，锁中已有底层包 | 简单场景用overflow-auto，必要时补薄包装 |
| Popover | 无包装文件；已安装radix-ui明确导出 | 筛选/列设置可补薄包装，不引入另一套UI库 |
| Tabs/Tooltip/Badge/Separator/Button/Input | 已有 | 复用现有语义、尺寸、键盘和焦点行为 |

现有 AssetTable 的文件名归名称下、许可归来源下，信息归属合理；先修边界和阅读轴，不必全部重写。
长名不应把行高无限撑大；状态短语保持业务语义，“隔离/撤回/未知/未评估”不能为视觉统一改成成功。
桌面检查器与列表独立滚动；窄屏使用Sheet并保留可访问标题、关闭与焦点返回。
表格只在自己的内容区域横滚；左导航、页头和整页不横向漂移。

## 落地约束与验证边界

### 组件层补查

2026-11-14读取官方仓库API：

- [TanStack Table](https://github.com/TanStack/table)：28,574★，MIT，最近push为2026-11-02，未归档。适合复杂筛选/排序的状态管理，本身没有成品视觉；本轮六条示例无需安装它。
- [react-resizable-panels](https://github.com/bvaughn/react-resizable-panels)：5,480★，MIT，最近push为2026-11-14，未归档。若正式实现确需拖动内容/问题栏宽度，可以单独评估；本轮固定检查器即可。
- [PDF.js](https://github.com/mozilla/pdf.js)：54,129★，Apache-2.0，最近push为2026-11-13，未归档。正式浏览PDF时的候选；本次HTML页示意不冒称已接入。
- [react-pdf-viewer](https://github.com/react-pdf-viewer/react-pdf-viewer)：2,599★，已归档、最近push停在2024-08-19，排除。Star不能替代维护状态判断。

这些日期是仓库push时间，与上文核实的默认分支提交时间分别记录。组件原始API摘要在项目`.tmp/right-workspace-research/component-metadata.json`；没有安装依赖或做运行兼容性承诺。

### 本轮范围

列表页：紧凑标题与主动作 → 单工具栏 → 主体表格 → 细底栏；选记录后右开详情，保留筛选与滚动。
检查页：顶部位置导航 → 源内容主区 → 稳定问题/属性栏；有原件/结果时按需并列。
总览：最近资产/任务与可执行待办为主，少量计数；不为美观增加新统计模块。
原型交互以已有合成数据和业务语义表达，正式开发仍需核对API、权限及阶段范围。
没有真实支持的批量操作、自动质检、多窗持久化或分页，不为凑视觉添加假能力。

证据源为两份原始报告：[记录产品研究](../../.tmp/right-workspace-record-research.md)、[检查工作区研究](../../.tmp/right-workspace-review-research.md)。
原始API、固定提交源码及官方图像位于 `E:/Codex存储/KEICurator/.tmp/right-workspace-research/`；未将大文件写入正式文档目录。
Twenty递归tree被API截断，已按固定commit单独获取所用文件，不能声称全库许可审计；其余五库tree未截断。
Label Studio/CVAT/VS Code依据官方存量图与当前源码，未运行平台；图像不能证明最新构建所有细节。
Twenty/Supabase/AFFiNE已读取官方页面/固定源码；内置浏览器访问Studio超时，未完成登录实操或像素截图评审。
本地组件适配属于设计与静态核实；没有把文档阅读计为业务测试或独立验收。
原型来源短表见[原型参考](../../design-demos/reference-workspace-20261114/references.md)，批准范围继续以当前设计简报与交接状态为准。
