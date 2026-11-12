# 前端设计技能复核

核查日期：2026-11-10（北京时间）。用途：回答用户对风格范围、参与决策方式及活跃开源技能的疑问。此文不是设计批准，也未授权安装、更新或执行新技能。当前 M2 继续处于设计选择阶段。

## 本轮结论

- 现有 A/B/C 是三份候选设计，分别侧重日常管理、内容浏览、版本交付，不是 Huashu 的全部风格。此前探索偏保守，不能据此认定技能只能产生这类界面。
- 本机 Huashu 3.2.0 的 `references/design-styles.md` 包含网页 20 个条目，另有中文与东亚 12 个跨媒介条目；其说明明确风格库是参考，不是只能从中选择的菜单。不要把仓库简介的总数当作逐项核对后的统计。
- 对“每轮问少量问题、等待本人决策”的诉求，Impeccable 的 shape 最直接匹配。UI/UX Pro Max 更适合查设计规则；Taste 更适合视觉方向与参考图工作。后二者的最新核查见[候选报告](design-skill-candidates-2026-11-10.md)。
- 质量判断来自流程、源码、适配和局限分析；Star 与安装计数仅说明关注度，不能证明在 KEICurator 中表现更好。本轮未对新候选进行实际设计对照实验。

## Impeccable：最匹配本轮引导诉求

GitHub REST API 核实：107030 Star、未归档、Apache-2.0。默认分支 2026-11-10 有 `4ae73c595b2c9a32c1a5e7d2ca5d34f5b954922d` 合并修复，内容涉及 critique 读取产品上下文和 onboarding；其后的同步机器人提交不能单独证明维护活跃。[仓库元数据](https://api.github.com/repos/pbakaus/impeccable)、[修复提交](https://github.com/pbakaus/impeccable/commit/4ae73c595b2c9a32c1a5e7d2ca5d34f5b954922d)。

- `shape` 要求先访谈再选方向，不写代码；每轮两三项问题并等待回答；形成简报后由用户明确确认。是较强的引导流程，不是只有配色/字体清单。[shape 源码](https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/shape.md)。
- `init` 读取已有产品资料，只追问关键缺口，不把仓库推断当作用户批准。[init 源码](https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/init.md)。
- 包含设计评审、可访问性/响应式检查、排版、间距、动效和局部变体。官方明确支持 Codex、DSH；真实效果仍需在本项目验证。[README](https://github.com/pbakaus/impeccable#readme)、[技能源码](https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/SKILL.md)。
- skills.sh 当次索引显示 impeccable 约 395.5K 安装；这是平台计数，非独立用户或本项目验证结果。[注册页](https://www.skills.sh/pbakaus/impeccable/impeccable)。

### 使用前必须落实的本项目约束

本轮没有运行其安装器、引擎或 live 模式。官方 README 说明引擎可能下载到 `~/.impeccable/bin/`，项目需按用户规定调整到 E 盘；只把技能文件放在 E 盘并不能证明没有其他默认缓存。

README 还明确：live 模式的复制文案 Apply 在没有聊天轮询时会回退启动外部 Codex/Claude CLI，附带关闭审批/沙箱的选项。若后续采用该功能，应将 `IMPECCABLE_LIVE_COPY_AGENT=chat` 或 `off`，并验证实际配置，不接受默认回退。现阶段只推荐其访谈、设计方向与评审流程。[README 的 Live mode 与 Installation](https://github.com/pbakaus/impeccable#readme)。

## Huashu 的版本与适用范围

本机读取版本为 3.2.0。官方 2026-11-10 发布 3.3.0，提交 `e8d1148a80d5a281d4247cffe320add3df017928`，加入逐屏打磨环、稳妥轨道和更实的缩略图要求。本轮仅核实，没有更新本地副本。[3.3.0 发布](https://github.com/alchaincyf/huashu-design/releases/tag/v3.3.0)、[提交](https://github.com/alchaincyf/huashu-design/commit/e8d1148a80d5a281d4247cffe320add3df017928)。

Huashu 主文件明确定位为 HTML 视觉产出与原型探索，生产级 Web App 不走本技能。项目仍可用它探索视觉方向，正式 React/FastAPI 实施应遵循既有工程规范。[官方主文件](https://github.com/alchaincyf/huashu-design/blob/master/SKILL.md)。

## 对 KEICurator 的建议（尚待用户决定）

先确认主要用户、首要工作、信息密度和真实参考，再展示有明确差异的视觉方向，让用户选择后进入正式前端。每次只集中两三项有影响的决定；不让用户逐项填写 CSS 参数。

可以保留 Huashu 的视觉原型探索，选择性引入 Impeccable 的访谈或后续评审。不要把多个完整设计技能同时设为主流程，以免互相覆盖风格与确认规则。也不需要为回答本问题立即安装新工具。

## 安装边界

若用户以后选择安装，再读取 skill-installer，固定来源版本，检查脚本、运行时下载和 E 盘缓存，保持 `.agents/skills/` 不进入代码仓库。候选发现命令仅作为参考，未执行：`npx skills add https://github.com/pbakaus/impeccable --skill impeccable`。项目级安装范围、所有运行时写入路径仍须验证，不能直接照抄默认全局安装命令。
