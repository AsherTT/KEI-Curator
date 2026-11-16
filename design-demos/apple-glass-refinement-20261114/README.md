# C 深化：Apple 式工作台与玻璃层级

2026-11-14。用户反馈上一版“portal和首页具体还能不能再接近apple风格、拟态玻璃一点？尤其是portal的排版布局还是太奇怪了”。本轮继续选定 C，保留非紫配色和首页渐进过程，重新整理工作台层级，不重开三个视觉方向。

[打开原型](index.html) · [与上一版对照](comparison.html) · [范围与取舍](spec.md) · [布局诊断和一手来源](research/layout-research.md) · [自检证据](verification/README.md)

本机静态预览：`http://127.0.0.1:8898/`；Portal 为 `http://127.0.0.1:8898/#portal`。HTML 已内联样式、脚本和固定 ECharts 源码，可独立打开。旧 8897 方案保留，不覆盖生产。

## 具体改变

- Portal 使用一个连贯应用窗口，官网导航只留在首页。窗口内合并标题、搜索、显示偏好与导入；保留完整模块侧栏。
- 四项统计改为轻量总览，趋势缩短；资料列表提前到首屏。旧稿的“大卡片 → 大图表 → 首屏看不到资产”不再沿用。
- 玻璃集中于侧栏、工具栏、分段控制和浮层。内容、表格、证据用稳定底面；以透光、边缘高光和层次表达材料，不把文字一起模糊。
- 首页使用银白环境、近黑标题、通透资料切片及浮动工具栏。已完成的三章正反滚动、类型切换和旧发布保留演示继续存在；手机和减少动效下自然流完整展示。
- 首页页头可直接切三色；Portal 通过工具栏“显示偏好”切换相同配色、动效和透明度。资料搜索、详情和核对沿用同一套交互。

## 来源和边界

根据 [Apple Materials](https://developer.apple.com/design/human-interface-guidelines/materials.md)、[Sidebars](https://developer.apple.com/design/human-interface-guidelines/sidebars.md)、[Toolbars](https://developer.apple.com/design/human-interface-guidelines/toolbars.md) 的材料分层与内容优先原则调整。Apple 式是设计参考，网页 CSS 是玻璃近似，不声称原生 Liquid Glass 或 Apple 授权。

先核对成熟活跃的 [shadcn/ui](https://github.com/shadcn-ui/ui) 与 [Magic UI](https://github.com/magicuidesign/magicui)。新发现的 [glasscn](https://github.com/kostyniuk/glasscn-components) 规模小、维护样本少，仅参考材质，不引入整库或宣称成熟。没有新安装工程依赖、复制付费模板或下载外站媒体。

[ECharts](https://github.com/apache/echarts) 是实际 SVG 图表引擎，固定源码、许可、摘要沿用上一轮，见 [vendor-manifest](research/vendor-manifest.json)、[LICENSE](research/LICENSE)、[NOTICE](research/NOTICE)。原型源片段在 `source/`，增量样式叠加上一轮基础；`index.html` 是完整独立交付物。

数字和六份资料均为固定合成示例。加工趋势与尚未接入的持续更新分开；来源登记不等于许可获准，新坏结果不能覆盖旧发布，硬失败不能人工放行。操作只影响当前页面，不连接真实 API、数据库或模型服务，不执行真实上传、发布或下载。

生产前后端和 M3.5 冻结对象保持；本轮是 GPT 原型自检，不代替 GLM/Deepseek 独立业务验收。没有提交或推送。
