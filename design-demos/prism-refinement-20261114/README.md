# 棱镜资料空间 · C 修订

2026-11-14。按用户选定的 C 方向继续精修，三套非紫色共用同一布局。新方案为独立可操作原型，生产前后端与 M3.5 候选保持原样。

- [打开原型](index.html)：页头切换冰川蓝、松石青、银墨灰；首页向下滚动体验，再进入 Portal。
- [三色成对对照](comparison.html)：各配色的首页与工作台截图。
- [本轮范围](spec.md)、[用户选择](direction-approved.md)、[配色与计算](research/palette-notes.md)、[生产布局核查](research/portal-layout.md)。

本机预览地址为 `http://127.0.0.1:8897/`，只提供静态文件。`index.html` 为内联脚本/样式的单文件，可独立用浏览器打开。`source/` 保留可编辑片段；`verification/` 保留实际自检记录，不代表 GLM/DS 独立验收。

首页与 Portal 采用同一控制层和颜色。Portal 保留现有侧栏、四统计卡、宽数据区和资产目录；不再把三栏资料阅览器作为总览。表格与核对依据使用稳定的内容底，玻璃用于导航和浮层。

所有数字与六份代表资料均为合成示例。搜索、类型筛选、详情、质量选择、范围核对与显示偏好可操作，只影响当前页面；规划模块明确说明范围。人工记录不执行真实发布。连续获取仍在规划中。

本轮沿用 [Huashu](https://github.com/alchaincyf/huashu-design) 的已选方向迭代和实际截图流程、[UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) 的定向查询与对比度检查，并参考生产 [shadcn/ui](https://github.com/shadcn-ui/ui) 的模块结构。[Magic UI](https://github.com/magicuidesign/magicui) 作为主次动效克制参考，没有整库安装或宣称复制其组件。[Apache ECharts](https://github.com/apache/echarts) 是实际图表引擎，固定来源和许可见 [vendor-manifest](research/vendor-manifest.json)、[LICENSE](research/LICENSE)、[NOTICE](research/NOTICE)。

滚动机制使用原生 sticky 与有界进度计算；参考 [GSAP ScrollTrigger 官方文档](https://gsap.com/docs/v3/Plugins/ScrollTrigger/)、[Motion scroll 官方文档](https://motion.dev/docs/scroll)及 TradeAgent 已留存的 [Caeli Energie 滚动演示](https://www.awwwards.com/inspiration/on-scroll-product-presentation-caeli-energie) 的阶段衔接思路，未安装 GSAP/Motion 或复制评选站页面代码。评选站是视觉来源，不等于开源代码或本产品的获奖背书。
