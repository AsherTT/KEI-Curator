# Codex 主动交接开源方案复查

核查日期：2026-11-17。执行者：GPT（Codex），含 research 技能要求的后台来源核查。范围为公开 GitHub 元数据、README、技能和 hook 源码；未安装或运行候选插件，未完成 Windows Codex App 端到端验收。

## 结论与前次调研更正

**确实存在针对 Codex 的主动交接开源技能/插件。** 前次[开源调研](automatic-handoff-options-2026-11-17.md)遗漏了直接匹配的候选，不能用它支持“市场上没有，只能自研”的结论。本次补充下列候选；旧报告和冻结证据保留，不回写历史检查结果。

但“有实现”与“有热门、持续维护、Windows 桌面完整自动交接的成熟即用方案”是两个判断。本轮找到的直接候选规模较小；尚未核实一个同时满足全部条件的成品。这是本轮证据边界，不是对 GitHub 全部项目的否定。

主动交接需要分别确认：①读取容量或生命周期事件；②生成交接；③创建新的顶层会话；④后继校验后继续、源会话停止。只提供 SKILL.md，不等于具备持续运行的监测器；收到自动提醒，也不等于后续创建已成功。

## 直接候选

下表 Star、许可和 push 日期来自 2026-11-17 GitHub API 快照；push 日期以 UTC 为准，不将 updated_at 当作最近代码更新。它们均未归档，许可均为 MIT；这不代表已经通过可靠性验收。

