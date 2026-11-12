# 渐变、玻璃与简约科技的组件底座

2026-11-11核查。配合[设计技能比较](apple-design-skills-2026-11-11.md)、[Impeccable流程复核](apple-design-impeccable-2026-11-11.md)和[真实截图图册](../../design-demos/tool-showcase-20261111/index.html)使用。以下项目负责视觉组件，不能代替完整页面的信息架构与用户选择流程。

## 候选与证据

| 项目 | 关注度与维护 | 当前适配判断 |
|---|---|---|
| [Magic UI](https://github.com/magicuidesign/magicui) | 查询时23,200 Star、未归档、MIT；固定[1ac985ad](https://github.com/magicuidesign/magicui/commit/1ac985adca3cdfab9b1739253fd14209687c4e9c)，2026-11-08，包含progress组件实际修复，并更新registry与文档 | 有官方[magic-ui技能](https://github.com/magicuidesign/magicui/tree/1ac985adca3cdfab9b1739253fd14209687c4e9c/skills/magic-ui)，主要引导组件选择、集成及验证，不提供完整的人类访谈/方向选择门禁。其React、Tailwind和shadcn前提与本项目普通CSS存在成本，本轮只看效果，未安装依赖。 |
| [React Bits](https://github.com/DavidHDev/react-bits) | 查询时51,691 Star、未归档；固定[9d9c687d](https://github.com/DavidHDev/react-bits/commit/9d9c687dc4f55b23539aa5417b703078047efa74)，2026-11-10，有工具、着色器与组件性能调整 | 提供TS/JS与普通CSS/Tailwind版本，普通CSS适配当前技术栈更直接。源码公开但许可附加限制；没有把Pro产品的Apple技能当作免费开源技能安装。 |

Star为瞬时关注度，不能替代效果、适配与许可判断。核查使用仓库元数据、固定提交实际差异及许可，而非只看pushed_at。

Magic UI免费组件的MIT许可与付费Pro模板分开；本次展示[免费Aurora Text](https://magicui.design/docs/components/aurora-text)，未使用付费模板。React Bits当前[LICENSE.md](https://github.com/DavidHDev/react-bits/blob/9d9c687dc4f55b23539aa5417b703078047efa74/LICENSE.md)为MIT附加Commons Clause，允许作为应用/网站/产品的一部分使用，但对组件、工具、声音及单独导出物的销售或再分发作了限制，不能称为无附加条件的MIT项目。实际采用时按所取文件保留许可并核对具体用途。

## 对本项目的建议

建议以Impeccable为待采纳的设计主流程、UI UX Pro Max为按需查询的规则层；两者已按用户授权安装，见[安装核验](../archive/skill-installations/design-skills-install-check.md)。Magic UI和React Bits只在整体布局获确认后选择必要组件，不为了预览效果迁移现有前端栈。

“Apple感、渐变、先锋科技、简约”是用户偏好，不等于某个官方模板。Apple的[Liquid Glass概述](https://developer.apple.com/documentation/technologyoverviews/liquid-glass)关注材料、内容与控制层关系；营销官网与生产力后台用途不同。本项目可探索少量渐变、清晰内容层与玻璃导航的组合，但强度、布局和实际控件仍待用户看稿决定。

还需区分工具默认审美与用户目标：Impeccable的基础规则对渐变文字和纯装饰玻璃有限制；Aurora Text在此是比较色彩强度的参考，不是承诺原样采用。后续设计先记录用户确认的视觉特征，再协调工具规则；不让默认规则悄悄覆盖用户选择。

## 本轮范围

已实际打开页面并保存浏览器截图；逐张来源、失败截图及重截图处理见[图册来源](../../design-demos/tool-showcase-20261111/SOURCES.md)。没有重跑作者的生成过程，没有把示例业务数据当作真实数据，没有在本轮实现KEI新布局或改变正式前端依赖。
