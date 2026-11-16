# 首页与Portal统一视觉：开源方案与设计依据

2026-11-14。用户重新打开整体视觉设计，要求Apple式精修、拟态玻璃、动态数据展示和适配控件在首页与Portal同时关联。本轮交付独立原型与实际浏览器方案图，尚未批准生产替换。M3.5候选及独立验收门禁保持。

## 已核实的开源选择

查询时Star是动态快照；以下同时核对GitHub官方API、默认分支最新提交、许可与适配成本，不以`updated_at`代替代码维护。

| 项目 | 当次Star / 默认分支最新提交 | 本轮取舍 |
|---|---|---|
| [shadcn/ui](https://github.com/shadcn-ui/ui) | 128,106 / 2026-11-13 | MIT，延续现有Radix/React控件行为。统一主题和变体可改变外观，无需继续使用默认灰白主题。 |
| [Magic UI](https://github.com/magicuidesign/magicui) | 23,257 / 2026-11-13 | MIT，参考Dock、Animated Beam等少量有语义的动效，贯穿首页机制与工作台；不堆满粒子/光晕/跑马灯。 |
| [Recharts](https://github.com/recharts/recharts) | 27,710 / 2026-11-13 | MIT，正式React简单趋势图候选，和shadcn Chart适配度高；本轮不安装。 |
| [Apache ECharts](https://github.com/apache/echarts) | 67,715 / 2026-10-04 | Apache-2.0，成熟复杂图表引擎。本轮三个独立原型实际内联官方固定提交的6.1.0脚本，不改变生产依赖。 |
| [React Bits](https://github.com/DavidHDev/react-bits) | 51,879 / 2026-11-13 | 许可是MIT附Commons Clause，不能称无限制MIT开源。只研究视觉，不复制其受限组件；GlassSurface有复杂渲染与降级成本。 |
| [visx](https://github.com/airbnb/visx) | 21,107 / 2026-06-22 | MIT，适合低层定制，现阶段维护/适配成本高于需要，不选主栈。 |
| [Tremor](https://github.com/tremorlabs/tremor) | 3,700 / 2025-10-10 | Apache-2.0，近期默认代码活动不足，仅作信息布局参考，不能称持续火热维护。 |
| [liquid-glass-react](https://github.com/rdev/liquid-glass-react) | 6,686 / 2025-06-13 | MIT，但代码活动距今较久，有跨浏览器差异，不因玻璃效果和Star将其当正式基础。 |

[Aceternity Liquid Glass](https://ui.aceternity.com/components/liquid-glass)可参考导航材质与降级，但其公开部件和Pro许可要逐项区分；本次未查到能以官方归属和Star共同验证的同名完整源码仓库，不把个人镜像当官方。新玻璃仓库如[liqui-design](https://github.com/leefanv/liqui-design)和[OpenGlass UI](https://github.com/moekoelueker/open-glass-ui)近期有维护，但Star和成熟度不足，本轮不增加正式依赖。

## 实际使用的skills

已安装工具足够，无需为重设计批量安装新技能。Huashu主导六缩略候选、三个实际原型与截图打磨；Pro Max已实际检索Apple Native Experience、Liquid Glass及Glassmorphism；shadcn负责可迁移的控件结构；Impeccable只补充清晰度、响应与动效检查，不让多个技能随机给出互相冲突的主题。

维护核查的主源包括[Huashu](https://github.com/alchaincyf/huashu-design)、[Impeccable](https://github.com/pbakaus/impeccable)、[Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)、[官方shadcn skill](https://github.com/shadcn-ui/ui/tree/main/skills/shadcn)。新增候选[UI Skills](https://github.com/ibelick/ui-skills)的动效性能指南有用，但与本机能力重合；未安装或升级现有skill。本机版本与远端最新版本分别记录，不冒称已经升级。

## TradeAgent参考与设计网站

已读取TradeAgent原设计记录`E:/Codex存储/TradeAgent/docs/02_架构与契约/02.1_总架构与契约/品牌首页视觉架构与验收_20261015.md`，找到原先使用的[Awwwards Nominees](https://www.awwwards.com/websites/nominees/)与[Caeli Energie滚动产品展示](https://www.awwwards.com/inspiration/on-scroll-product-presentation-caeli-energie)。这是旧文档中确认的参考，不伪造本轮用户再次提供的精确URL。

评选站[Awwwards](https://www.awwwards.com/)与[CSS Design Awards](https://www.cssdesignawards.com/)可研究页面叙事；[Godly](https://godly.website/)当前转向[Recent](https://recent.design/info)，[SiteInspire](https://www.siteinspire.com/)提供风格筛选。[Land-book](https://land-book.com/)本次访问403，只保留入口，未冒称看到具体作品。**网站可公开浏览不表示设计、资产或代码开源**，提名也不等于获奖。借鉴构图、节奏与材质角色，不复制其媒体、品牌资产或付费模板。

Apple的[材质指南](https://developer.apple.com/design/human-interface-guidelines/materials)与[Liquid Glass介绍](https://developer.apple.com/documentation/technologyoverviews/liquid-glass)用于理解控制层与内容层。网页CSS模糊/高光不能冒称完整复刻Apple原生折射。真实工作台参考同时包含[Linear](https://linear.app/)的信息密度与[Raycast](https://www.raycast.com/)的操作层级，不能只参考营销首屏。

## 设计上的结论与边界

统一的是字阶、材质角色、语义状态色、控件形状与反馈、图表色板和动效语言。首页可以大幅展示来源→加工→核对→固定版本，Portal把同一视觉机制转为可操作列表/图表/核对面板。两者共享语言，不必同样密度。

玻璃主要服务导航、工具条、浮动控制及短暂浮层；密集表格和核对依据保留稳定底面。动画表达版本流动和视图关联，支持减少动画/透明度、后台暂停，不自动随机跳“实时”指标。所有原型数字明确为示例，不代表真实平台规模、性能或已上线采集。

完整方向、源码、截图及固定供应来源见[本轮原型](../../design-demos/unified-experience-20261114/README.md)。ECharts固定提交、许可证、NOTICE和脚本SHA保存在原型`research/vendor-manifest.json`；生产实现后续仍须按所选方向确认必要部件、最小打包范围与实际浏览器性能。