| 项目 | Star / 最近 push | 已在源码或官方说明确认的机制 | 与目标的差距 |
|---|---|---|---|
| [timyeou1234/context-handoff](https://github.com/timyeou1234/context-handoff) | 2 / 2026-10-15 | 压缩后 SessionStart 自动注入检查；技能定义新顶层会话、交接包校验和回归检查 | hook 不自动读取 token 占用；85%/95% 是评估器规则，需要外部传入使用率；创建仍依赖模型和宿主工具 |
| [djhyes/context-handoff](https://github.com/djhyes/context-handoff) | 1 / 2026-06-21 | PreCompact 标记；Stop 阻止继续普通工作并要求执行技能；技能指示创建新 Codex 会话 | 以自动压缩事件触发，非提前百分比监测；共享待交接文件缺少会话隔离 |
| [Sunwaycoser/codex-context-handoff](https://github.com/Sunwaycoser/codex-context-handoff) | 5 / 2026-11-02 | hook 读取 rollout 的用量/窗口并按阈值提醒，生成可续接文档 | 技能要求用户把提示词复制进新会话，不自动创建并续跑 |
| [xavierchuan/codex-fresh-handoff](https://github.com/xavierchuan/codex-fresh-handoff) | 2 / 2026-09-14 | 调用桌面原生任务管理，支持 review、continue、file-only 模式 | 没有容量事件 hook；continue 需要明确请求，默认 review 会等待确认 |

元数据来源：[timyeou API](https://api.github.com/repos/timyeou1234/context-handoff)、[djhyes API](https://api.github.com/repos/djhyes/context-handoff)、[Sunway API](https://api.github.com/repos/Sunwaycoser/codex-context-handoff)、[xavier API](https://api.github.com/repos/xavierchuan/codex-fresh-handoff)。动态 API 后续数值可能变化，本轮小型快照见 [证据](evidence/2026-11-17/codex-handoff-market-metadata.json)。

### timyeou：最值得先做适配验证的候选

固定源码：`00f4ad1af40ecdcd3bad1c7c9a31423b0fa1b272`。它的 hook 按 session_id 哈希保存状态，在压缩恢复时计数；发生压缩后，后续 UserPromptSubmit 每八轮再次提醒。Windows 命令已有独立定义。hook 本身不完成交接，也不应把仅发生压缩视为立即新建会话的充分条件。详见 [hook](https://github.com/timyeou1234/context-handoff/blob/00f4ad1af40ecdcd3bad1c7c9a31423b0fa1b272/hooks/context_health.py)、[hook 配置](https://github.com/timyeou1234/context-handoff/blob/00f4ad1af40ecdcd3bad1c7c9a31423b0fa1b272/hooks/hooks.json)。

技能定义了授权范围、交接校验、原生新线程、后继回归检查及失败恢复。它是优先候选的依据，但尚不能称为当前机器可直接使用的替代品。尤其应区分脚本中事后 usage 统计与 hook 实时容量触发，二者不能混用作“提前触发已实现”的证据。见 [SKILL](https://github.com/timyeou1234/context-handoff/blob/00f4ad1af40ecdcd3bad1c7c9a31423b0fa1b272/skills/context-handoff/SKILL.md)及[后台来源核查](codex-proactive-handoff-secondary-sources-2026-11-17.md)。

### djhyes：方向直接，但有具体的隔离缺口

固定源码：`a35029596e3f56698d9d74a0d38ae4d091792069`。PreCompact 写同一个 `handoff-pending.json`；Stop 不按调用会话核对，读取后删除该标记。因此两个会话并行时存在错误消费另一会话标记的风险。这是静态代码结论，未做真实宿主复现。见 [PreCompact](https://github.com/djhyes/context-handoff/blob/a35029596e3f56698d9d74a0d38ae4d091792069/hooks/pre_compact_mark_handoff.py)和 [Stop](https://github.com/djhyes/context-handoff/blob/a35029596e3f56698d9d74a0d38ae4d091792069/hooks/stop_trigger_handoff.py)。

其默认数据目录落在用户主目录下；本项目要求数据在 E 盘，采用前必须明确重定向。技能把 hook 触发描述为足够的用户授权，这不能替代真实用户授权；本项目已有授权也应保留实际范围。见 [SKILL](https://github.com/djhyes/context-handoff/blob/a35029596e3f56698d9d74a0d38ae4d091792069/skills/context-handoff/SKILL.md)。不建议原样替换现有实现。

### Sunway 与 xavier：可借鉴不同部分

Sunway 固定源码 `9f883f32099815fffe85fc07c32252c1ae02cd03`，容量检测更接近“接近满时提前处理”；但接续入口仍要求用户复制到新会话。见 [context_check.py](https://github.com/Sunwaycoser/codex-context-handoff/blob/9f883f32099815fffe85fc07c32252c1ae02cd03/plugins/codex-context-handoff/scripts/context_check.py)和 [SKILL](https://github.com/Sunwaycoser/codex-context-handoff/blob/9f883f32099815fffe85fc07c32252c1ae02cd03/plugins/codex-context-handoff/skills/codex-handoff/SKILL.md)。

xavier 固定源码 `e6c726237280a15e19e76e1711d962da36867c2c`，其价值在桌面新任务与清晰的继续/复核模式，仓库没有自动容量监测 hooks。见 [README](https://github.com/xavierchuan/codex-fresh-handoff/blob/e6c726237280a15e19e76e1711d962da36867c2c/README.md)及[源码树](https://github.com/xavierchuan/codex-fresh-handoff/tree/e6c726237280a15e19e76e1711d962da36867c2c)。

## 热门项目为何没有直接作为答案

[oh-my-codex](https://github.com/Yeachan-Heo/oh-my-codex) 在本轮 API 快照为 33,799 Star，2026-11-17 仍有 push，MIT、未归档，确实符合热门且活跃的筛选方向。但它是面向 Codex CLI 的完整编排体系。作者明确把 macOS/Linux + Codex CLI 列为推荐路径，把原生 Windows 和 Codex App 列为支持较少、可能不一致的路径。它的持久状态、恢复和多代理能力不能直接证明已经实现本任务所需的 Windows 桌面新顶层会话交接。

因此不建议为了这一个功能整体引入 OMX。其适合作为运行时设计参考；如果将来转向 CLI 团队编排，才另行评估部署与维护成本。来源：[仓库 API](https://api.github.com/repos/Yeachan-Heo/oh-my-codex)、[README](https://github.com/Yeachan-Heo/oh-my-codex/blob/e7f1dc2d9d46e5cd3701f26e0f31d70e6195a7b2/README.md)。

## 对本项目的建议

1. 不再把“没有现成项目”作为继续自研的理由。先以 timyeou 的固定版本作为最直接上游候选，与现有实现逐项比较。
2. 若候选整体更简洁并通过本机验证，优先适配上游；若只缺提前容量触发，可参考 Sunway 的读取方式补足，但应排除其累计用量估算和定位失败时回落最新会话的路径，避免误判容量或对象。具体疑点见补充核查。不要同时安装多个同名技能和重复 hooks。
3. 保留现有实现的真实测试和已发现缺陷；市场调研不会使[核验报告](context-handoff-verification-2026-11-17.md)中的问题自动消失，也不能证明自研比上游可靠。
4. 后续真正决定替换前，验证 Windows/中文空格路径、E 盘数据目录、两个会话隔离、只创建一次、后继校验、源会话停写及失败恢复。当前这些候选的本机端到端验证均为 `not run`。

本轮仅调研并补正文档，没有安装候选、执行第三方脚本、替换现有技能或调整项目门禁。源码下载及临时核查证据均在 `E:/Codex存储/KEICurator/.tmp/codex-handoff-market-recheck/`。
