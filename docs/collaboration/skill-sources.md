# 项目技能安装记录

首次安装：2026-11-09；Huashu 更新：2026-11-10；Impeccable 与 UI UX Pro Max 安装：2026-11-11（北京时间）。技能文件全部安装在 `E:\Codex存储\KEICurator\.agents\skills`，没有采用用户目录下的全局安装路径；Impeccable 引擎与本机包装入口单独保存在 E 盘工具目录。

用户已明确本地 skills 不进入代码仓库；根 `.gitignore` 整体忽略 `.agents/skills/`。文件保留本机使用，下面的本地链接只有在本机安装后才存在。克隆仓库的其它环境应依据来源与固定提交自行安装，而不是期待 Git 带上技能内容。

2026-11-10按用户要求更新Huashu至3.3.0，445个安装文件与固定提交归档逐字节一致；已直接读取新版规则，当前Codex技能列表已列出本项目Huashu。可选渲染/导出依赖不等于已全部可用。详见[安装核对](../archive/skill-installations/huashu-install-check.md)。

| 来源 | 固定提交 | 安装内容 |
|---|---|---|
| [vinvcn/mattpocock-skills-zh-CN](https://github.com/vinvcn/mattpocock-skills-zh-CN) | `5b57718666917f8a6a0ff3066ae8d5ec386baef4` | 38 个技能，平铺于 `.agents/skills/<name>/`；包含 7 个 in-progress 技能，按需试用，不自动采用为项目规范 |
| [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) | `e8d1148a80d5a281d4247cffe320add3df017928`（官方 v3.3.0 tag） | `.agents/skills/huashu-design/`，包括 SKILL、references、scripts、assets；技能声明版本 3.3.0 |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `c1e0e5492fbb524f5df84d635ecfae7dc438ec45` | `.agents/skills/impeccable/`；技能 4.8.2，固定 engine 0.1.22；63 个上游技能文件及额外保留的根 LICENSE |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | `6ae86f61f520d6ca229d2f40e070410638c908c5` | `.agents/skills/ui-ux-pro-max/`；75 个上游技能文件及额外保留的根 LICENSE，含本地检索数据与脚本 |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui/tree/dd41d19e2f80ff6891951f7ced74c2c9a650b065/skills/shadcn) | `dd41d19e2f80ff6891951f7ced74c2c9a650b065` | 2026-11-12安装`.agents/skills/shadcn/`；21个上游技能文件逐一Git blob SHA-1匹配，另保留根MIT许可`LICENSE.md` |

中文 Matt Pocock 仓库是第三方本地化，不应称为原作者官方中文版。Matt 与 Huashu 许可均为 MIT：分别保留 [Matt 许可](../../.agents/skills/LICENSE-mattpocock.txt) 与 [Huashu 许可](../../.agents/skills/huashu-design/LICENSE)。

新增技能许可分别为 [Impeccable Apache-2.0](../../.agents/skills/impeccable/LICENSE)、[Pro Max MIT](../../.agents/skills/ui-ux-pro-max/LICENSE)。安装、上游 blob 校验、引擎摘要和已执行边界见[新增设计技能核对](../archive/skill-installations/design-skills-install-check.md)。当前文件复核为 Impeccable 63/63、Pro Max 75/75 原始字节匹配；初次安装检查中 Impeccable 62 个文件按 LF 归一化通过，两个检查时点分开保留。

Matt 与 Huashu 的原安装使用现有 skill-installer 的 GitHub 安装脚本，显式指定固定提交与项目级目标目录。临时目录为 `E:\Codex存储\_tmp`；源仓校验副本在 `E:\Codex存储\_skill-sources`。它们不进入项目 Git 仓库。原安装时未执行下载仓库的项目脚本、npm 生命周期、guardrail 或远程 issue 操作。新增两个技能的实际安装和最小运行核对单列于上述核对文档。

