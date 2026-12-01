# 通用交接技能：范围、自检与固定交接

日期：2026-11-17。实际开发者：GPT（Codex，本接续会话 `01a1e978-833d-7551-8a99-2255d8261203`）。状态：`awaiting_glm`；独立 GLM 验收：`not run`。未调用子代理、未运行 code-review 技能。本记录独立于 M4.2b、H1/H2 和旧交接工具候选，不代表它们的门禁通过。

## 任务与完成条件

用户授权：“那你做成通用的skills，并放入到.agent/skills中”。本步将原 KEI 交接能力变成可拷贝到其它 Codex Git 项目的技能，保存用户指定的单数目录，通过复数目录链接加载；保留去重、身份验证、范围哈希、失败恢复与有限续接链。模型、角色和项目规则留在项目层。完成条件为实际包、项目接入、隔离跨项目测试和可核验固定候选；本步不扩展其它宿主、不创建新产品能力、不提交/推送。

已复用[开源调研](../research/automatic-handoff-options-2026-11-17.md)：活跃的 GSD Core 和 Continuous Claude 可参考，但未核实完整覆盖原生 Codex 桌面自动接续，不整体安装。本步没有复制上游代码或安装依赖。技能发现和 hooks 信任事实增量核对了[官方技能文档](https://learn.chatgpt.com/docs/build-skills)与[官方 Hooks](https://learn.chatgpt.com/docs/hooks)。

## 实际交付与文件归属

- 单一源码：[context-handoff](../../.agent/skills/context-handoff/SKILL.md)，含 UI 元数据、[运行器](../../.agent/skills/context-handoff/scripts/runtime.py)、行为/跨项目测试和[接入参考](../../.agent/skills/context-handoff/references/codex.md)。Python 3.10+ 标准库；冻结身份要求 Git 仓库已有 HEAD。
- Codex 入口：`.agents/skills/context-handoff` 为本机 Junction，指向上述源码。链接解析和内容一致性已实测；当前宿主技能选择器刷新未实测。复制到别的项目后应在新项目重建链接，不能连同绝对 Junction 直接照搬。
- [项目配置](../../.agent/handoff.json) 保留 `.tmp/kei-handoff` 账本、KEI 信号和协作入口；[kei-handoff](../../.agents/skills/kei-handoff/SKILL.md) 仅保留项目补充；`scripts/handoff/runtime.py` 和 `test_runtime.py` 为兼容薄入口。
- `.gitignore` 增加单数技能目录，遵循技能仅本机使用的既有规则。它和本任务新目录、旧交接脚本/技能及专项说明属于本步；H1、产品和 demo 文件未改写。
- `.codex/hooks.json` 只核对、未修改，SHA-256 `f2500621a2b6fddd944d5c7e0a4a1421428838f94ce1745f9d12dc322d57e591`。配置里的旧命令通过薄入口调用唯一核心，不据此推定宿主信任状态。

## 真实续接与兼容事实

本会话修改前实际执行了源交接要求的 `backend/.venv/Scripts/python.exe -X utf8 -B scripts/handoff/runtime.py verify --session 01a1e91e-bd54-7722-a1a7-b0088f4d8ad5`，返回 `verified: true`，随后才接手写入权。源账本保持 `launched`、原 request_id `kei-handoff-4491476f802146fb9e48d82c510faff6`、rotation_count=1 和目标本会话。没有重置账本、续接计数或前驱。未来仍需携带该源 ID 作为本会话的 predecessor。

源包位于 `E:/Codex存储/KEICurator/.tmp/kei-handoff/packets/01a1e91e-bd54-7722-a1a7-b0088f4d8ad5/handoff.md`。该包和旧候选未回写；接手后的授权修改已改变原范围哈希，不能再宣称旧清单等于新实现。

旧实现已真实观察到 PreCompact、压缩恢复后的信号、原生创建后继和后继 verify。这仅证明旧实现的这一次压缩恢复链；没有把它记录为70%提前阈值通过，也没有当作通用版本端到端或独立验收。

## 开发自检

全部命令在本仓执行；Python 使用 `-X utf8 -B`。测试目录、显式 TEMP/TMP、日志和候选均在 E 盘；读取 C 盘已有 Python/技能工具，没有安装或主动创建 C 盘产物。隔离 Git fixture 的提交仅用于临时测试仓库，主仓未提交。

| 检查 | 实际结果 | 覆盖与证据 |
|---|---|---|
| `backend/.venv/Scripts/python.exe -X utf8 -B scripts/handoff/test_runtime.py` | 24 passed | 最近用量、阈值、未知格式、压缩恢复、会话/子代理隔离、冷却、范围/HEAD/摘要漂移、去重、独占锁、配置、前驱限制及显式恢复；`unit-tests.txt` |
| 同 Python 执行 `.agent/skills/context-handoff/scripts/test_portability.py` | 1 场景通过，内含两个独立项目 | 拷贝整个技能到 `project-alpha` 与 `项目 beta 有空格`；无原仓 backend/文档布局，从项目外通过真实 CLI、Git 与 Windows cmd 验证。包括并发 reserve 只成功一次、漂移拒绝、recover 请求校验与一次重试、complete、park/resume、2/3次链与上限；`portability-tests.txt` |
| skill-creator `quick_validate.py` | 新包及兼容技能均 passed | 使用已有 `backend/document-runtime/.venv/Scripts/python.exe`，无新依赖；`integration-checks.json` |
| 单源码链接、旧账本与原 hook 命令 stdin | 7 个集成断言 passed | Junction 同源、hook 定义哈希不变、账本身份/计数保持、原完整配置命令接受 SessionStart JSON 且不创建伪 ledger；同上 JSON 和复现脚本 |

首次回归暴露了无效配置会污染进程内阈值的问题，已改成全部验证后才替换配置；首次空格路径 cmd 测试暴露了测试器的嵌套引号问题，已修正调用并在两个项目重跑通过。新 `recover` 只允许一次显式重试并保留失败请求；已知后继省略前驱会拒绝，避免链路重置。

## 固定候选与下一步

候选：`E:/Codex存储/KEICurator/.tmp/context-handoff-candidates/candidate-01`。原拟写入仓库外 `KEICurator-audits/context-handoff` 时实际遇到 WinError 5 拒绝访问，未提升权限；本步采用 E 盘工作区内的独立小阶段快照，不把仓库外写入记为通过。`source/` 保存本步源码、配置、文档和只读 hook 定义；`manifest.json` 为相对路径/字节数/SHA-256，`metadata.json` 给出 HEAD/分支、清单摘要与状态。技能目录原本忽略，候选已显式纳入，不能只用 git diff 判断范围。`evidence/` 保存上述最终测试日志和集成检查脚本。Junction 不作为源码复制，metadata 单独记录目标。

验收者先校验 metadata 中的 manifest SHA，再逐项比对当前工作文件与候选。后续并发修改不得覆盖本候选；若实现变动，固定新候选，不回写旧清单。本仓 HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，分支 `codex/m3-processing`，含既有产品和 H1 dirty/untracked 改动，均保留。

下一合法动作：未参与本步开发的 GLM 对本候选执行行为/跨项目回归，以及真实宿主触发→创建一次→后继校验/继续→源停止写入；确认角色等待态不创建后继、模型按用户授权、未知结果核对与失败恢复。当前未执行项：新通用版真实宿主端到端、70%提前触发、技能选择器热刷新、其它系统/宿主。以上为 `not run`，不能推断为环境 blocked。

按[角色规则](roles-and-workflow.md#大阶段与小阶段)，开发自检完成即停止进入下一步，等待 GLM 实测及 GPT 报告复核。记录不自动授权提交、推送或进入 H2/M4.2c。当前会话保存并 park，不为等待验收另开后继。
