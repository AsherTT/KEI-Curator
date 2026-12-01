# Codex 主动交接候选补充核验

日期：2026-11-17；公开 API / 源码取证约 13:07–13:17 UTC。执行者：GPT 调研子代理。仅做公开资料与源码静态核验，未安装、未运行第三方脚本，未创建接续会话；不是 GLM 独立验收。

本报告负责 djhyes/context-handoff 之外的候选。目标是连续四步：容量监测 → 写可验证交接包 → 原生新顶层 Codex 会话 → 自动续跑。提醒、保存笔记、同会话 compaction、CLI 子代理均不能单独证明四步闭环。

## 结论

本次候选中，没有证据同时支持“高关注度、提前容量监测、原生新会话自动续跑、适配本机 Windows 且实测可靠”。最相关的两个项目各有明显缺口：Sunway 实现提前阈值提醒，但明确要求手动新开会话；timyeou 设计了完整新会话交接协议，但自动 hook 只观察压缩事件，没有主动采集 token 使用量。可以借鉴局部设计，不能据此宣称整体替换更稳。证据分别见下文固定源码链接。

较高 Star 的 mattpocock/skills 确有 handoff 技能，但普通版本只写摘要；另一个实验版本启动的是 Claude 后台代理。仓库人气不能转移为某一功能的完成度。[handoff 源码](https://github.com/mattpocock/skills/blob/5863806dd4e15c63174bee4e7515a4256792ecfa/skills/productivity/handoff/SKILL.md)、[claude-handoff 源码](https://github.com/mattpocock/skills/blob/5863806dd4e15c63174bee4e7515a4256792ecfa/skills/in-progress/claude-handoff/SKILL.md)。

## GitHub 维护与许可快照

数据来自对应 GitHub REST API `/repos/{owner}/{repo}` 和 `/commits?per_page=3`；Star 是本次读取时的数值。`pushed_at` 与默认分支实际提交时间分列，避免把非默认分支活动当作功能更新。所有候选 API 均返回 `archived=false`；这只能说明未归档，不能证明稳定、多人维护或持续维护。

| 仓库 / API 一手来源 | Star | pushed_at（UTC） | 默认分支最新实际提交（UTC） | 许可 | 最新 SHA 前缀 |
|---|---:|---|---|---|---|
| [Sunwaycoser/codex-context-handoff](https://api.github.com/repos/Sunwaycoser/codex-context-handoff) | 5 | 2026-11-02 03:35:15 | 2026-11-02 03:30:56 | MIT | `9f883f320998` |
| [timyeou1234/context-handoff](https://api.github.com/repos/timyeou1234/context-handoff) | 2 | 2026-10-15 13:15:44 | 2026-10-15 13:15:38 | MIT | `00f4ad1af40e` |
| [orocoa/codex-handoff](https://api.github.com/repos/orocoa/codex-handoff) | 0 | 2026-11-05 04:30:27 | 2026-11-05 04:30:17 | MIT | `1a1a46d7e500` |
| [coool-labs/coool-agents](https://api.github.com/repos/coool-labs/coool-agents) | 0 | 2026-11-05 17:25:03 | 2026-11-05 17:23:17 | MIT | `dbeb650789d0` |
| [drayline/rootnode-skills](https://api.github.com/repos/drayline/rootnode-skills) | 40 | 2026-11-03 04:21:59 | 2026-11-03 04:21:59 | Apache-2.0，见说明 | `8670edc28025` |
| [mattpocock/skills](https://api.github.com/repos/mattpocock/skills) | 326,413 | 2026-11-17 11:53:34 | 2026-11-12 08:42:38 | MIT | `5863806dd4e1` |
| [hlb7/codex-compact-handoff](https://api.github.com/repos/hlb7/codex-compact-handoff) | 1 | 2026-10-16 05:10:53 | 2026-10-16 05:10:23 | MIT | `ea43d0a18676` |

drayline 的 API 许可识别为 `NOASSERTION`，但仓库 [LICENSE](https://github.com/drayline/rootnode-skills/blob/8670edc280256af4132f2ecdec80923db857b4e0/LICENSE) 和技能前置元数据明确写 Apache-2.0。API 无法识别不等于无许可证；复用仍需保留相应版权与许可文本。

近期提交内容也有区别：Sunway 最新提交修复阈值、rollout 定位、提醒和双宿主部署；timyeou 最新提交处理 usage accounting 与作者的端到端证据；coool 最近三次提交是 continuity 1.4、1.5、1.5.1；mattpocock 最新提交是 software-factory 文案，不能当作 handoff 最近更新的证据。[Sunway 提交](https://github.com/Sunwaycoser/codex-context-handoff/commit/9f883f32099815fffe85fc07c32252c1ae02cd03)、[timyeou 提交](https://github.com/timyeou1234/context-handoff/commit/00f4ad1af40ecdcd3bad1c7c9a31423b0fa1b272)、[coool 提交](https://github.com/coool-labs/coool-agents/commit/dbeb650789d03ee655edbe268ebc235387b801f8)、[mattpocock 提交](https://github.com/mattpocock/skills/commit/5863806dd4e15c63174bee4e7515a4256792ecfa)。

## 重点候选：Sunwaycoser/codex-context-handoff

**源码证实的能力：** `UserPromptSubmit` 与 `PreCompact` 调用 `context_check.py`；读取 session ID、查对应 rollout、读取模型窗口，按默认比例 0.75 计算阈值。已经观察过压缩时，使用上次记录压缩点的 0.9 倍给阈值封顶。阈值检查发生在事件边界，不是流式持续监测。[hooks](https://github.com/Sunwaycoser/codex-context-handoff/blob/9f883f32099815fffe85fc07c32252c1ae02cd03/plugins/codex-context-handoff/hooks/hooks.json)、[context_check.py](https://github.com/Sunwaycoser/codex-context-handoff/blob/9f883f32099815fffe85fc07c32252c1ae02cd03/plugins/codex-context-handoff/scripts/context_check.py)。

**源码证实的交接边界：** SKILL 的 write 第 5 步让用户复制提示词到新会话；continue 第 4 步停下来等用户授权。所谓“归档”是复制 transcript 与 manifest，明确不动原会话文件，不能等同 Codex 宿主的任务归档。因此没有实现用户要的原生自动新建与自动续跑。[SKILL.md](https://github.com/Sunwaycoser/codex-context-handoff/blob/9f883f32099815fffe85fc07c32252c1ae02cd03/plugins/codex-context-handoff/skills/codex-handoff/SKILL.md)。

**应保留的疑点：**

- `estimate_tokens` 优先读取 `last_token_usage.input_tokens`，其次最近三个 `usage.input_tokens` 的最大值；缺失时还会使用累计 `total_token_usage.total_tokens`，最后用文本字符估算。后两种不能当作精确的当前窗口占用。[handoff_lib.py](https://github.com/Sunwaycoser/codex-context-handoff/blob/9f883f32099815fffe85fc07c32252c1ae02cd03/plugins/codex-context-handoff/scripts/handoff_lib.py)。
- 当前 session 定位失败且无 transcript 参数时会回落 `newest_rollout()`，并行会话下存在选错对象的可能。这是代码路径推断，本机未复现。[context_check.py](https://github.com/Sunwaycoser/codex-context-handoff/blob/9f883f32099815fffe85fc07c32252c1ae02cd03/plugins/codex-context-handoff/scripts/context_check.py)。
- hook 的 `hard_block` 仍返回 0，实质是文本指令与可选弹窗，不是可靠强制切换；Windows 弹窗可能等待用户点击，作者代码注释也讨论了 60 秒超时。作者测得的自动压缩点与测试通过数量只属作者环境证据，不能推为所有 Codex 版本的固定参数。[context_check.py](https://github.com/Sunwaycoser/codex-context-handoff/blob/9f883f32099815fffe85fc07c32252c1ae02cd03/plugins/codex-context-handoff/scripts/context_check.py)。
- hooks 使用 `command_windows`；其是否被当前宿主 schema 接受，需要本机与当前官方 schema 核实，静态阅读不能宣布 Windows hook 已可用。[hooks](https://github.com/Sunwaycoser/codex-context-handoff/blob/9f883f32099815fffe85fc07c32252c1ae02cd03/plugins/codex-context-handoff/hooks/hooks.json)。

适合作为“提前阈值解析”的参考，不适合作为已完整自动交接的成品推荐。

## 重点候选：timyeou1234/context-handoff

**源码证实的自动检测：** `SessionStart(source=compact)` 增加该 session 的压缩计数；session ID 经 SHA-256 后分别保存状态。第一次与第三次压缩提醒，发生压缩以后每八个用户轮次再提醒。没有读取 rollout token 用量，也没有 `PreCompact` 提前检测。必须由宿主提供 `PLUGIN_DATA`，未提供时报告自动检测不可用。[hooks.json](https://github.com/timyeou1234/context-handoff/blob/00f4ad1af40ecdcd3bad1c7c9a31423b0fa1b272/hooks/hooks.json)、[context_health.py](https://github.com/timyeou1234/context-handoff/blob/00f4ad1af40ecdcd3bad1c7c9a31423b0fa1b272/hooks/context_health.py)。

**需要精确表述的阈值：** `assess` 确实接受 `--used-tokens` 与 `--context-window`，85% 触发 checkpoint；95% 且至少一个退化信号才成为自动交接候选；或三次压缩加一个退化信号，或两个独立退化信号。默认还有跨交接链 60 分钟冷却。数值由调用方传入，源码存在“计算比例”不能推导出 hook 实现了“自动采集比例”。[context_handoff.py](https://github.com/timyeou1234/context-handoff/blob/00f4ad1af40ecdcd3bad1c7c9a31423b0fa1b272/skills/context-handoff/scripts/context_handoff.py)。

**原生新会话与续跑：** SKILL 明确要求调用宿主新线程能力、把完整校验包内联到初始提示、禁止用携带全历史的 fork 来释放上下文；要求检查工作区、权限、Goal 与目的地 sentinel，成功后从 Next action 继续。若宿主不提供 fresh-thread 能力则输出可复制包并声明未自动切换。该段是代理执行协议，不是 hook 自行创建会话的代码；实际可靠度取决于模型执行和宿主工具。[SKILL.md](https://github.com/timyeou1234/context-handoff/blob/00f4ad1af40ecdcd3bad1c7c9a31423b0fa1b272/skills/context-handoff/SKILL.md)。

**有价值的设计：** 按 session 隔离；区分 creation receipt 与接收成功；把自动归档单独视为授权后的闭合步骤；无法验证接收或 Goal 时保留源会话；不通过修改 Goal 为 complete/blocked 假装停止源会话。这些设计更接近可恢复交接，仍不能证明本机已通过端到端测试。[SKILL.md](https://github.com/timyeou1234/context-handoff/blob/00f4ad1af40ecdcd3bad1c7c9a31423b0fa1b272/skills/context-handoff/SKILL.md)。

适合借鉴校验、会话隔离和失败恢复协议；若用户要求提前按容量自动切换，检测部分仍需补齐或与可信宿主 telemetry 集成。

## 其余候选与排除原因

| 候选 | 源码可以证明什么 | 与目标的差距 |
|---|---|---|
| [orocoa/codex-handoff SKILL](https://github.com/orocoa/codex-handoff/blob/1a1a46d7e5005cf2e500f0856f47fdd65071664c/handoff/SKILL.md) | 显式调用后 `prepare → create_thread → receipt`；内联上下文；`continue_now` 要求同轮续做；不确定结果不得盲目重建 | 明确是显式触发。提醒不授权交接，不是容量到阈值自动交接 |
| [orocoa context_check.py](https://github.com/orocoa/codex-handoff/blob/1a1a46d7e5005cf2e500f0856f47fdd65071664c/handoff/scripts/context_check.py) | 读取本地 `compacted` 记录，仅建议，不能启动/阻塞 | 不是当前 token 比例监测；该脚本直接 import `fcntl`，Windows 适配未经本机验证 |
| [orocoa appserver_dispatch.py](https://github.com/orocoa/codex-handoff/blob/1a1a46d7e5005cf2e500f0856f47fdd65071664c/handoff/scripts/appserver_dispatch.py) | 备用路径用 `codex app-server --stdio`，实际发 `thread/start` 与 `turn/start`，并核对模型/权限/workspace | 这确实比 CLI 子代理更接近新顶层线程，但当前本机未执行；正常路径优先原生工具，失败也不应随意改接口重建 |
| [coool continuity](https://github.com/coool-labs/coool-agents/blob/dbeb650789d03ee655edbe268ebc235387b801f8/skills/continuity/SKILL.md) | 维护 `.agent/CONTINUITY.md`，恢复时核对仓库，保存满足项与仍需验收项 | 明确要求显式 continuity 意图，不能只因长任务触发；是持续 checkpoint 协议，无容量 hook / 新线程创建 |
| [drayline session-handoff](https://github.com/drayline/rootnode-skills/blob/8670edc280256af4132f2ecdec80923db857b4e0/plugins/rootnode-governance/skills/session-handoff/SKILL.md) | Claude 场景的 Markdown continuation document、决策理由、待加载文件与 starter prompt | 不是 Codex 宿主自动续接实现；搜索索引还显示旧目录/XML说明，应以当前固定源码为准 |
| [mattpocock handoff](https://github.com/mattpocock/skills/blob/5863806dd4e15c63174bee4e7515a4256792ecfa/skills/productivity/handoff/SKILL.md) | 生成摘要，保存 OS 临时目录；`disable-model-invocation: true` | 无监测或创建动作；Windows 默认 `%TEMP%` 还需按本项目 E 盘约束调整 |
| [mattpocock claude-handoff](https://github.com/mattpocock/skills/blob/5863806dd4e15c63174bee4e7515a4256792ecfa/skills/in-progress/claude-handoff/SKILL.md) | 摘要后调用 `claude --bg` | Claude 后台代理，不能作为 Codex 原生新顶层会话证据 |
| [hlb7 README](https://github.com/hlb7/codex-compact-handoff/blob/ea43d0a18676dabff4fa13810326f544d8128ac8/README.md) | 作者明确界定：150k 提醒、机械 checkpoint、压缩后提供指针 | 作者明确说不自动开新 chat；POSIX only；其测试声明不等于实测宿主 hook，本机未测 |

## skills.sh 与 codexskills.dev 线索复核

skills.sh 搜索可找到同名 handoff 条目，但名称不能证明满足需求。例如 [paulrberg/dot-agents/codex-handoff](https://www.skills.sh/paulrberg/dot-agents/codex-handoff) 的目录说明指向当前会话内编排，[jakerains/agentskills/codex-handoff](https://www.skills.sh/jakerains/agentskills/codex-handoff) 则指向给既有 Codex 任务排队一条消息。本次只把目录当发现线索，不以其 install 数、摘要、审计徽章作功能或安全结论；未进一步核验这两个仓库源码。

[codexskills.dev/agent-handoff-notes](https://codexskills.dev/skills/codex/agent-handoff-notes/) 页面自称由站点编辑维护，并直接展示 SKILL 正文。正文提供手动更新 notes 的规则与 `SessionStart(resume|compact)` 加载笔记的 shell 示例；没有提前容量采集，也没有创建新会话动作。下载列表只有 `SKILL.md` 与 `agents/openai.yaml`，示例 hook 仍须另配。本次检查页面 HTML 的 GitHub 链接与定向搜索，未找到可确认对应的 GitHub 源仓库，因此其 Star、GitHub 维护记录与发布可追溯性为 **未核实**，不能按成熟高 Star 开源方案推荐。

## 证据、限制与下一步

原始公开元数据、树清单及所读源码保存于 `E:/Codex存储/KEICurator/.tmp/codex-handoff-market-recheck/`。下载仅保存文字，没有执行。部分源码最初读取 main 后以当时 API 返回的 HEAD 固定引用；Sunway 解析库、timyeou assess 及 drayline 当前技能按 SHA 下载。drayline 旧技能路径 HTTP 404，已把该错误下载文件标明无效，实际结论来自 `plugins/rootnode-governance/skills/session-handoff/SKILL.md`。

本次未安装候选、未运行其单测、未验证本机 lifecycle hooks、未量化 token 节省、未测线程交接。作者报告的通过测试数和端到端描述均不冒充本机事实。建议保留当前实现，先对照这些项目补查 session 隔离、真实容量字段、创建结果幂等性与新会话接收验证，再决定是否局部复用；不因找到同名技能立即整体替换。

本报告新增单一归属文件，未改业务实现或既有协作状态；所属调研索引由父代理统一登记，避免并发改写。
