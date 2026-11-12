# 前端重设计补救调研：流程与审美技能

核查日期：2026-11-12。只读研究，不安装依赖、不修改产品代码、不生成新效果图。用户已质疑本轮图片的审美与选择页可访问性；历史方向图不据此视作最终批准。

## 判断

没有证据支持“再换一个高 Star 技能就能保证消除 AI 味”。本轮核查的三个项目分别提供流程、规则目录和设计指导，均不是经过独立验证的审美生成器。应优先让用户看真实成品页面并选定具体布局、排版、材质锚点，再用最少技能约束实现和截图复核。以下为研究判断，不是用户已批准的设计。

## 三个主候选

| 项目 | GitHub 当前事实 | 实际角色 | 本次建议 |
| --- | --- | --- | --- |
| [buildermethods/design-os](https://github.com/buildermethods/design-os) | 1,879 Star，MIT，未归档 | 产品规划、设计系统、应用外壳、模块设计与导出 | 流程可借鉴；不宣传为热门且频繁维护的新底座 |
| [ibelick/ui-skills](https://github.com/ibelick/ui-skills) | 10,963 Star，MIT，未归档 | 技能目录、路由器及部分本地 UI 规则 | 适合按问题选小技能，不整套叠加 |
| [anthropics/skills 的 frontend-design](https://github.com/anthropics/skills/tree/2c5958ecac7cee2b583967a2c4981d0f4a75c579/skills/frontend-design) | 整个仓库 192,913 Star；该技能 Apache-2.0 | 设计计划、审美指导与自我批评 | 本机已有同内容版本，无需重复安装 |

Star 来自各项目 GitHub 仓库 API，不能解释成单技能使用量或输出质量：[Design OS API](https://api.github.com/repos/buildermethods/design-os)、[UI Skills API](https://api.github.com/repos/ibelick/ui-skills)、[Anthropic API](https://api.github.com/repos/anthropics/skills)。许可核对了实际文件：[Design OS](https://github.com/buildermethods/design-os/blob/2f14c4611f06e0d866b1fba02f1bfb27d3ef1ef1/LICENSE)、[UI Skills](https://github.com/ibelick/ui-skills/blob/f511eae41c996e3953fbeabf95d38e4077d40711/LICENSE)、[frontend-design](https://github.com/anthropics/skills/blob/2c5958ecac7cee2b583967a2c4981d0f4a75c579/skills/frontend-design/LICENSE.txt)。Anthropic 仓库 API 未给统一许可证，不能据此忽略技能目录内的 Apache 文件。

## 1. Design OS：真正的分步流程，但不是审美升级保证

固定核查提交 `2f14c4611f06e0d866b1fba02f1bfb27d3ef1ef1`。10月7日最近提交为云会话配置，8月为 Agent 文件约定与大小写修正；最近核实的产品运行源码改动为5月5日 `3fc5cb374129fea6c5178f142dc21578d6be5613`，修复 slugify 对重音字母和撇号的处理。不能把更新时间或配置提交当作设计能力持续升级。[近期历史](https://github.com/buildermethods/design-os/commits/main/)、[源码修复](https://github.com/buildermethods/design-os/commit/3fc5cb374129fea6c5178f142dc21578d6be5613)

实际命令文件支持：产品访谈 → 配色字体 → 应用外壳 → 模块需求与样本 → React 屏幕 → 导出。`design-shell` 会展示侧栏、顶栏、简约头部选项并等待回复，规格确认后再写组件；`design-tokens` 也等待选择和保存确认。[外壳流程](https://github.com/buildermethods/design-os/blob/2f14c4611f06e0d866b1fba02f1bfb27d3ef1ef1/.claude/commands/design-os/design-shell.md)、[设计变量流程](https://github.com/buildermethods/design-os/blob/2f14c4611f06e0d866b1fba02f1bfb27d3ef1ef1/.claude/commands/design-os/design-tokens.md)

边界：它不是每一步都必须审批，`product-vision` 在信息足够后直接写三个产品文件。屏幕生成调用仓库附带旧版 `frontend-design` 指导；默认颜色未设时退回 stone/lime，并要求 Tailwind、双主题等。当前 KEI 使用普通 CSS，不能为了流程自动迁移技术栈。[产品访谈实现](https://github.com/buildermethods/design-os/blob/2f14c4611f06e0d866b1fba02f1bfb27d3ef1ef1/.claude/commands/design-os/product-vision.md)、[屏幕实现](https://github.com/buildermethods/design-os/blob/2f14c4611f06e0d866b1fba02f1bfb27d3ef1ef1/.claude/commands/design-os/design-screen.md)

真实可看资料：[官方演示与完整操作视频](https://buildermethods.com/library/design-os-tutorial)、[官方模块设计文档](https://buildermethods.com/design-os/design-sections)。视频链接为 [YouTube 官方嵌入](https://www.youtube.com/embed/2vu-6-lIhAs)，此次网络抓取视频受到节流；未核实到官方公开可交互的完成品应用。README 顶部横幅不应冒称输出成品截图。

## 2. UI Skills：工程打磨与精确复核，不能替代重新定方向

固定核查提交 `f511eae41c996e3953fbeabf95d38e4077d40711`。11月11日 `640a11d94b7a71cd690fb10202aa136a555aed56` 实际新增注册表技能和摘要；这是目录维护，不代表每个技能本体同期更新。`baseline-ui` 路径最近改动为6月11日，`improve-ui` 为7月15日。[目录变更](https://github.com/ibelick/ui-skills/commit/640a11d94b7a71cd690fb10202aa136a555aed56)、[baseline 历史](https://api.github.com/repos/ibelick/ui-skills/commits?path=skills/baseline-ui/SKILL.md&per_page=3)、[improve 历史](https://api.github.com/repos/ibelick/ui-skills/commits?path=skills/improve-ui&per_page=3)

源码显示 `ui-skills-root` 是按主题与栈选最少技能的路由器，通常选一个；`baseline-ui` 规定组件原语、排版、动效与布局的基础约束，没有完整访谈和方向审批。它默认 Tailwind、禁止未经要求的渐变和动效；不能直接当作 Apple 渐变风格生成器。[root](https://github.com/ibelick/ui-skills/blob/f511eae41c996e3953fbeabf95d38e4077d40711/skills/ui-skills-root/SKILL.md)、[baseline](https://github.com/ibelick/ui-skills/blob/f511eae41c996e3953fbeabf95d38e4077d40711/skills/baseline-ui/SKILL.md)

`improve-ui` 更适合“根据既有设计证据审计”：只读产品源码，最多提出三个可证实问题，等待用户选择后写实施计划，明确不替换产品身份。这不是当前“旧视觉全部舍弃”的主要创作流程。`component-canvas` 能按现有组件构建交互对比画布，但不改组件，也不负责提出完整新风格。[审计实现](https://github.com/ibelick/ui-skills/blob/f511eae41c996e3953fbeabf95d38e4077d40711/skills/improve-ui/SKILL.md)、[画布实现](https://github.com/ibelick/ui-skills/blob/f511eae41c996e3953fbeabf95d38e4077d40711/skills/component-canvas/SKILL.md)

可打开的真实官方页面：[UI Skills 目录](https://www.ui-skills.com/)、[Improve UI 页面](https://www.ui-skills.com/skills/ibelick/improve-ui)。这是目录自身的成品网站，不是证明“使用该技能生成的作品”。该目录也收录现有 Impeccable、Pro Max、Anthropic 技能，不能把换目录当作换了设计底座。

## 3. Anthropic frontend-design：已有同版，不再安装

仓库固定提交 `2c5958ecac7cee2b583967a2c4981d0f4a75c579`。仓库11月6日实际维护是 Office 技能许可证调整；frontend-design 本体最近为9月3日 `41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f`，针对泛化设计默认值改写指导。[技能提交历史](https://api.github.com/repos/anthropics/skills/commits?path=skills/frontend-design/SKILL.md&per_page=5)、[实际修改](https://github.com/anthropics/skills/commit/41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f)

已读源码：先计划配色、字体与布局，检查是否落入泛化默认值，再实现和自评；没有强制多轮用户选项或可靠的持久决策页。属于指令文本，不附设计生成引擎。与本机 `C:/Users/Administrator/.codex/skills/frontend-design/SKILL.md` 规范化换行、去除末尾空白后逐字相同，共9,362字符。这里只读取已有 C 文件，未向 C 安装或写入。[当前技能全文](https://github.com/anthropics/skills/blob/2c5958ecac7cee2b583967a2c4981d0f4a75c579/skills/frontend-design/SKILL.md)

官方真实示例图来自2025年11月12日文章，不应冒称当前固定技能版本的可重复基准：

- [首页效果图](https://assets.claude.com/0b9a125ecab8f3a75aaf877ac838dc371185ed5e.png)
- [后台效果图](https://assets.claude.com/6161fc3a14335a4aa90d96d62ee4682637837ff1.png)
- [来源文章及前后对比](https://claude.com/resources/articles/improving-frontend-design-through-skills)

## 补查后未列主候选：Design Lab

UI Skills 收录的 [0xdesign/design-plugin](https://github.com/0xdesign/design-plugin) 确有访谈、五种代码变体、点选批注与合成反馈流程。但仅784 Star；9月17日最近改动为目录接入，design-lab 本体最近为1月18日。仓库 API 许可证未识别，树中未见独立 LICENSE，README 的 MIT 声明不足以消除分发核对项。本轮不安装，也不宣传为热门活跃方案。[仓库API](https://api.github.com/repos/0xdesign/design-plugin)、[技能路径历史](https://api.github.com/repos/0xdesign/design-plugin/commits?path=design-and-refine/skills/design-lab/SKILL.md&per_page=3)

还有一条直接相关的实现限制：流程要求不启动服务、不检查端口、不打开浏览器，直接把链接交用户。这一规定无法解决本轮“选择页打不开”的问题。若未来借鉴其流程，本项目必须先实际验证可访问性，不能照抄这条指令。[实际技能源码](https://github.com/0xdesign/design-plugin/blob/913a7ab2ac7e0f48eab77c93f2f5376150864b02/design-and-refine/skills/design-lab/SKILL.md)

## 与当前做法的差异与下一步判断

- Impeccable 已提供访谈、方向比较、图片与分阶段设计流程；换成 Design OS 主要改变为围绕实际 React 屏幕、产品外壳及导出组织流程，没有证据保证更合用户审美。
- Pro Max 是规则资料库；UI Skills 是目录和窄任务技能。二者都不能仅凭数量或 Star 保证首页构图。
- 本轮未取得用户所说 `unslop` 的确切仓库及固定版本，不能把名称相近的工具混为一谈或声称逐行比较。用户已否定其效果是当前有效反馈，不用另一个“去 AI 味”宣传口号覆盖该反馈。
- 本项目更有效的下一步是挑选少量真实开源完成品，由用户明确喜欢什么，再在既有 CSS/React 栈用真实内容制作一个可访问、可交互的页面。是否采纳仍由用户选择；本报告未批准新方向，也未要求继续生成图片。

本次未运行这些候选的安装器、命令或样例应用；实现能力判断依据实际仓库源码，不代表端到端运行验收。
