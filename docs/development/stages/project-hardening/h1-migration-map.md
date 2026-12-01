# H1 迁移与事实裁定

2026-11-17。执行者：GPT（Codex；用户指定的 GPT-6.1 Sol 执行会话）。依据[执行包 H1](spec.md#h1修正文档事实入口与导航)、[原评估](../../../research/project-architecture-docs-collaboration-review-2026-11-17.md)及当前固定产品交接。只整理文档，不重新验收产品。

## 旧段落 → 新位置或保留原因

| 原位置与问题 | 最终位置 / 处理 | 裁定依据 |
|---|---|---|
| AGENTS 的 M3/M4 进度、候选数、已结束角色切换 | 当前事实移至 [current-state](../../../collaboration/current-state.md)；完整旧文见 [AGENTS 前像](../../../archive/project-hardening-2026-11-17/agents-before-h1.md) | 阶段事实随进度变化，根入口保留稳定约束及按需指针 |
| current-state 多轮 M3.1～M4.2b 报告叙事、旧服务与权限声明 | 当前产品卡 / 并行维护 / 已验收证据 / 下一入口；全文保存在[状态前像](../../../archive/project-hardening-2026-11-17/current-state-before-h1.md) | 历史的“无需审批”不证明本次工具权限；旧服务地址不证明加载本候选 |
| 角色文档的当前人员与 2026-11-14 切换长段 | 实际参与者留当前卡；切换机制保留角色文档；日期与原文见[角色前像](../../../archive/project-hardening-2026-11-17/roles-before-h1.md) | 切换于 2026-11-15 结束；独立性按 Spec 小阶段整体开发历史判断 |
| 角色文档“一个分支一位改写者”与本次共享工作区分工 | 明确到任务范围 / 文件所有权，交叉先协调 | 本次用户明确划定两个会话互不冲突的文件范围；不改变产品角色门禁 |
| 平台设计首段“当前 M3 准备”、A/B/C 对照及 Star 快照 | 首段声明当前架构和实现/目标边界；B/C/旧数值移至[设计前像](../../../archive/project-hardening-2026-11-17/platform-design-before-h1.md) | 当前产品交接与已存在的 acquisition / processing 实现；目录树明确为目标约定 |
| 路线图顶部 M3.5 待验收、M4～M7 未启动，与后段 M3 已验收冲突 | 保留七阶段表、依赖、完成条件；动态状态链接当前卡，历史推进移至[路线图前像](../../../archive/project-hardening-2026-11-17/roadmap-before-h1.md) | M3 最终验收、M4.1/M4.2a 最终复核已存在，不能继续写 M4 未启动 |
| 功能地图把后端订阅/连接器和正式页面混为一谈 | 分清后端订阅、官方来源和 HF 实现；正式 UI、Roboflow、调度为后续 | 当前 M4.2b Spec、固定交接；后台 API 能力不能从 UI 建设态推断为不存在 |
| 功能地图 M3.5 仅开发自检、前端仍按旧设计待选 | 引用 M3 最终验收；引用8898银墨灰批准 | M3 最终报告与 2026-11-14 设计批准优先于早期稿 |
| 前端 README 的 M3 待验收、M4 未启动、Three/WebGL 旧描述及清库配方 | 改为运行方法与实际页面职责；旧回归和配方保存在[前端前像](../../../archive/project-hardening-2026-11-17/frontend-readme-before-h1.md) | 当前 home.spec.ts 对 CSS/SVG 与无 Three 画布有断言；测试入口保护问题留 H4，H1 不调用清库入口 |
| 根 README、PRODUCT、progress 重述当前候选和角色 | 改为当前状态指针；progress 保留已交付能力及验收证据，PRODUCT 保留产品边界 | 避免再形成多份动态任务卡；不是新产品实现或复测 |
| 原 AGENTS/current-state 历史日志、候选摘要和 M3 临时例外 | 六份前像归档保留，阶段原报告与仓库外候选不变 | 精确字节前像另存 E 盘；归档副本仅增加历史说明和重定位相对导航 |

## 三份 M3 历史报告的 10 处导航

只改当前工作区报告的导航，测试结论、署名、原始执行路径及证据哈希均保留；冻结候选及原始日志不回写。逐字前像和 SHA-256 见[范围清单](h1-scope.json)。

| 报告 / 旧链接 | 修复目标或说明 |
|---|---|
| 全量审查：`../../../.agents/skills/code-review/SKILL.md` | `../../../../.agents/skills/code-review/SKILL.md`；仅本机忽略技能可用，来源版本仍读[技能记录](../../../collaboration/skill-sources.md) |
| 全量审查：`../roles-and-workflow.md#未提交代码验收` | `../../../collaboration/roles-and-workflow.md#未提交代码验收` |
| 全量审查：`../../development/stages/m3-5/handoff.md` | `../m3-5/handoff.md` |
| 全量审查：`../../development/stages/m3/spec.md` | `spec.md` |
| 全量审查：`../../design/direction-approved.md#方案b8898材质语言加重新构图2026-11-15` | `../../../design/direction-approved.md`；该历史标题现不存在，不伪造新标题或批准。原文“方案B批准记录”标签保留，后续范围裁定见下段 |
| 全量审查：`../../../AGENTS.md` | `../../../../AGENTS.md` |
| 全量测试：`../../development/stages/m3-5/handoff.md` | `../m3-5/handoff.md` |
| 全量测试：`../../development/stages/m3/spec.md` | `spec.md` |
| 增量测试：`../../../KEICurator-audits/M3/candidate-01/metadata.json` | 移除伪装成仓库内导航的链接，明确为 `E:/Codex存储/KEICurator-audits/M3/candidate-01/metadata.json` 仓库外冻结元数据 |
| 增量测试：`../../collaboration/roles-and-workflow.md` | `../../../collaboration/roles-and-workflow.md` |

原双轴报告将方案 B 当作生产阻断项，已由[M3 GPT 裁定](../m3/codex-full-acceptance-audit.md)驳回其对本分支的适用性；本次不改写原报告结论，也不以新锚点替它补造批准。仓库外元数据本轮只核对是否存在，不重验其全体成员；其可达性与产品测试分别记录在自检中。

## 导航和历史边界

协作入口、总索引、阶段索引与归档索引登记本轮记录；阶段总索引只追加 H1，不重排或改写原阶段叙事。原评估会话独占的 handoff 技能、hook、脚本、研究索引、执行包与派发记录均不由 H1 修改。

归档内旧的“当前”、未提交数量、角色切换、测试地址和权限声明属于当时事实；其与现状不同是保留历史语境，不是当前任务卡的第二套状态。归档中的相对导航保持可读，逐字原件仍可按范围清单中的 E 盘前像恢复。
