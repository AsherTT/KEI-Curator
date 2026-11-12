# 前端排版重设计：工具与开源布局复核

核查时间：2026-11-11 16:49–16:52（北京时间）；GitHub 数字为当次接口快照，会变化。任务是回应用户对当前页面排版的不满，为 Huashu 重新出稿寻找合适的补充。已阅读[昨日设计技能复核](frontend-design-skills-2026-11-10.md)和[候选报告](design-skill-candidates-2026-11-10.md)。本轮只读远端资料，未安装候选、运行候选脚本、启用引擎或修改正式前端；没有新增用户批准。

## 结论与判断

**优先继续用已安装的 Huashu 做三种真实不同的布局，补充 Impeccable 的排版诊断方法；正式实现时参考 shadcn 的成熟布局结构。** UI UX Pro Max 可作为密度、字体和交互规则的备选知识库，暂不叠加成第四套主流程。

这里的问题首先是信息结构与任务空间，而非缺少风格数量。用户此前选择 A 视觉，不代表批准当前常驻多栏结构；喜欢液态玻璃，也不要求所有内容装进玻璃卡片。应让用户比较同样数据、同样任务下的导航、列表、详情和核对空间。此段是本项目评估，不是 GitHub 项目可以自动保证的效果。

## 人气与真实维护核查

未用 `pushed_at` 单独判断维护，也未把文档翻译或依赖机器人提交当作功能更新。下表为已打开提交详情、核对实际文件后的证据。

