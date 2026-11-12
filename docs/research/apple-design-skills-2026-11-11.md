# Apple、渐变与数据后台设计技能复核

核实日期：2026-11-11，北京时间。范围仅为 UI UX Pro Max 和 Taste Skill；对照默认分支固定 SHA、GitHub REST API、核心 SKILL、安装源码和维护者发布示例。**未安装、未执行外部代码、未修改生产实现或用户批准记录。** 用户要求逐步参与设计，本记录不替用户选定风格。

## 固定版本与维护

| 项目 | 查询时 Star / 许可 | 固定版本与最近真实变更 |
|---|---|---|
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 147,987；MIT；未归档 | 固定 [6ae86f61](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/commit/6ae86f61f520d6ca229d2f40e070410638c908c5)，2026-11-10 13:03:57 UTC，为法语文档。最近源码变更 [9b675f0b](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/commit/9b675f0b13c9c28dec445e8ce4633c18c39b6467)，同日 10:03:53 UTC，修改 CLI dry-run 输出及回归测试。 |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | 113,191；MIT；未归档 | 固定 main [f6b76575](https://github.com/Leonxlnx/taste-skill/commit/f6b76575f949707b4e3c37cd86cb44b0b98643e8)，2026-11-07 合并；实际 2.5.1 实现为 [b900a807](https://github.com/Leonxlnx/taste-skill/commit/b900a8075fd7a2449bd6f414a2ae79657e95363c)，同日 12:32:28 UTC，包含门禁、布局、文案和移动检查。 |

Star 是查询时关注度，不是效果评分。许可来自 [Pro Max LICENSE](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/6ae86f61f520d6ca229d2f40e070410638c908c5/LICENSE) 与 [Taste LICENSE](https://github.com/Leonxlnx/taste-skill/blob/f6b76575f949707b4e3c37cd86cb44b0b98643e8/LICENSE)；原始元数据接口为 [Pro Max](https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill) 和 [Taste](https://api.github.com/repos/Leonxlnx/taste-skill)。未把 pushed_at 当作最近代码日期。

## 哪个适合 Apple、渐变和后台

**本项目两个候选中，UI UX Pro Max 更匹配设计知识需求；两者均不足以独立保证“逐步问我、等我确认”。** 这是根据当前源码的适配判断，尚未运行它们做本项目样板。

[Pro Max 风格目录](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/6ae86f61f520d6ca229d2f40e070410638c908c5/src/ui-ux-pro-max/data/styles.csv)明确区分以下方向，而非把所有效果统称“苹果风”：

- Apple Native Experience：平台适应、系统排版、表单、列表和生产力工具；目录明确不以装饰渐变或 Liquid Glass 为定义。
- Liquid Glass：适用于 Apple 平台导航、控件和外层界面；明确不建议放在密集阅读内容层。
- Aurora / Gradient Mesh：有流动渐变方案，但目录明确提示不宜套满数据密集后台。
- Minimalism & Swiss Style、Data-Dense Dashboard：分别提供简约和高密度业务界面的参照。

因此可以探索“克制渐变与玻璃导航 + 清晰实色内容层”的组合，但这是设计提议，不能称为 Apple 官方规范或用户已经批准的方案。

[Taste 当前核心 SKILL](https://github.com/Leonxlnx/taste-skill/blob/f6b76575f949707b4e3c37cd86cb44b0b98643e8/skills/taste-skill/SKILL.md)主要以企业官网和产品落地页为目标，有逐屏展示、hero、真实照片、动效及浏览器完成门禁。其强制抽取和首项优先策略、紫色/薰衣草色限制，会与用户部分苹果渐变偏好冲突；不应在未确认时照搬这些审美限制。

**官网与固定安装包存在差异：** [Taste 官网](https://www.tasteskill.dev/)声称 v2.1 起支持后台并展示 `inspect.mjs --app`，同时介绍 `draw.mjs`；但本轮固定版本的完整 Git 树中没有这两个脚本，核心 SKILL 也未给出独立 app 路线。因此本记录不把官网后台宣传当成当前 2.5.1 包已经核实的能力，也不笼统断言 Taste 永远不能做后台。应先澄清版本再考虑采用。

## 是否真正引导用户逐步选

[Pro Max 核心 SKILL](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/6ae86f61f520d6ca229d2f40e070410638c908c5/.claude/skills/ui-ux-pro-max/SKILL.md)要求分析需求、生成设计系统，并提供风格变化/动效/密度调节；未知技术栈时会问用户。核心流程没有要求“每轮少量问题 → 等待回答 → 展示不同方向 → 等待选择”。

Taste 当前核心流程明确要求抽取布局、配色和字体，优先使用第一组符合条件的结果。其等待门禁主要是浏览器质量检查，不是用户视觉决策门禁。两者可用于执行或知识补充，但用户参与过程仍需另一个有明确问答暂停机制的流程承担。

## Codex 与项目级安装边界

Pro Max 有明确的 [Codex 平台模板](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/6ae86f61f520d6ca229d2f40e070410638c908c5/src/ui-ux-pro-max/templates/platforms/codex.json)，目标为项目 `.agents/skills/ui-ux-pro-max/`；支持项目级有直接证据。

Taste README 提供 Codex 支持，但其 [install.sh](https://github.com/Leonxlnx/taste-skill/blob/f6b76575f949707b4e3c37cd86cb44b0b98643e8/install.sh) 的 `--codex` 指向 `$HOME/.codex/skills`，不是项目目录。在本机不能直接用该脚本满足“全部留 E 盘”的要求；如以后采用，应审查固定包后仅放进 E 盘项目 `.agents/skills/` 并保留依赖资源。当前未安装，未验证本机运行。

## 可展示的真实效果及证据等级

| 内容 | 直接页面 / 图片 | 可以据此说什么 |
|---|---|---|
| Pro Max 后台改造前后 | [Before](https://skill-fixture-before.theroost.dev)、[After](https://ui-ux-pro-max-after.theroost.dev)；本轮读取均 HTTP 200 | [README Examples](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/6ae86f61f520d6ca229d2f40e070410638c908c5/README.md#examples)收录的社区贡献示例，声明仅用生成设计系统重设该后台；作者明确不是官方 demo、基准或运行测试。可做实际页面比较，不能冒充本机实测。 |
| Pro Max 官方展示站 | [uupm.cc](https://www.uupm.cc/)、[宠物护理 demo](https://www.uupm.cc/demo/pet-grooming) | 维护者发布展示页面；后者为落地页，不能证明复杂后台质量，也不是 Apple 风格成果。 |
| Pro Max 风格画廊 | [gallery 源码](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/6ae86f61f520d6ca229d2f40e070410638c908c5/gallery) | 风格组件预览不是 skill 生成完整项目的证据，不能标作“生成实绩”。官网目录数量与固定源码不一致时以固定源码为本轮口径。 |
| Taste 咖啡店首屏 | [固定版本截图](https://raw.githubusercontent.com/Leonxlnx/taste-skill/f6b76575f949707b4e3c37cd86cb44b0b98643e8/examples/v2/coffee-storefront.webp) | README 明确为较早 v2 单 brief 生成示例；不是当前版本运行保证。 |
| Taste 演出页面 | [固定版本日期区截图](https://raw.githubusercontent.com/Leonxlnx/taste-skill/f6b76575f949707b4e3c37cd86cb44b0b98643e8/examples/v2/night-dates.webp)、[官网首屏图](https://www.tasteskill.dev/work/night-hero.webp) | 维护者发布真实页面截图，可观察强视觉方向；不是数据中台成品。 |
| Taste 建筑/合同产品 | [建筑工作室图](https://www.tasteskill.dev/work/atelier-nord.webp)、[合同产品图](https://www.tasteskill.dev/work/margin.webp)，本轮均 HTTP 200 | 官网展示的成品图；未找到同页对应可交互部署 URL，不凭截图声称业务完成或当前版本复现通过。 |

Taste 的 [示例图片来源说明](https://github.com/Leonxlnx/taste-skill/blob/f6b76575f949707b4e3c37cd86cb44b0b98643e8/examples/v2/CREDITS.md)列出素材作者和许可。不要用其赞助商 Logo、TasteCode 广告图或普通参考站图，冒充技能生成效果。

## 推荐顺序

就“KEICurator 的 Apple 感、科技感、简约后台”而言，两者中先考虑 Pro Max 作为风格和交互知识库，Taste 作为将来官网/宣传页的备选。就“我想每一步参与”，两者均不是目前最直接的核心选择。不要同时堆叠多套互相冲突的强制规则；先确定引导流程，再选一套视觉知识与执行规则，并在真实数据页上验证。
