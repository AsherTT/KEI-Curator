# 通用 context-handoff 技能核验与修复建议

日期：2026-11-17。执行者：GPT（原评估会话，按用户要求核验通用化结果）。性质：对开发候选的实现、已有报告和必要行为复测；不冒充 GLM 独立验收，不修改产品阶段状态。未运行 code-review 技能或派子代理，未更改被测实现、hook 定义及真实会话账本，未提交、推送或启动产品数据库测试。

## 结论

通用化主体成立，已有测试结果可复现，但当前候选还不宜称为“稳定自动交接已验收”。确认一项文件身份校验缺陷和一项重新授权后的恢复缺口，另有一项账本异常处理建议。建议先修前两项，补齐回归，再完成新版本真实宿主链路验收。

| 项目 | 判断 | 优先级 |
|---|---|---|
| F1：目录链接改指向后，verify 仍通过 | 已用 Windows Junction 与真实 CLI 复现，属于校验缺陷 | P2，验收前修复 |
| F2：三次上限后显式 resume 仍无法继续交接 | 已用真实 CLI 复现，恢复流程未闭合 | P2，补齐重新授权流程 |
| R1：异常历史 JSON 使其它会话 reserve 崩溃 | 已复现，故障诊断与恢复需要改善 | 鲁棒性改进；不据此断言正常账本都会损坏 |
| 新通用版真实宿主自动链路 | 尚未执行，旧版本观察不能覆盖新版本 | 验收缺口 |

## 固定对象及通过项

核验对象为[通用化固定交接](../collaboration/context-handoff-generalization-2026-11-17.md)的 `candidate-01`：

- 路径：`E:/Codex存储/KEICurator/.tmp/context-handoff-candidates/candidate-01`。
- manifest SHA-256：`d1e074c8891d26007e0728023540dd9c174f9a9018116450359bfe7e2b2a44cf`。
- 15 个成员：候选副本和当前工作区逐项校验，复测前后均为 **0 漂移**。
- 分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，保留已有未提交/未跟踪工作。

本轮重跑：

| 命令/检查 | 实际结果 |
|---|---|
| `backend/.venv/Scripts/python.exe -X utf8 -B scripts/handoff/test_runtime.py` | 24 tests，全部通过 |
| 同 Python 执行 `.agent/skills/context-handoff/scripts/test_portability.py` | 1 个测试场景通过，内部包含两个真实 Git 项目，其中一个为中文及空格路径 |
| 已有 document-runtime Python 执行 skill-creator `quick_validate.py .agent/skills/context-handoff` | 通过 |
| Junction 指向和源码布局 | `.agents/skills/context-handoff` 指向 `.agent/skills/context-handoff`，同一份源码 |
| 技能发现 | 本次会话的宿主技能清单已列出 `context-handoff`；这证明本次模型可发现，不等于已操作 UI 技能选择器 |

运行器已移除 KEICurator 路径、特定虚拟环境、固定模型和 GLM 规则的硬编码；本项目补充保留在配置与兼容入口。单一实现、旧账本迁移、显式范围哈希、最近请求用量、并发 reserve 防重和有界重试的方向可保留，无需换框架。