本次更新先安装到 E 盘暂存目录，再核对版本、MIT 许可与本地改动后替换。原 3.2.0 副本完整保留在 `E:\Codex存储\_skill-sources\huashu-design-backup-3.2.0-20261110`；原源仓仍固定在旧提交，仅用作历史核对。本地旧技能与旧源仓仅有换行差异，没有内容定制需要迁移。没有新装依赖或执行 npm 安装；只运行已检查的偏好、账本与能力探测入口。

## 如何使用

2026-11-17曾新增本地扩展 `kei-handoff`，按用户要求将原 handoff 的摘要思路扩展为项目 E 盘交接、范围校验和原生 Codex 新会话续接。原 `handoff`、`claude-handoff` 未修改。该技能为本项目定制，不宣称来自上游固定提交；当时脚本源在 `scripts/handoff/`，宿主配置为 `.codex/hooks.json`，`.agents/skills/` 仍整体忽略。安装时 SKILL.md SHA-256 为 `e5186896d486a920d43bfdb0c9aad92cc5f799ecd7d699bf1be750bd6835f2fc`，openai.yaml 为 `75ebdbfc74a39267b13d4e170e04ad954a0acd5f99774e930f1343a1e52737e8`。使用及首次宿主审核见[会话交接](handoff-automation.md)，原测试和未覆盖范围见[技能审查](../research/handoff-skill-review-2026-11-17.md)。

同日按用户最新要求，通用 [context-handoff](../../.agents/skills/context-handoff/SKILL.md) 六个文件整体迁入 `.agents/skills/context-handoff/` 实体目录，替换原发现链接；`kei-handoff` 移出技能目录，备份保留在项目 `.tmp/context-handoff-path-migration-20261117/`。当前配置与薄入口统一委托通用包，项目补充归入[会话交接](handoff-automation.md)，原账本与历史候选保留。范围与验证见[目录迁移记录](context-handoff-path-migration-2026-11-17.md)。

随后按用户清理残留目录的要求，项目配置及运行器默认路径统一为 `.agents/handoff.json`，旧 `.agent` 退出根目录；账本与配置内容保留。当前变更、验证及可恢复位置见[清理记录](project-cleanup-2026-11-17.md)。

