# 第三方设计参考图册来源

2026-11-11，北京时间。研究产物，展示外部页面与组件，不是新KEI界面或设计批准。入口[index.html](index.html)，本机预览`http://127.0.0.1:8893/tool-showcase-20261111/`。图片为实际浏览器访问后的1440×1000截图；未重现作者生成过程。

| 本地截图 | 实际页面 | 来源与边界 |
|---|---|---|
| [impeccable-minimal.png](images/impeccable-minimal.png) | [Stratum浅色页](https://impeccable.style/gallery/examples/12383c9fd1f15e94/index.html) | [官方Gallery归属说明](https://impeccable.style/gallery/view/12383c9fd1f15e94/)标为skill-on、GPT-6 Astra；这是发布者的过程声明，不是独立因果验证。 |
| [impeccable-neo.png](images/impeccable-neo.png) | [Neo Mirai完整网站](https://impeccable.style/neo-mirai/) | [官方制作过程](https://impeccable.style/cases/neo-mirai/)明确是虚构会议，先生成视觉稿与素材，再编码和浏览器打磨，不是一条提示自动完成的证明。 |
| [promax-dashboard.png](images/promax-dashboard.png) | [Northline改造后](https://ui-ux-pro-max-after.theroost.dev)、[改造前](https://skill-fixture-before.theroost.dev) | [上游README](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/6ae86f61f520d6ca229d2f40e070410638c908c5/README.md)收录的社区贡献，明确不是官方demo、benchmark或runtime test。 |
| [reactbits-glass.png](images/reactbits-glass.png) | [Glass Surface](https://reactbits.dev/components/glass-surface) | 官方交互组件示例；不是技能生成的完整应用。许可附加限制见[组件核查](../../docs/research/apple-visual-foundations-2026-11-11.md)。 |
| [reactbits-aurora.png](images/reactbits-aurora.png) | [Aurora](https://reactbits.dev/backgrounds/aurora) | 官方动态背景。首次DOM加载后截图尚未出现光带，随后等待渲染并移动指针重新截图，最终图已逐张查看并显示蓝紫绿渐变。初次HTTP200不能作为动效完成证据。 |
| [magicui-aurora.png](images/magicui-aurora.png) | [Aurora Text](https://magicui.design/docs/components/aurora-text) | 官方免费组件预览，区别于Pro付费模板。 |
| [impeccable-slipstream.png](images/impeccable-slipstream.png) | [Slipstream](https://impeccable.style/gallery/examples/b5850eeea1c2e703/index.html) | [Gallery出处](https://impeccable.style/gallery/view/b5850eeea1c2e703/)，折叠对照项；并非Apple风默认选择。 |
| [taste-margin.png](images/taste-margin.png) | [作者发布的Margin图片](https://www.tasteskill.dev/work/margin.webp) | 是作者成品截图的浏览器截图，未核实对应交互部署；不把它当作本轮新运行的Taste输出。Taste未安装，版本差异见[技能核查](../../docs/research/apple-design-skills-2026-11-11.md)。 |

`impeccable-stratum.png`为另一深色Stratum样例，留作研究但未进入主图册。`magicui-backlight.png`未显示实际视频内容，不能证明效果已加载，不用于展示推荐。

## 图册自身检查

[verification.json](verification.json)为GPT开发者自检，包含1440与375宽度、图片加载、无横向溢出、类别筛选、放大、Escape关闭及焦点返回。`preview-1440.png`和`preview-375.png`为图册自身截图。此检查不属于GLM/Deepseek验收，也不验证外部示例业务完整性。

本轮技能安装与运行核验见[安装记录](../../docs/archive/skill-installations/design-skills-install-check.md)。目前只是提供可比较参考，未批准任何新KEI布局。
