# 事实、参考与素材

日期2026-11-10；本轮仅原型探索。

- 本机Huashu版本3.3.0，固定提交e8d1148a80d5a281d4247cffe320add3df017928。用户所问的两张图确实是技能内置 `assets/style-specimens/app/02-liquid-glass.jpg` 和 `10-native-polish.jpg`；前者是技能对Apple设计语言的样例演绎，后者参考第三方Things3，均非Apple官方模板。[固定风格库](https://github.com/alchaincyf/huashu-design/blob/v3.3.0/references/design-styles.md)。
- 用户明确当前自己使用、喜欢网页4与19、在两张Apple相关样例中更喜欢LiquidGlass；这是参考偏好，不是对新产品布局的批准。原话保留于spec.md与E盘本机偏好档案。
- LiquidGlass材质应服务上浮控制/导航，阅读和数据内容保持清晰，CSS近似不等于原生折射。[Apple Materials](https://developer.apple.com/design/human-interface-guidelines/materials)。

## 开源实现核查

按用户要求先查GitHub。关注度并未替代维护与适配判断，本轮未安装任何玻璃组件库。

| 项目 | 查询时状态 | 本轮裁定 |
|---|---|---|
| [rdev/liquid-glass-react](https://github.com/rdev/liquid-glass-react) | 6655 Star、MIT、16提交；[最近实际提交](https://github.com/rdev/liquid-glass-react/commit/ac48eab18d1f7f444ae30002d240cae29c863a21)为2025-06-13 | 可参考高光/折射演示；不符合本项目持续活跃成熟底座要求。官方提示Safari/Firefox折射受限、shader实验性，本轮不添加依赖。 |
| [shuding/liquid-glass](https://github.com/shuding/liquid-glass) | 1227 Star、MIT、5提交；[最近提交](https://github.com/shuding/liquid-glass/commit/a2d2e847f793430e3409a52927af815a23f4d372)为2026-03-26 | 局部shader示例，不当完整组件体系或生产底座。 |

## 真实参考已截图查看

- [rdev官方Web演示](https://liquid-glass.maxrovensky.com/)：实际看到有色场景背景上的玻璃用户卡、边缘折射与参数区，借鉴背景/材料层关系；其用户资料是对方演示，不搬进KEI产品。
- [Apple Music Web](https://music.apple.com/us/new)：实际看到内容焦点、缩略内容队列与底部悬浮控制；借内容主次与队列关系，不移植音乐功能、歌手、封面、Logo或事实数据。

原始截图在 `E:\Codex存储\KEICurator\.tmp\design\round2refs\glass-demo.png`、`apple-music.png`；来源和页面标题记在同目录sources.json。两张均已打开核实，不声称只看文字等于看过UI。

## 本产品素材边界

采用T0的数据即图像与程序化几何纹理：CSV切片、纯文本、合成纹理。存在生图工具不意味着为数据操作页加入无关图片。环境色由用户喜欢的LiquidGlass样张语境发展，样例标题和资料来自共同spec；无行业真实采集数据、客户、质量分、实时更新规模或外部数据集Logo。

KEI-Curator仅使用临时文字名称，无已批准品牌Logo；Apple仅在调研引用中出现，不放进产品界面。声明“设计样例”，明确全部业务按钮只演示。