2026-11-18 按用户本轮要求，当前本地 `context-handoff` 增补[源会话回查流程](../../.agents/skills/context-handoff/references/source-history.md)：交接缺信息或矛盾时按源 ID/前驱核查原始依据，覆盖活动和归档会话；主技能增加触发入口、交接定位要求和后继提示。此次为本地指令更新，运行器和既有冻结候选不变；验证记录位于项目 `.tmp/context-handoff-source-history-20261118/`。宿主边界见[交接说明](handoff-automation.md#交接缺信息时回查原会话)。

同日按用户后续修正，接续会话默认显式继承源会话当前实际模型与推理强度，替代固定模型／ultra；子 Agent 则显式使用当前主会话模型和 high。主技能与[源设置读取方法](../../.agents/skills/context-handoff/references/codex.md#读取源会话的模型与推理强度)同步，运行器、hook、账本和冻结候选不改。当前源轮次参数读取与文档核验记录在项目 `.tmp/session-model-inheritance-20261118/`；未为本次配置修改新建会话或子 Agent，端到端继承仍待实际执行记录。

2026-11-12用户明确偏好shadcn/ui的布局与UI控件，当前以官方[shadcn skill](../../.agents/skills/shadcn/SKILL.md)作为组件接入依据。通过已有skill-installer脚本、固定提交与显式E盘目标安装；临时目录和下载缓存位于E盘。此技能是操作说明，实际React控件通过官方CLI加入独立原型。CLI实际解析为4.23.0，技能固定提交不会自动固定线上registry内容，生成文件与lockfile单独保留。未向产品`frontend`初始化或自动引入全部控件。宿主下轮发现新skill前，本轮已直接读取本地文件与对应规则使用。

当前Codex已发现项目级技能；其它Agent仍应确认其运行环境的技能发现机制。若未自动发现，可按任务直接读取对应SKILL.md及其相对引用。安装文件不等于所有宿主都已注册插件。技能提供按需采用的工作说明，不是持续运行的服务或应用框架。

- 既有前置原型使用[huashu-design](../../.agents/skills/huashu-design/SKILL.md)。它不代替React/FastAPI生产架构；3.3.0第二轮的历史A方向见[选择记录](../design/direction-approved.md)。当前设计范围与用户下一步决定以[当前状态](current-state.md)为准，不把历史选择扩展为对新方案的批准。
- 需要复核历史流程时，可读[Impeccable](../../.agents/skills/impeccable/SKILL.md)。已执行过访谈、随机方向和出图，用户不满意产出；浏览器实时变体流程尚未运行。当前不再用随机目录覆盖用户的shadcn偏好。
- 需要检索Apple原生感、玻璃、渐变、简约或后台交互建议时，可读[UI UX Pro Max](../../.agents/skills/ui-ux-pro-max/SKILL.md)。Apple Native Experience本地查询已执行；检索结果是设计参考，不能替代用户的布局、风格与流程选择。
- 正式前端本轮参考宿主已有`frontend-design`与`vercel-react-best-practices`技能，实际工程为React/TypeScript/Vite；没有向C盘新安装技能。Huashu不是生产应用运行依赖。
- 阶段审查读[code-review](../../.agents/skills/code-review/SKILL.md)。交接单提供fixed point和来源spec，分别审查Standards与Spec。M1、M2已完成独立验收与GPT复核，实际候选、证据和未提交状态见[当前状态](current-state.md)；GPT开发自检与同模型子代理核对不等于独立验收。
- 协作文档参考 [writing-for-agents](../../.agents/skills/writing-for-agents/SKILL.md)，主入口保持简短，通过条件化链接加载具体规则。
- M2本机访问入口参考[codebase-design](../../.agents/skills/codebase-design/SKILL.md)，将连接方、Host与浏览器同源规则集中在一个ASGI入口，通过HTTP接口验证，不在各业务路由重复实现。

本轮没有执行 `setup-matt-pocock-skills` 的交互式 tracker/label 配置，也没有启用自动 triage。现阶段的本地交接机制由用户此次指定的协作要求建立；后续使用会写外部系统的技能时，依据用户当时的任务范围操作。

## DSH 的边界

DSH 插件方式的官方仓库说明见 [dsh-plugin/README](https://github.com/vinvcn/mattpocock-skills-zh-CN/blob/5b57718666917f8a6a0ff3066ae8d5ec386baef4/dsh-plugin/README.md)。注册该插件后命令名是 `/zh-code-review`；项目本地原始技能名是 `code-review`。每个宿主选择一种加载方式，避免重复安装。

本次完成项目级文件安装，未安装 DSH 宿主、未修改其全局 profile、未验证 `dsh-browser-cdp`。GLM/Deepseek 在 DSH 接手时先确认加载情况；能直接读取本地文件时仍可遵循同一审查流程，不冒称插件已经注册。

## E 盘与更新约束

Huashu 工具可能默认向用户目录写入偏好与外观账本。实际执行前设置 `HUASHU_DESIGN_HOME=E:\Codex存储\KEICurator\.huashu-design`，临时文件与包缓存也显式放 E 盘；本地偏好和账本已在 Git 忽略范围内。

Impeccable 本机通过 `E:\Codex存储\工具配置\KEICurator\impeccable\Invoke-Impeccable.ps1` 调用固定引擎。入口核对摘要，并在调用进程内临时设置 E 盘 profile、缓存、临时目录和禁用遥测变量，结束后恢复；不设置持久用户/系统变量。详细限制见[新增设计技能核对](../archive/skill-installations/design-skills-install-check.md)。

技能固定提交保留可复现性，不在任务中静默升级。需要更新时比较 upstream 变更、许可与路径，验证项目定制后再替换，更新本表。安装不代表已为所有媒体导出功能安装可选运行依赖。