原开源对照的 [GSD Core](https://github.com/open-gsd/gsd-core) 和 [Continuous Claude](https://github.com/parcadei/Continuous-Claude-v3) 页面本轮重新查看；适配分析复用[已有调研](automatic-handoff-options-2026-11-17.md)，未因本次局部缺陷重新安装其它框架。技能链接加载符合[官方技能文档](https://learn.chatgpt.com/docs/build-skills)的支持范围。

## F1：冻结时丢失原始链接路径，导致漂移漏检

位置：[runtime.py](../../.agent/skills/context-handoff/scripts/runtime.py)，`reserve` 第 222～229 行、`verify_state` 第 269～275 行。

当前代码先 `resolve()`，再把解析后的路径作为 `files` 的键。例如用户声明拥有 `active/task.txt`，而 `active` 指向 `version-one`，实际账本只保存 `version-one/task.txt`。交接后 `active` 改指向 `version-two`，验证仍检查旧目标。原路径对应的内容已经变化，`verify` 却返回成功。

本轮隔离复现：

1. 同一个临时 Git 项目中建立 `version-one/task.txt` 与 `version-two/task.txt`，内容分别为 `version one`、`version two`。
2. 建立 Junction `active → version-one`；scope 仅为 `["active/task.txt"]`，执行 reserve。
3. 核对账本中实际记录的键为 `version-one/task.txt`。
4. 保留两个目标目录，将 `active` 重新链接到 `version-two`。
5. 执行真实 CLI `verify`，退出码 **0**，输出 `verified: true`，而读取 `active/task.txt` 已得到 `version two`。

影响：使用目录链接管理源码、当前版本或技能目录的项目，可能在交接时接受错误的工作文件。当前安装采用 Junction，使链接路径属于本项目实际使用方式；本轮没有改动真实安装链接。没有链接且普通文件内容改变的原测试仍能正确拒绝。

最小修复：

- 保留用户提供并规范化后的**逻辑相对路径**，同时记录解析目标与内容哈希。
- verify 重新从逻辑路径解析：确认仍在项目内、目标身份未变化，再比较字节哈希。删除项也检查链接拓扑，不能只比较旧目标。
- 为旧账本保留明确兼容分支。旧数据没有原始链接路径时不能声称具备新校验能力；不要猜测重建或回写旧证据。

回归条件：原链接不变通过；改指向不同内容拒绝；改指向相同字节但不同目标按已声明的身份规则处理；移除链接、改指向项目外拒绝；普通文件与删除项原回归继续通过。

## F2：达到上限后，没有可执行的重新授权续接路径

位置：[runtime.py](../../.agent/skills/context-handoff/scripts/runtime.py)，第 236～242、328～331 行；[技能流程](../../.agent/skills/context-handoff/SKILL.md)第 14、25 行。

技能要求达到三次上限后保存并等待用户继续；等待解除后可以显式 resume。然而脚本的 `resume` 只把状态改回 `monitoring`，reserve 始终用前驱的总 `rotation_count + 1`，没有新的授权额度。因此三次上限触发后，即便用户明确要求再继续一轮，规范路径也无法再次交接。省略前驱会被正确拒绝，删除账本又违反保留历史的规则。

隔离复现：建立第三次交接的已完成前驱 → 第四会话 reserve 被上限拒绝 → park 成功 → 带“用户明确授权继续”原因的 resume 成功 → 携带原前驱再次 reserve，仍以 `Three automatic rotations reached` 失败。

这里的失败前提是**达到硬上限后再次获得用户续接授权**，不影响第一次到第三次的正常自动交接。当前测试只覆盖上限会阻止继续，尚未覆盖重新授权后的完整恢复。

最小修复：

- 保留三次自动续接保护及完整前驱历史。
- 增加一个明确的、由 agent 核对真实用户授权后执行的有限额度续期操作。可以在 `resume` 增加显式续期参数，记录授权依据和累计可用上限；普通 resume 不增加额度。
- 继续按累计 rotation 校验，新增授权只增加有限预算，不清零计数、不删除历史、不将自动 hook 当用户授权。
- 若暂不实现续期，文档应明确给出上限后的人工接手方式和当前无法再自动续接的限制，避免让用户按 resume 操作却一直失败。

回归条件：未重新授权仍拒绝第四次；普通 resume 仍不解锁额度；显式有限续期允许约定次数并保留 lineage；耗尽新额度后再次停止。

## R1：账本目录的异常文件会影响所有新交接

位置：[runtime.py](../../.agent/skills/context-handoff/scripts/runtime.py)，第 232～233 行。

reserve 为查找前驱，一次性解析存储目录所有 `*.json`，并假定每一份都是对象。

本轮复现了两种输入：

- 存储根目录出现一个损坏的旧会话 JSON：无关新会话 reserve 直接抛出 `JSONDecodeError`。
- 将 scope 数组放到存储根目录：其路径通过当前 CLI 的项目内检查，却在前驱扫描中抛出 `AttributeError: 'list' object has no attribute 'get'`。规范技能要求 packet 放在子目录，所以这一分支属于布局误用的诊断问题。

原子写可以降低工具自身产生损坏 JSON 的概率，本轮没有证据证明正常运行会频繁产生此故障。改进重点是明确异常范围与安全恢复，不能简单跳过坏文件：坏文件可能正是必须保留的前驱，静默忽略会削弱次数限制。

建议：校验账本结构和 session ID，出现疑似损坏的会话记录时给出具体文件及可执行恢复方法；保持保守停止，先备份并核实谱系。对非会话文件采用明确命名/子目录隔离，或在 reserve 早期拒绝 packet 与账本混放。不要为了“继续成功”自动删除、清零或略过未知前驱。

## 自动能力及待验边界

1. 当前是 **Codex、已有 HEAD 的 Git 项目、可用原生任务工具**下的可移植包。非 Git、无提交、其它宿主及本机没有登记到可创建任务项目列表的目录，需要明确能力边界。
2. 拷贝 SKILL.md 不会自动安装 hook。其它项目还需复制完整包、配置执行命令并完成宿主要求的信任审核。
3. transcript 是版本敏感接口；官方说明它可能改变。PostToolUse 也不是所有工具调用都会经过，不能保证每次都在70%之前完成切换。[官方 Hooks](https://learn.chatgpt.com/docs/hooks)
4. 旧版本已观察到真实压缩恢复→新会话→verify；本轮没有新建测试会话，也没有改宿主信任状态。因此**新版宿主端到端、70%提前触发均为 not run**。开发者对此的原始披露准确。
5. park 的普通恢复和“达到续接次数上限后的续期”是两类情况。前者已有测试通过；后者为 F2。

修复后应固定新的 candidate-02，重新核验文件/链接身份、正常与失败恢复，再由符合项目角色要求的验收者测试真实宿主事件和唯一后继。当前保留 `awaiting_glm`，本报告不替代独立验收。

## 复测证据与范围保全

所有新产物在 `E:/Codex存储/KEICurator/.tmp/context-handoff-audit-20261117/`：

- [audit.py](../../.tmp/context-handoff-audit-20261117/audit.py)：首次隔离复测脚本，使用独立 fixture，保留现场；再次运行前须使用新的 fixture 目录名，不能覆盖原证据。
- [results.json](../../.tmp/context-handoff-audit-20261117/results.json)：候选前后校验、实际命令和退出码、链接漂移及恢复结果。
- [unit.txt](../../.tmp/context-handoff-audit-20261117/unit.txt)、[portability.txt](../../.tmp/context-handoff-audit-20261117/portability.txt)、[skill_validate.txt](../../.tmp/context-handoff-audit-20261117/skill_validate.txt)：本轮重新执行日志。

临时 Git 提交仅用于审计 fixture。目录链接复现只操作明确位于上述临时目录中的 Junction，两个真实目标均保留。被测15文件、原候选、产品改动、H1记录和真实交接账本未被本次核验改写。
