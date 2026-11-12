# 设计技能候选复核：UI UX Pro Max 与 Taste Skill

核实时间：2026-11-10 13:49–13:51，北京时间。用途：回答“是否还有人气较高、持续维护且能引导用户做设计选择的开源 skills”。本记录为只读调研，**未安装、未升级、未运行候选脚本**，不代表用户选择或生产质量背书。

## 核实口径

Star 和许可读取 GitHub REST 仓库接口；维护情况读取默认分支提交及其实际变更文件，未将 `pushed_at` 当作实际内容更新时间。数字为查询瞬时值。能力依据仓库自身 README、SKILL 和 Codex 平台文件；以下“适合本项目”的判断属于我们的评估，尚未实测。

| 候选 | 查询时 Star / 许可 | 最近实际内容变更（UTC） | 引导方式与局限 |
|---|---|---|---|
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 147,460 / MIT；未归档 | [4f2dbb6](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/commit/4f2dbb67e64969a9a30ab00742f2d55d66ddec2b)，2026-11-07 19:05；改动 IME 输入法 Enter 指导、数据和测试 | 根据产品与关键词查询知识库并生成设计系统，支持风格、动效、密度调节；核心流程未要求逐轮询问并停下来让用户选视觉方向。 |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | 112,621 / MIT；未归档 | [b900a80](https://github.com/Leonxlnx/taste-skill/commit/b900a8075fd7a2449bd6f414a2ae79657e95363c)，2026-11-07 12:32；2.5.1 的完成门禁、文案、图片和移动检查；随后同日合并到 main | 强艺术指导、真实素材和浏览器检查。核心流程要求脚本抽取布局/配色并优先使用首个结果；没有强制先展示多方向等待用户选择。 |

## UI UX Pro Max

[核心 SKILL](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/4f2dbb67e64969a9a30ab00742f2d55d66ddec2b/.claude/skills/ui-ux-pro-max/SKILL.md)声明有 80 种可检索风格，其中 51 个标为 active，并包含配色、字体、图表、无障碍和技术栈规则。这个数量是项目自身目录口径，不等于已经为 KEICurator 验证的方案数。

对本项目的价值是帮助比较数据后台的密度、色彩、排版和交互规范。它能补充方案范围，但“生成建议”不等于“用户已经选定”；若采用，需要保留我们自己的用户选方向门禁。

[Codex 平台模板](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/4f2dbb67e64969a9a30ab00742f2d55d66ddec2b/src/ui-ux-pro-max/templates/platforms/codex.json)明确将技能输出到项目 `.agents/skills/ui-ux-pro-max`。因此支持 Codex 有直接证据，但本机安装、脚本兼容和设计结果尚未实测。

## Taste Skill

[README](https://github.com/Leonxlnx/taste-skill/blob/b900a8075fd7a2449bd6f414a2ae79657e95363c/README.md)提供 Codex 插件和链接安装方法；[核心 SKILL](https://github.com/Leonxlnx/taste-skill/blob/b900a8075fd7a2449bd6f414a2ae79657e95363c/skills/taste-skill/SKILL.md)使用 Node 22+ 及 Chrome/Edge/Chromium，并要求真实浏览器检查、截图和完成门禁。

当前 2.5.1 主要围绕企业官网、产品展示和落地页：首屏、照片、逐屏段落、动效等约束较强。它适合作为未来品牌官网的备选；KEICurator 当前是高密度的数据业务后台，不能把“一屏一段”等官网规则照搬为后台规范。它也不是用户期待的逐轮设计访谈工具。

## 使用判断

二者均有人气和近期真实维护，但这只能证明关注度与维护活动，不能代替效果、可访问性或适配验证。若用户最重视“先问我、让我参与选方向”，应优先核实具有明确问答暂停机制的技能；本记录这两个更适合作为设计知识或视觉执行补充。暂不并行叠加多套相互冲突的设计规程。

原始接口：[UI UX Pro Max 仓库元数据](https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill)、[Taste 仓库元数据](https://api.github.com/repos/Leonxlnx/taste-skill)。许可分别见 [Pro Max LICENSE](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/4f2dbb67e64969a9a30ab00742f2d55d66ddec2b/LICENSE)、[Taste LICENSE](https://github.com/Leonxlnx/taste-skill/blob/b900a8075fd7a2449bd6f414a2ae79657e95363c/LICENSE)。
