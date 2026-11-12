# 官方 dashboard-01 原样与 KEI 内容适配

2026-11-12。用户已批准当前 KEI Portal 视觉布局定版并据此开发，模块范围也已确定。首页已制作同风格可运行稿，具体设计待评价；本目录仍是独立实现预览，尚未替换正式 `frontend/`。

用户指出上一版与喜欢的官方示例不同。核查结果：上一版确实使用了官方 skill 和 CLI，但只安装基础控件，整体 App/CSS 是自行组合的，而且采用 base-nova。安装了控件不等于忠实采用示例布局。旧 [shadcn-preview](../shadcn-preview/README.md) 已被用户否定，保留为历史。

## 直接查看

[打开首页](http://127.0.0.1:8893/shadcn-official/dist/?view=home)：平台介绍、已定 Portal 截图、七模块职责、数据链路与建设进度。进入 Portal 后，点击左上品牌可返回首页。

[打开本机对照页](http://127.0.0.1:8893/shadcn-fidelity/)，顶部切换：

- **官方原样**：本机安装运行的完整 `new-york-v4/dashboard-01`。Acme、营收、访客和文档均为官方示例。
- **KEI 适配**：保留同样的侧栏、四卡、通栏图表、工具栏和表格结构，替换 KEI 名称、模块、中文标签及六份合成资产。规划入口和未接通操作明确标示，图表只是组件演示。

服务仅提供 `design-demos`；不连接业务 API。可单独查看[官方版](http://127.0.0.1:8893/shadcn-official/dist/?view=official)和[KEI 版](http://127.0.0.1:8893/shadcn-official/dist/?view=kei)。

## 实际安装与边界

使用本机 `.agents/skills/shadcn/SKILL.md`，固定来源及 21 个 skill 文件的核验见[技能记录](../../docs/collaboration/skill-sources.md)。技能用于指导项目识别、查阅注册表和组合控件；实际代码由官方 CLI 安装：

```text
npx --yes shadcn@4.23.0 add https://ui.shadcn.com/r/styles/new-york-v4/dashboard-01.json --dry-run
npx --yes shadcn@4.23.0 view https://ui.shadcn.com/r/styles/new-york-v4/dashboard-01.json
npx --yes shadcn@4.23.0 add https://ui.shadcn.com/r/styles/new-york-v4/dashboard-01.json -y
```

`components.json` 使用 `new-york-v4`，CLI 识别为 Radix。完整区块安装生成 33 个源文件，原文件保持不变；路径和 SHA-256 记录在 [PROVENANCE.json](PROVENANCE.json)。`OriginalDashboard.tsx` 采用[官方页面](https://github.com/shadcn-ui/ui/blob/dd41d19e2f80ff6891951f7ced74c2c9a650b065/apps/v4/registry/new-york-v4/blocks/dashboard-01/page.tsx)的 JSX 布局，仅作 Vite 入口与导入适配。

KEI 内容复制到 `src/components/kei/`，复用原 UI 控件与样式类；不改原样版本。页面入口按 `?view=official` / `?view=kei` 切换。全局 CSS 只有 Tailwind、主题变量和本地 Geist 字体设置，没有另造页面布局。根入口增加 Toaster，承接官方表格已有的演示提示。

参考为[官方在线区块](https://ui.shadcn.com/view/new-york-v4/dashboard-01)。官方生成文件的安装记录与文件哈希分别保存；哈希证明安装后的文件未改动，不宣称能替代上游发布认证。源代码使用上游 MIT 许可，字体随依赖携带其许可。本机未提供官方示例头像图片，使用原有 CN 回退。

## 本轮自检

- 类型检查及生产构建通过；完整官方演示含表格、图表等依赖，仍有打包体积提示，不能直接视作正式前端的体积基线。
- 1440×1000 对照官网、官方本机版、KEI 版：四个卡片及通栏图表的五个矩形位置、尺寸完全一致；表格保留相同列结构。这是主要布局几何核对，不宣称整页像素完全一致。
- 1440 / 390 宽度实际浏览器验证通过：官方资料抽屉、桌面时间筛选或手机侧栏、版本切换、KEI 资料抽屉、行选择、显示列菜单、页面无横向溢出。没有脚本异常或业务 API 请求。
- 原始 33 个生成文件的 SHA-256 再核对全部一致。KEI 表格副本的 JSX 元素顺序及样式类保持原结构。

[对照数据](../shadcn-fidelity/screenshots/comparison.json)、[交互结果](../shadcn-fidelity/screenshots/verification.json)、[官方本机截图](../shadcn-fidelity/screenshots/official-local.png)、[KEI 截图](../shadcn-fidelity/screenshots/kei-local.png)。本轮为 GPT 原型自检，未进行 M3 业务验收或 GLM/Deepseek 独立验收；原样区块自带的业务示例并不代表 KEI 已实现对应能力。

## 首页实现与批准边界

用户最新原话与批准范围见[前端简报](../../docs/design/frontend-brief.md#最新决定2026-11-12)。本轮明确授权首页代码实现，覆盖此前图片优先的待答项；Portal 可按已定布局实施，首页评价不阻止已获批的 Portal 开发。

开工前复核[上游仓库](https://github.com/shadcn-ui/ui)：2026-11-12 读取时 127,916 Star，最近推送为 2026-11-11，MIT；继续复用既有安装。按 skill 实际运行 `info`、`docs button card badge separator`，读取返回的官方文档，并搜索官方注册表的 hero；搜索未提供本需求的整页首页模板，因此没有把搜索结果里的字体或小示例冒称首页区块。

[HomePage.tsx](src/HomePage.tsx) 是本项目组合实现，复用已安装的 Button、Badge、Card、Separator 及 Portal 的主题变量、字体、圆角和边框；不是官方现成首页，也没有新装主题包或额外修改控件源码。`public/portal-preview.png` 是本机已定版 Portal 的真实静态截图副本，标注合成样例，点击后打开交互版。后续正式页面交付时应随实际业务界面更新该截图。

首页与两个 Dashboard 按需加载；首页初始请求未包含 Dashboard 或表格/图表分块。1440、768、390 宽度自检通过：本地图片、七模块列表、无页面横向溢出、能力锚点、首页→Portal→首页、键盘跳转链接及无业务 API 请求。Portal 原有1440/390交互检查亦通过，33个生成源文件仍未修改。Portal 示例头像保持原有 CN 回退；这是已知缺失的示例图片，不算本轮首页资源成功。

[首页自检](previews/home-verification.json)、[首页首屏](previews/home-first-screen.png)、[桌面全页](previews/home-1440.png)、[手机全页](previews/home-390.png)。这些是 GPT 开发自检与视觉复核，不是 M3 大阶段独立验收。正式业务集成按已定阶段继续。

依赖、npm 缓存、浏览器临时文件和新增产物均位于 E 盘。
