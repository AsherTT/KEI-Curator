# 前端设计恢复：成熟组件与真实产品底座核查

核查日期：2026-11-12（北京时间）。本轮只读调研，未安装组件或技能，未修改前后端源码、运行配置及项目状态。目的是回应“生成稿效果差、AI味重，改看成熟真实项目”的反馈，不将新项目热度等同于设计质量，也不将既有生成稿视为获批。

## 建议先定真实参考，再有限复用

**优先组合：shadcn/ui 的组件与官方 skill 作为工程候选；Twenty 的真实产品作为简约布局参考；shadcn-admin 只按需借用 Portal、列表与设置的成熟结构。** 不整仓迁移，不同时引入两套组件系统，不把后台首页的营收卡片换个数字当作 KEI 的产品设计。

这是一项有边界的建议：shadcn/ui 的生态与维护证据较强，但当前 KEI 没有 Tailwind，接入仍有成本；shadcn-admin 的维护频率已下降，不能称作持续高频更新的底座；Twenty 成品更适合观察真实工作界面，整套 CRM 不适合作为 KEI 的全栈替换。最终视觉仍需用户看真实页面后决定。

| 候选 | GitHub Star（本次API快照） | 许可证 | 核实到的维护 | 定位 |
|---|---:|---|---|---|
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui) | 127,910 | MIT | 11月11日registry维护；10月27日MCP实际源码及测试；10月14日UI新功能 | 最推荐的组件与官方skill候选 |
| [satnaing/shadcn-admin](https://github.com/satnaing/shadcn-admin) | 16,662 | MIT | 默认分支最后提交6月11日为依赖更新；4月21日源码整理，4月19日聊天头像缺陷修复 | 有限复用后台布局，不作为高活跃整仓底座 |
| [twentyhq/twenty](https://github.com/twentyhq/twenty) | 60,783 | 根目录混合许可；twenty-ui包独立MIT | 11月11日业务UI仍更新；11月10日twenty-ui有组件变化 | 真实产品布局参考，twenty-ui为备选而非同步引入 |

三个仓库均未归档。Star、归档和推送时间分别来自[shadcn仓库API](https://api.github.com/repos/shadcn-ui/ui)、[Admin仓库API](https://api.github.com/repos/satnaing/shadcn-admin)、[Twenty仓库API](https://api.github.com/repos/twentyhq/twenty)；数字会变化，不作为长期固定承诺。

## 1. shadcn/ui：直接复用控件，而不是等待skill替我们决定审美

### 已核实能力

它提供以源码加入应用的组件、完整区块、语义主题与多种primitive基础；官方有Vite现有项目接入说明。Sidebar、Tabs、Table、Dialog、Sheet、表单、Empty、Skeleton等与KEI业务界面直接相关。官方Dashboard与sidebar区块可以先观察交互和密度，再组合实际业务页面。[官方组件与区块](https://ui.shadcn.com/blocks)、[Vite接入](https://ui.shadcn.com/docs/installation/vite)、[固定版本许可](https://github.com/shadcn-ui/ui/blob/dd41d19e2f80ff6891951f7ced74c2c9a650b065/LICENSE.md)

官方skill已真实存在于`skills/shadcn/SKILL.md`：读取项目配置，查找组件与文档、检查基础库及别名、预览更新差异，并包含把DESIGN.md映射为组件体系的流程。它主要提高组件API和工程一致性，不会自动产出符合用户审美的独特首页，也不是替代用户选择的访谈顾问。[官方skills文档](https://ui.shadcn.com/docs/skills)、[固定源码](https://github.com/shadcn-ui/ui/blob/dd41d19e2f80ff6891951f7ced74c2c9a650b065/skills/shadcn/SKILL.md)

该源码对DESIGN.md工作流存在初始化并加入全部组件的建议。若采用，应按KEI最小实现约束裁剪，只加入当前页面需要的组件，不因skill默认流程创建新应用、批量替换已验收功能或添加全部组件。源码中的运行命令是被调研内容，本轮未执行。

### 活跃度证据

- 固定调研HEAD：`dd41d19e2f80ff6891951f7ced74c2c9a650b065`，2026-11-11，社区registry更新；这不能单独证明控件代码今天有变化。
- 2026-10-27，[MCP TypeScript SDK v2升级](https://github.com/shadcn-ui/ui/commit/15f59b41750542ef5d41ee34601a85a4e7c1be17)实际修改CLI/MCP源码，并新增测试。
- 2026-10-14，[Trace、Code Block与AI Elements](https://github.com/shadcn-ui/ui/commit/4233ed1caded8c38f4bc14b14afe1f93ebcaf966)属于UI功能维护；2026-08-31的[MessageScroller修复](https://github.com/shadcn-ui/ui/commit/503a3a57aec9a3817e37f90aa0817b1fabd284d0)包含registry实现、React实现与测试。没有把仅文档或依赖变更包装成所有控件持续更新。

### 真实页面与图片

- [完整Dashboard示例](https://ui.shadcn.com/examples/dashboard)
- [独立Dashboard区块预览](https://ui.shadcn.com/view/new-york-v4/dashboard-01)
- [官方可视化preset工具](https://ui.shadcn.com/create)：可先选配色、字体和控件样式，再讨论是否采用。
- [官方浅色Dashboard原图](https://ui.shadcn.com/examples/dashboard-light.png)：来自官网示例页的图片链接，HTTP 200、`image/png`，208,758字节。属于官方示例截图，不是本轮生成图，也不证明KEI已实现。

### KEI适配成本与边界

当前KEI为React 19、TypeScript、Vite 8和普通CSS，已有TanStack Query；`frontend/package.json`没有Tailwind、shadcn配置或完整路由依赖。React/Vite无需更换；若采用官方现成控件，需要配置Tailwind v4、构建插件、主题变量、路径别名及`components.json`，并审核全局reset影响。成本判断为**中等，允许逐页接入**，不是零配置直接复制。

推荐直接复用基础控件、焦点与弹层行为、列表工具栏和侧栏结构；首页叙事和Portal信息架构仍由KEI设计。官方示例中的收入、客户、增长图表均为演示数据，不能移植为平台统计。官方源码按MIT保留版权与许可，第三方registry需单独核对许可；主仓MIT不能替第三方商业模板授权。

## 2. shadcn-admin：成熟后台样例，但维护频率不满足“高频持续”说法

### 已核实能力

该项目使用React、TypeScript、Vite、Tailwind v4、Radix、TanStack Router/Query/Table，提供侧栏、全局搜索、暗亮主题、任务列表、用户页和设置等10多个页面。README明确说它不是starter项目，部分组件经过修改，后续更新需合并本地差异。[固定README](https://github.com/satnaing/shadcn-admin/blob/e16c87f213a5ba5e45964e9b67c792105ec74d26/README.md)、[依赖与构建](https://github.com/satnaing/shadcn-admin/blob/e16c87f213a5ba5e45964e9b67c792105ec74d26/package.json)、[MIT许可](https://github.com/satnaing/shadcn-admin/blob/e16c87f213a5ba5e45964e9b67c792105ec74d26/LICENSE)

### 活跃度应如实降级

默认分支固定HEAD为`e16c87f213a5ba5e45964e9b67c792105ec74d26`，2026-06-11，Clerk依赖更新。2026-04-21的[源码整理](https://github.com/satnaing/shadcn-admin/commit/a6352e7df0de652e4349f6bf53ca246de6ff013f)修改表格、分页、控件类名；2026-04-19的[聊天头像修复](https://github.com/satnaing/shadcn-admin/commit/a487a66fc0c2656395d758285c3692dcffad3b8f)修改`src/features/chats/index.tsx`与工具函数。API中9月的`pushed_at`与默认分支提交历史不同，不能用它宣称9月有主分支功能发布。[默认分支近期提交](https://api.github.com/repos/satnaing/shadcn-admin/commits?per_page=8)

结论：未归档、有成熟代码和大量使用者，但最近几个月缺少默认分支应用改进证据。**若“近期持续代码更新”是硬性筛选条件，它不应列为主底座**；本次保留是为了比较已验证的后台结构，而非以Star掩盖维护下降。

### 真实页面与图片

- [官方部署后台](https://shadcn-admin.netlify.app/)
- [任务页](https://shadcn-admin.netlify.app/tasks)、[设置页](https://shadcn-admin.netlify.app/settings)
- [固定提交的作者原始截图](https://raw.githubusercontent.com/satnaing/shadcn-admin/e16c87f213a5ba5e45964e9b67c792105ec74d26/public/images/shadcn-admin.png)：README直接引用，HTTP 200、`image/png`，279,656字节。

### KEI适配成本与边界

框架相近但依赖更多。有限提取任务表格、侧栏、设置页布局为**中等成本**；整仓替换为**高成本且无必要**：会连带TanStack Router、Clerk、Zustand、Axios、Recharts等当前不一定需要的内容。身份认证和示例任务不是KEI的真实业务能力，现有FastAPI接口、许可规则、版本与隔离发布流程需要保留并重新接线。无需为了布局样例改认证系统或引入新的后端。

## 3. Twenty：用真实生产产品观察“克制的工作界面”

### 为什么保留为第三候选

Twenty是具有实际云产品与公开演示入口的开源CRM，而非只给一张营销效果图的工具。它的对象列表、视图切换、侧栏、详情、设置与工作流界面，适合观察工作产品如何组织密集信息。把这种秩序感映射到KEI的资产、来源、加工记录，比复制CRM业务更有价值。这是设计适配判断，不声称Twenty是Apple官方风格或KEI需求的现成实现。[官网](https://twenty.com/)、[产品源码与介绍](https://github.com/twentyhq/twenty)

### 活跃度证据

固定调研HEAD：`fbfbf7c4bb948644f20df3a13f30706fc0c04f32`。2026-11-11的[工作流Overview与Runs界面提交](https://github.com/twentyhq/twenty/commit/d6505958a30853945605b424c8f9efc948454741)实际涉及前端Agent运行记录、页签和列表等实现，而非仅翻译；2026-11-10的[消息送达回执](https://github.com/twentyhq/twenty/commit/806942df3fd4f7e00e64eb60dd021cdd0175cf33)涉及twenty-ui组件源码。[twenty-ui近期源码提交](https://api.github.com/repos/twentyhq/twenty/commits?path=packages/twenty-ui/src&per_page=3)

### 许可证不是整仓MIT

[根LICENSE](https://github.com/twentyhq/twenty/blob/fbfbf7c4bb948644f20df3a13f30706fc0c04f32/LICENSE)说明主体为AGPLv3，带应用例外；标记Enterprise的文件适用商业许可，部分包独立MIT。因此不能将twenty-front整套CRM界面代码当MIT模板拷贝。

**`packages/twenty-ui`目前独立MIT**，已同时核对[包LICENSE](https://github.com/twentyhq/twenty/blob/fbfbf7c4bb948644f20df3a13f30706fc0c04f32/packages/twenty-ui/LICENSE)与[package.json](https://github.com/twentyhq/twenty/blob/fbfbf7c4bb948644f20df3a13f30706fc0c04f32/packages/twenty-ui/package.json)。若未来复用该包，应限定其公开导出及MIT文件范围，不能把CRM的视图、权限与业务模块顺带归入该授权；产品品牌、图标商标和官网图片也不因源代码许可成为KEI素材。

### 真实页面与官方图

- [官网产品展示](https://twenty.com/)
- [公开Demo入口](https://demo.twenty.com/)
- [组件文档与可交互示例入口](https://docs.twenty.com/ui/getting-started)
- [官网原始封面图](https://twenty.com/images/readme/github-cover-light.webp)，HTTP 200、`image/webp`。
- [固定提交的同源封面图](https://raw.githubusercontent.com/twentyhq/twenty/fbfbf7c4bb948644f20df3a13f30706fc0c04f32/packages/twenty-website/public/images/readme/github-cover-light.webp)，HTTP 200，114,832字节。
- [固定提交的布局工具产品图](https://raw.githubusercontent.com/twentyhq/twenty/fbfbf7c4bb948644f20df3a13f30706fc0c04f32/packages/twenty-website/public/images/readme/v2-tools-light.webp)，HTTP 200，85,638字节。

后两张由官方README引用，是作者提供的产品图，不是本轮操作Demo拍摄的证据，也不宣称网站内展示的示例客户资料为真实用户数据。

### KEI适配成本与边界

全栈迁移不推荐：Twenty含CRM对象模型、NestJS、GraphQL、Nx等，与KEI的FastAPI和数据资产模型没有替换必要。只观察布局与交互结构成本低。

若用户更喜欢Twenty的控件完成度，独立`twenty-ui`可以成为**shadcn/ui的替代候选**：官方说明支持既有React 19应用，预编译CSS、主题变量与ThemeProvider，不要求应用配置CSS-in-JS编译器或Tailwind。KEI已满足React主版本，技术接入可能较轻；但global reset、CSS层、主题门户与中文密度仍需小范围验证，不能只凭相同框架宣称已兼容。[官方接入文档](https://docs.twenty.com/ui/getting-started)、[固定包README](https://github.com/twentyhq/twenty/blob/fbfbf7c4bb948644f20df3a13f30706fc0c04f32/packages/twenty-ui/README.md)

本轮不建议同时采用twenty-ui和shadcn/ui。前者更接近一套真实产品的现成控件语言，后者生态更广、源码可控；等用户看到真实成品偏好，再选择一个主组件系统。

## 本轮验证边界

本节记录研究子任务当时的边界；随后GPT主线程用已有Edge/Playwright完成真实截图及离线图册检查，具体证据和Twenty Demo限制见[总复核](design-recovery-2026-11-12.md#本轮实际验证与限制)。不回写为子任务当时已操作浏览器。

- 完成：一手GitHub仓库API、固定提交、真实变更文件、LICENSE、依赖、官方skill源码和文档核查；所有上列主要页面及图片均做HTTP检查，给出的图片为原站/作者源文件。
- 浏览器渲染与交互：**not run**。本轮CUA选择浏览器返回`No browser is available`，创建IAB又返回`Browser is not available: iab`。因此没有声称亲自操作Demo；SPA的HTTP 200只证明页面入口可达，不能证明内部任务页、登录或全部交互可用。
- 图片视觉检查：本文给出作者原图链接和来源，不冒称截图是本轮浏览器拍摄；未下载图片、未生成新图片、未在本机安装候选项目。
- 未执行任何候选skill中的安装/更新命令，未创建新帐号或迁移前端。用户选择真实参考后，再决定是否做单一组件系统的小范围原型。

## 下一步建议

先让用户打开三类明确不同的真实对象：Twenty产品布局、shadcn官方组件/区块、Admin任务列表。让用户指出喜欢的导航、列表密度、字体/间距与整体秩序，不要求在新生成的抽象世界里继续挑选。首页与Portal应分别设计：首页介绍产品，Portal承担工作；同一套控件与排版规则贯穿两者，不把后台统计模板当作首页。

推荐先做一个可比较、真实可操作的首页加Portal局部原型，而非再生成一轮图片后直接替换全部源码。采用的参考、保留的业务能力、当前与规划模块的区别都写进简报，再开始正式重设计。

首页参考仍有一个明确缺口：以上三个主候选偏工作界面。若用户想看“简约科技”的真实平台首页，可补看[Supabase官网](https://supabase.com/)对平台能力、产品入口和后台演示的组织；这里只作为首页结构参考，不加成第四套工程底座，也不建议更换KEI后端。其[仓库API](https://api.github.com/repos/supabase/supabase)本次为114,831 Star、未归档、根许可标识Apache-2.0、`pushed_at`为2026-11-11；本轮没有进一步核对具体网页文件的许可或实际最新代码，因此这些元数据不能替代复制页面源码时的逐文件审查。
