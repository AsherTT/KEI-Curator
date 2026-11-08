# 项目技能安装记录

安装日期：2026-11-09（北京时间）。全部安装在 `E:\Codex存储\KEICurator\.agents\skills`，没有采用用户目录下的全局安装路径。

用户已明确本地 skills 不进入代码仓库；根 `.gitignore` 整体忽略 `.agents/skills/`。文件保留本机使用，下面的本地链接只有在本机安装后才存在。克隆仓库的其它环境应依据来源与固定提交自行安装，而不是期待 Git 带上技能内容。

2026-11-09 再次检查：Huashu 文件完整，当前会话已识别；可选渲染/导出依赖不等于已全部可用。详见 [安装核对](HUASHU_INSTALL_CHECK.md)。

| 来源 | 固定提交 | 安装内容 |
|---|---|---|
| [vinvcn/mattpocock-skills-zh-CN](https://github.com/vinvcn/mattpocock-skills-zh-CN) | `5b57718666917f8a6a0ff3066ae8d5ec386baef4` | 38 个技能，平铺于 `.agents/skills/<name>/`；包含 7 个 in-progress 技能，按需试用，不自动采用为项目规范 |
| [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) | `b2460b031c33ff32d2bf3b97263527daa231e4de` | `.agents/skills/huashu-design/`，包括 SKILL、references、scripts、assets；技能声明版本 3.2.0 |

中文 Matt Pocock 仓库是第三方本地化，不应称为原作者官方中文版。两仓许可均为 MIT：分别保留 [Matt 许可](../../.agents/skills/LICENSE-mattpocock.txt) 与 [Huashu 许可](../../.agents/skills/huashu-design/LICENSE)。

安装使用现有 skill-installer 的 GitHub 安装脚本，显式指定上述提交与项目级目标目录。临时目录为 `E:\Codex存储\_tmp`；源仓校验副本在 `E:\Codex存储\_skill-sources`。它们不进入项目 Git 仓库。安装时未执行下载仓库的项目脚本、npm 生命周期、guardrail 或远程 issue 操作。

## 如何使用

Codex 项目级技能预计在下一轮重新发现。其它 Agent 应确认其运行环境的技能发现机制；若未自动发现，可按任务直接读取对应 SKILL.md 及其相对引用。安装文件不等于所有宿主都已注册插件。

- 前端设计读 [huashu-design](../../.agents/skills/huashu-design/SKILL.md)。适用于前置 HTML 原型与视觉探索；不代替 React/FastAPI 生产架构。正式新视觉需先展示三方向初稿，用户选择后再展开，本轮尚未开始视觉稿。
- 阶段审查读 [code-review](../../.agents/skills/code-review/SKILL.md)。交接单提供 fixed point 和来源 spec，分别审查 Standards 与 Spec。当前没有业务代码 diff，不生成代码审查通过结论。
- 协作文档参考 [writing-for-agents](../../.agents/skills/writing-for-agents/SKILL.md)，主入口保持简短，通过条件化链接加载具体规则。

本轮没有执行 `setup-matt-pocock-skills` 的交互式 tracker/label 配置，也没有启用自动 triage。现阶段的本地交接机制由用户此次指定的协作要求建立；后续使用会写外部系统的技能时，依据用户当时的任务范围操作。

## DSH 的边界

DSH 插件方式的官方仓库说明见 [dsh-plugin/README](https://github.com/vinvcn/mattpocock-skills-zh-CN/blob/5b57718666917f8a6a0ff3066ae8d5ec386baef4/dsh-plugin/README.md)。注册该插件后命令名是 `/zh-code-review`；项目本地原始技能名是 `code-review`。每个宿主选择一种加载方式，避免重复安装。

本次完成项目级文件安装，未安装 DSH 宿主、未修改其全局 profile、未验证 `dsh-browser-cdp`。GLM/Deepseek 在 DSH 接手时先确认加载情况；能直接读取本地文件时仍可遵循同一审查流程，不冒称插件已经注册。

## E 盘与更新约束

Huashu 工具可能默认向用户目录写入偏好与外观账本。实际执行前设置 `HUASHU_DESIGN_HOME=E:\Codex存储\KEICurator\.huashu-design`，临时文件与包缓存也显式放 E 盘；本地偏好和账本已在 Git 忽略范围内。

技能固定提交保留可复现性，不在任务中静默升级。需要更新时比较 upstream 变更、许可与路径，验证项目定制后再替换，更新本表。安装不代表已为所有媒体导出功能安装可选运行依赖。