| 候选 | Star / 许可 / 归档 | 近期实际内容变更（UTC） |
| --- | --- | --- |
| [Impeccable](https://github.com/pbakaus/impeccable) | 107,836 / Apache-2.0 / 未归档；[接口](https://api.github.com/repos/pbakaus/impeccable) | [fead793](https://github.com/pbakaus/impeccable/commit/fead7938331bb92129e3c5ce14f600611067bd06)，2026-11-11 02:14:52；Rust 安装器检查 Codex 技能路径，并加入回归测试。不是只有 CI 更新。 |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 147,965 / MIT / 未归档；[接口](https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill) | [9b675f0](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/commit/9b675f0b13c9c28dec445e8ce4633c18c39b6467)，2026-11-10 10:03:53；修正安装器 dry-run 对已存在技能的预览，并加测试。此前 11 月 7 日还有 IME 指导数据与测试变更。 |
| [shadcn/ui](https://github.com/shadcn-ui/ui) | 127,881 / MIT / 未归档；[接口](https://api.github.com/repos/shadcn-ui/ui) | [4381eeb](https://github.com/shadcn-ui/ui/commit/4381eeb3fe421af7d25b780f85ff9cbc8d50c51a)，2026-10-18 18:07:42；CLI 的 add --all 尊重样式可用范围。11 月 6 日也有 registry 内容增加，但它不等于 Sidebar 交互刚更新。Sidebar 路径最近提交为 [c257f68](https://github.com/shadcn-ui/ui/commit/c257f688cf4de7ec10cc1be84cad29cd4631182c)，2026-09-04，属于 cn 导入迁移。 |
| [Tabler](https://github.com/tabler/tabler)（补充参照） | 42,040 / MIT / 未归档；[接口](https://api.github.com/repos/Tabler/tabler) | [873ca3b](https://github.com/tabler/tabler/commit/873ca3b00c064193828266599fabe9145c477d7d)，2026-11-10 22:10:34；修复溢出导航中的标签键盘切换、活动项，并加单元测试。 |

Star 说明关注度，不证明审美适合本用户。近期维护说明仍有人处理源码，不能保证无缺陷。以上未做 KEICurator 集成试验。

## Impeccable：这次最直接的排版补充

[官方 layout 文档](https://impeccable.style/docs/layout/)专门处理拥挤、分散和难以扫读，要求在既有视觉风格内改善阅读顺序、分组间距、密度和响应式；可以重平衡列宽、减少不必要的容器。与重新选颜色不同，它直接面向当前问题。

[固定版本 layout 源码](https://github.com/pbakaus/impeccable/blob/fead7938331bb92129e3c5ce14f600611067bd06/.agents/skills/impeccable/reference/layout.md)对业务操作与阅读界面强调可预测结构、稳定密度、清晰路径；要求分别做结构评估和机械检查，并明确“扫描没有问题”不能证明视觉层级合理。可将这些问题用于三稿评审：主任务是否占据足够空间、相近内容是否靠近、多列是否真的必要、窄屏与长内容是否仍可操作。

[官方 new-work](https://impeccable.style/docs/new-work/)及[固定源码](https://github.com/pbakaus/impeccable/blob/fead7938331bb92129e3c5ce14f600611067bd06/.agents/skills/impeccable/reference/new-work.md)将“保留视觉系统、重做整页结构”视为独立情况，提供实质不同的布局供用户选择。这支持继续保留已选 A 的材质与色彩，同时重新考虑页面组成；它不意味着自动批准某一栏数或模板。

Codex 适配有直接证据：[README](https://github.com/pbakaus/impeccable/blob/fead7938331bb92129e3c5ce14f600611067bd06/README.md)包含 Codex 项目级 `.agents/skills/`。但完整运行并非只有一份 Markdown：[Windows 启动器](https://github.com/pbakaus/impeccable/blob/fead7938331bb92129e3c5ce14f600611067bd06/.agents/skills/impeccable/scripts/impeccable.cmd)可能下载本地引擎，默认缓存位于用户目录；源码提供 `IMPECCABLE_HOME` 和 `IMPECCABLE_BIN`。后续真要安装，应固定版本，将引擎、TEMP/TMP 和包管理缓存都定位到 E 盘，再实际验证路径；不能仅凭项目级安装就宣称不会写 C 盘。

当前只参考已核实的排版方法，不宣称执行过该技能或扫描。完整工具也不是必须：本轮 Huashu 原型仍可用既有浏览器检查。另有 live Apply 回退外部代理 CLI 的行为，README 明示可用 `IMPECCABLE_LIVE_COPY_AGENT=chat` 或 `off`；本任务不需要启用 live 模式。

## shadcn/ui：布局与实现素材，不能替用户决定结构

[官方 Sidebar Blocks](https://ui.shadcn.com/blocks/sidebar)提供分组导航、折叠菜单、浮动导航等真实 React 结构；[Sidebar 文档](https://ui.shadcn.com/docs/components/sidebar)说明侧栏、内容区、窄屏状态和折叠行为。适合作为经过维护的结构参考，用户可以看到清楚的导航与内容边界，而不是只换一组圆角卡片。

它是 UI 源码与组件方案，不是自动排版设计师；组件的存在不能决定数据中台应采用常驻三栏、整页详情或抽屉。先用 Huashu 比较布局，选定后再决定哪些交互值得复用。

当前 `frontend/package.json` 使用 React + TypeScript + Vite，未声明 Tailwind。官方[现有 Vite 接入](https://ui.shadcn.com/docs/installation/vite)需要 Tailwind、别名与初始化配置。直接接入会有依赖和样式迁移成本，因此本轮仅参考结构，不运行 CLI、不替换 CSS。读取示例不需要安装，也不需要外部设计引擎；若日后复制具体源码，保留许可并逐项核对依赖与键盘行为。

## UI UX Pro Max：可查询的规则库，作为备选

[核心 SKILL](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/9b675f0b13c9c28dec445e8ce4633c18c39b6467/.claude/skills/ui-ux-pro-max/SKILL.md)和[search.py](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/9b675f0b13c9c28dec445e8ce4633c18c39b6467/src/ui-ux-pro-max/scripts/search.py)支持按业务、风格、字体、UX 和技术栈检索；设计系统带密度参数。能补充后台的间距、导航、长列表和响应式规则，但检索到建议不代表生成了合适的真实页面，更不代表用户选择完成。

[Codex 模板](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/9b675f0b13c9c28dec445e8ce4633c18c39b6467/src/ui-ux-pro-max/templates/platforms/codex.json)明确使用项目 `.agents/skills/ui-ux-pro-max`；[core.py](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/9b675f0b13c9c28dec445e8ce4633c18c39b6467/src/ui-ux-pro-max/scripts/core.py)读取本地 CSV，用本地 BM25 检索。普通查询不要求远端 LLM API。需要 Python；CLI 安装器是另一层 Node 工具，现有 Python 可作为后续试用基础，暂无必要全局安装。真正运行时仍应固定版本、禁止写入 C 盘、显式指定 E 盘输出和缓存；本轮未运行，未验证全部分支写入路径。

## Tabler：后台布局很直接，但不建议为此次重排换底座

[README](https://github.com/tabler/tabler/blob/873ca3b00c064193828266599fabe9145c477d7d/README.md)明确定位 Bootstrap 5 后台 UI；它有可查看的业务后台样例。[仓库内 page-layouts 技能](https://github.com/tabler/tabler/blob/873ca3b00c064193828266599fabe9145c477d7d/.agents/skills/page-layouts/SKILL.md)列出流式/盒式、横向/纵向导航、折叠和设置页等结构，但标注 internal，针对自身 Astro 演示工程，不能当作通用 Codex 排版技能原封不动安装。

可把 Tabler 的业务布局当作对照；全量导入会引入 Bootstrap 样式和交互体系，不符合这次最小重排的目标。核心 MIT 不代表其演示包所有第三方图表和插件均为 MIT，不能整包复制后忽略各自许可。这里不推荐替换既定 React/Vite 工程，也不使用 CDN 或外部在线编辑器。

## 最多三种搭配

| 搭配 | 用途 | 本轮建议 |
| --- | --- | --- |
| **Huashu + Impeccable 排版方法** | Huashu 出真实原型，按主次、分组、密度、阅读和任务路径比较 | **优先**；先用已装 Huashu，无需为了出稿安装另一套引擎 |
| **Huashu + shadcn 布局参考** | 方向选定后，用成熟 React 导航、内容和按需详情模式落实交互 | 结构参考优先；是否增加依赖以后按具体组件决定 |
| **Huashu + UI UX Pro Max** | 需要更多密度、字体、响应式规则时按问题查询 | 备选；与前两项不要同时抢主流程 |

这不是要求把三者全部安装。下一轮应让三稿在页面结构上有明显区别，采用同样数据和同样重点任务；先由用户选择再进入生产页面重构。选项未定时，保持现有原型与正式前端，记录当前不满意点，不用原 A 选择替新排版背书。
