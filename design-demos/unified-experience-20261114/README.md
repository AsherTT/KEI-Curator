# 首页与Portal统一设计：2026-11-14

本轮用户重新打开整体视觉，希望Apple式精修、拟态/液态玻璃、动态数据展示及相适配控件同时贯穿首页与Portal。此目录只含未获选的独立设计提案，不连接业务API，不替换生产前端，不改变M3.5候选或验收状态。

- [三方案比较页](index.html)：每套首页和Portal成对展示，进入完整可操作原型。
- [六候选缩略图](thumbs.html)：另外三张是构图备选，不冒称完整方案。
- [共同内容与交互范围](spec.md)、[方向与取舍](directions.md)、[逐轮打磨记录](polish-log.md)。
- [开源与技能核查](../../docs/research/unified-frontend-2026-11-14.md)：主源、许可、维护状态及TradeAgent Awwwards参考。

| 方向 | 主要区别 | 原型 |
|---|---|---|
| A 澄光工作室 | 冰银/蓝色版本节点，中央产品舞台进入玻璃侧栏工作台；偏安静的日常操作 | [首页](dir-a.html#home) / [Portal](dir-a.html#portal) |
| B 夜航观测台 | 深墨蓝/薄荷数据流，全景机制进入顶部导航和宽幅观测工作台；偏数据大屏 | [首页](dir-b.html#home) / [Portal](dir-b.html#portal) |
| C 棱镜资料空间 | 银白/淡紫资料切片，共用浮动Dock，Portal分栏查看资料、内容与核对依据；偏空间感 | [首页](dir-c.html#home) / [Portal](dir-c.html#portal) |

每套均有首页、Portal、资产库、质量核对视图；导航、搜索/类型筛选、详情、核对表单及减少动画/透明度用于演示相同控件语言。所有业务数字是固定合成示例，不表示真实平台规模、持续采集已上线或完成验收；不执行实际发布、下载或保存。

原型实际内联Apache ECharts 6.1.0官方固定脚本，源码及许可来源见`research/vendor-manifest.json`、`research/LICENSE`与`research/NOTICE`。shadcn、Magic UI等用于控件结构与动效研究；没有在原型中谎称安装正式React组件，也没有修改生产package/lock。CSS磨砂/边缘高光不是Apple原生完整折射。

截图在`previews/`，实际尺寸/页面溢出/错误/图表检查记录在`verification/`。指定GLM/DSH业务验收不属于本轮原型自检。

最终三方向×四视图×三尺寸的36组显示检查通过；交互A为11组、B为13组、C为14组，分别记录，不相加冒充业务测试。650个可确定实底的文本样本无失败，176个渐变/透景样本另列未知，不代表全面WCAG合规。机械检测的建议、误报和已修项见`verification/detect-resolution.json`，不是“工具全部通过”。生产前后端151文件逐项与M3.5候选一致。

实际成对方案图：[A](previews/board-a.png)、[B](previews/board-b.png)、[C](previews/board-c.png)。原始整页和手机截图也保留，可从完整HTML实际切换页面、操作控件。

回环预览入口为`http://127.0.0.1:8896/`，服务状态可变化；离线亦可打开HTML。三套未选择前不创建虚假的批准记录；后续依据用户选择确定生产视觉规范、迁移范围与验收增量。
