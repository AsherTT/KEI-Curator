# 首页选择页与设计方法复核

2026-11-12，GPT执行。本轮用户反馈选择页打不开、视觉效果差、AI味重，并要求寻找成熟活跃的GitHub方案。目标是恢复回看、用一手证据重新选参考，不继续生成或实施未获批准的页面。

## 选择页失效：临时问答服务不是持久图册

实际HTTP对照：旧方向页`http://127.0.0.1:59420/`连接拒绝；构图页`64758`和设计图册服务`8893`在初次探针中返回200。用户没有给出本次点击的确切URL，因此只能确认旧方向入口已失效，不能断言用户浏览器的所有页面都不可用。

按diagnosing-bugs先用真实HTTP复现，再列出并检验三个假设：

| 假设 | 可证伪预测 | 证据与判断 |
| --- | --- | --- |
| 普通选择后服务正常退出 | 收到选择、无followup时，引擎返回退出；旧URL关闭 | 旧payload无followup；实际回答为comic；固定源码1922～1929行退出分支吻合。是旧入口失效的直接解释 |
| 意外崩溃或超时 | 日志/状态应显示崩溃或超时；不能仅因关闭就判断 | 旧日志为空，未取得崩溃证据；源码另有无心跳超时，不能据此声称本次由超时造成 |
| 入口仍指向旧轮次 | 旧URL失败，而新轮次或静态资料可达 | 对照探针符合。属于交付方式问题；没有必要修改防火墙或产品前后端 |

核对安装所对应的固定提交`c1e0e5492fbb524f5df84d635ecfae7dc438ec45`：[serve_question.rs退出分支](https://github.com/pbakaus/impeccable/blob/c1e0e5492fbb524f5df84d635ecfae7dc438ec45/crates/context/src/serve_question.rs#L1922)。普通选择在非reroll、非followup时退出；`--wait`收集后还会清理状态。不是本项目FastAPI或React页面故障，不修改上游引擎。末次探针旧端口为超时，新构图页和图册仍为200；不将连接拒绝与超时混为同一个原始错误。

补救：仓库外`E:/Codex存储/KEICurator-design-reviews/home-20261112/index.html`保留七张历史未定版图稿；`references/index.html`展示本轮实际浏览器拍摄的三个外部页面。两者使用相对本地图片，可双击离线查看，无批准按钮、不提交选择。原临时URL没有被修复或重启，不再将它当长期入口。

## 视觉问题的判断

“AI味”是用户有效审美反馈，不是一个可由Star数量证明消除的指标。本轮图稿存在抽象装饰多、实际内容秩序弱、方向比较偏离Stratum参考等问题；这是本项目的设计执行判断。图片好看与真实HTML的中文字形、密度、响应布局和交互完成度也不能等同。

不把新增反模式列表视作保证。用户所指unslop尚未对应到确切仓库/版本，不对同名项目逐个下结论。已经核实Anthropic frontend-design与本机已有内容相同，无需再装；UI Skills适合窄问题打磨，Design OS有逐步选择但不满足本次热门活跃的主底座要求。详见[技能核查](design-recovery-skills-2026-11-12.md)。

## 推荐三项真实参考，分别解决问题

| 项目 | 11月12日GitHub快照 | 对KEI的用途 | 代价和边界 |
| --- | --- | --- | --- |
| [Supabase](https://github.com/supabase/supabase) | 114,831 Star；Apache-2.0；11月11日www仍有源码变更 | 首页如何说明平台用途、能力和进入工作区 | 参考信息层次与必要局部，不迁移它的后端；官网Next与KEI Vite不同，不整站复制 |
| [Twenty](https://github.com/twentyhq/twenty) | 60,783 Star；11月11日业务UI更新 | Portal侧栏、对象列表、筛选与详情的真实产品秩序 | 整仓混合AGPL/商业许可；独立twenty-ui包已核实MIT，可作为组件候选，不搬CRM |
| [shadcn/ui](https://github.com/shadcn-ui/ui) | 127,910 Star；MIT；近期CLI/UI代码维护 | 基础控件、列表工具栏、弹层与应用外壳；官方skill辅助正确使用 | 不自动决定审美；KEI普通CSS接入需评估Tailwind与reset成本；与twenty-ui择一 |

后两项的固定提交、许可、最近真实代码变更与栈比较见[底座核查](design-recovery-foundations-2026-11-12.md)。shadcn-admin虽有成熟布局，但近期默认分支应用更新不足，不作为高活跃主底座。

Supabase补充一手核查：仓库[API](https://api.github.com/repos/supabase/supabase)，固定HEAD`3f03e5b0d58422ea220832e8a19e3795520ec846`；11月11日[FAQ源码调整](https://github.com/supabase/supabase/commit/3f03e5b0d58422ea220832e8a19e3795520ec846)实际涉及www。已读[根LICENSE](https://github.com/supabase/supabase/blob/3f03e5b0d58422ea220832e8a19e3795520ec846/LICENSE)、[首页入口](https://github.com/supabase/supabase/blob/3f03e5b0d58422ea220832e8a19e3795520ec846/apps/www/app/%28home%29/page.tsx)及[网站依赖](https://github.com/supabase/supabase/blob/3f03e5b0d58422ea220832e8a19e3795520ec846/apps/www/package.json)。本轮只是参考设计，没有下载其整仓；实际引入文件时仍需核对各目录/素材许可，源码许可不授权品牌素材。

实际页面：[Supabase官网](https://supabase.com/)、[Twenty官网产品展示](https://twenty.com/)、[shadcn Dashboard](https://ui.shadcn.com/view/new-york-v4/dashboard-01)、[shadcn可视化配置器](https://ui.shadcn.com/create)、[官方skill](https://ui.shadcn.com/docs/skills)。它们各有用途，不能把后台营收模板当KEI首页或把组件库当完整平台。

## 本轮实际验证与限制

- 使用本机已有Edge和Playwright，TEMP/TMP设在E盘。实际拍摄Supabase与Twenty官网、shadcn Dashboard和配置器，没有以生成图冒充外部成品。截图及结果在仓库外`references/`。
- Supabase和Twenty官网、shadcn Dashboard均HTTP200，截图时无pageerror。只完成页面加载和截图，不声称外部产品全部功能已验收。
- shadcn图表初次减少动效偏好下未显示；改回默认动效偏好重载后图表显示，最终图已逐张查看。没有证据据此定位库缺陷。
- Twenty Demo跳到`app.twenty.com/welcome?action=choose-workspace`且本轮截图为空；没有继续登录/创建账号。展示的是官网产品画面，不宣称亲自进入后台操作。
- 两份离线HTML在断网模式、1440与375宽度检查通过：7张历史图/3张参考图全部decode成功；无远程请求、pageerror或横向溢出。检查结果在`offline-verification.json`，图片清单和哈希在同目录。
- 以上是GPT设计产物自检，不是DS/GLM大阶段业务验收。没有改产品源码、安装新组件/技能、提交或推送。

## 下一步建议与待决定项

先让用户看真实页面，明确喜欢的导航、版面比例、字级、间距及材质。首页和Portal分别确定内容结构，再在同一视觉语言中组织；保留简约科技偏好，渐变/玻璃等效果在结构明确后加入。

当前仍保留用户的首页图片优先设置；“下一轮使用可运行代码直接比较”只是可选改进，未经用户决定不静默切换。研究不代表已经选定Supabase、Twenty或shadcn的风格，也不批准采用全部依赖。最终组件系统和新布局需用户参与决定。
