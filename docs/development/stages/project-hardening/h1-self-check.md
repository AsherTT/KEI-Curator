# H1 文档整理：开发者自检

日期：2026-11-17。执行者：GPT（Codex；用户指定的 GPT-6.1 Sol 执行会话）。职责：H1 文档开发与自检。状态：`awaiting_glm`；GLM 实测 `not run`，GPT 对独立报告的复核 `not run`。本记录不是产品测试或独立验收。

## 对象与改动

- 主工作区 `E:/Codex存储/KEICurator`，分支 `codex/m3-processing`，base=head=`1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。既有未提交与未跟踪实现保留；以本轮前像而非 HEAD diff 归属增量。
- 根 AGENTS 保留长期要求、接手顺序、关键边界及按需指针；current-state 保留产品卡，并单列 H1 维护状态。角色文档保留稳定规则和切换机制。
- 修正平台设计、路线、功能地图、前端 README 的过期当前状态和职责；根 README/PRODUCT/progress 通过指针查当前任务，保留产品范围及历史验收事实。
- 修正三份 M3 报告的 10 处导航，保留报告正文结论和署名；六份完整历史前像及[迁移表](h1-migration-map.md)保存来路。更新必要索引，阶段总索引仅追加 H1。
- 按需交接指针预留于 AGENTS；其技能与自动工具属于原评估会话，H1 不修改或验收。

## 开源检查与实现取舍

开工先搜索 GitHub 的文档与链接检查方案，并复核既有[一手来源快照](../../../research/architecture-collaboration-sources-2026-11-17.md#github-维护与许可快照)：lychee 4,139 Star、2026-11-16 推送，markdownlint-cli2 981 Star、同日推送，许可与采用边界按来源原文理解。搜索结果中的 [lychee 仓库](https://github.com/lycheeverse/lychee)支持本地链接检查；这些数值是快照，不是生产可靠性评分。

本步不安装工具或改变依赖，复用现有 Python 标准库做本轮限定静态检查；脚本和原始输出留 E 盘，不接入永久门禁。稳定工具接入与结构化状态留后续维护步，不把临时检查器称为完整 Markdown 解析器。

## 实际检查与证据

全部原始记录位于 `E:/Codex存储/KEICurator/.tmp/project-hardening-h1/`。初轮命令、退出码、时间、分支及哈希由 `verify.py` 写入各轮 JSON / 日志；四轮原始结果均保留。当前文书修正的验证使用 `verify-correction-01.py` 和 `correction-01-check.json` / `.log`，文件清单见[h1-scope.json](h1-scope.json)。该清单不包含自身摘要，避免循环冻结。

| 检查 | 结果与证据 |
|---|---|
| 开工身份与完整范围 | 基线记录 1096 个 Git 已跟踪/未忽略未跟踪文件的哈希；`baseline.json`、`git-status-before.txt` 及 17 份精确前像。Git 警告一个旧 pytest-cache 目录不可读，不视为已覆盖该缓存 |
| 当前事实与门禁 | M4.2b 保持 `awaiting_glm`、GLM `not run`、DS 原开发者身份及 GPT 修复/技术复核；H1 状态独立，不启动 H2/M4.2c |
| 迁移保全 | 六份归档与精确前像按“添加历史提示 + 重定位相对导航”比对；原阶段候选不回写；三份报告差异限于已列 10 处导航 |
| 本地链接与标题锚点 | 扫描本轮 Markdown 出链及项目 Markdown 指向本轮文件的入链；结果、计数与本机技能依赖见 `verification.json`。跨平台可达性不外推 |
| 文档结构与过期状态 | 检查本轮文件的唯一一级标题、标题递进、围栏语言和闭合、表格列数、新增列表空行及明确列出的过期短句；归档不重写历史语境 |
| 产品实现保全 | 按开工基线重算全部非 Markdown 项目文件，另对新文件列表检查：H1 零新增产品变更。并行原会话 handoff 工具变动另列，不能记为 H1 成果 |
| Git / 文件状态 | `git diff --check`；当前 HEAD/分支不变；前后 Git 状态及 H1 文件前后哈希均留证。HEAD diff 包含原有产品修改，不能归到 H1 |

初轮结果以各轮原始记录为准，当前修正以 `correction-01-check.json` 为准；若存在未解决项，不因本表列出检查就宣称通过。历史仓库外元数据只核实存在，不把它写成候选完整性复验。排除网络链接、忽略目录中的历史二进制/缓存与冻结候选全量成员；本机技能在他机需按来源另行准备。

实际执行命令（均在主工作区，TEMP/TMP 显式设为 E 盘，Python 使用 `-B`）：

```powershell
python -B .tmp/project-hardening-h1/verify.py --freeze --output verification-first
python -B .tmp/project-hardening-h1/verify.py --output verification-second
# 第三次执行，输出当时为 verification.json / .log。
python -B .tmp/project-hardening-h1/verify.py --freeze
# 补 AGENTS 短指针前，将第三次结果复制为 verification-before-pointer.json / .log 保留。
# 第四次执行与第三次使用相同命令，补指针后的结果仍写 verification.json / .log。
python -B .tmp/project-hardening-h1/verify.py --freeze
```

初轮实际运行四次，全部 exit 0、failures 为空；`verification-before-pointer` 是第三次结果的保留副本名称，未使用该名称另跑一次，也不是第五轮。旧记录如下（时间 UTC，摘要为前缀，完整值在 JSON）：

| 实际执行 | 结果文件 | 时间 | 本地引用 | 范围清单摘要 |
|---|---|---|---:|---|
| 第一次 | `verification-first` | 2026-11-17 11:36:33 | 635 | `ca8df1ae…` |
| 第二次 | `verification-second` | 2026-11-17 11:37:08 | 635 | `ca8df1ae…` |
| 第三次 | `verification-before-pointer`（原输出的保留副本） | 2026-11-17 11:38:04 | 635 | `ced3c7a7…` |
| 第四次 | `verification` | 2026-11-17 11:47:44 | 637 | `f90c5f37…` |

第三次到第四次的范围摘要变化来自 AGENTS 增加 2 处可点击链接及工具验收边界说明、自检补记这次派发；不是产品实现变化。四次均有 132 处入链、148 处归档出链。第一次检查器尚未加入六份归档自动比对；该项从第二次开始实际执行，后续三轮六份归档和三份报告正文保全均通过。

初轮清单含 26 份 Markdown，另有范围 JSON 自身，共 27 份；17 份修改和 9 份新增，其中 6 份归档属于该 9 份新增，不能重复相加。当前文书修正另增[核验报告裁定](h1-codex-review-01.md)，范围更新为 27 份 Markdown 加范围 JSON 自身，共 28 份；旧清单和修改前像保存在 `correction-01/before/`，没有覆盖冻结候选。

本次文书修正的辅助检查命令：

```powershell
python -B .tmp/project-hardening-h1/verify-correction-01.py --freeze --output correction-01-check
```

新脚本从原检查器复制，保留旧文件及摘要；新增报告纳入范围，并按实际归属单列并行交接工具、只读核验报告和 `.gitignore` 变化，不将其计为 H1 产品修改。结果另存，不覆盖四轮旧证据。

本次修正首轮检查返回 exit 1，原因是发现了 H1 外新增的 `m4-2b/a-line-verification-2026-11-17.md`；读取确认其为另一条线的只读前置核对后单列归属，再复验。首轮失败 JSON/日志另存 `correction-01-check-first`，没有删除该结果或将其算作产品失败。

首轮入口大小实测：AGENTS 从 10,663 降为 4,067 字节；current-state 从 31,136 降为 4,436 字节（均按本轮开工前像，而非旧评估快照）。后续 AGENTS 短指针补充以最终范围清单为准。当前卡仍保留产品开发/实测/复核身份和下一合法动作。手工阅读已核对任务入口的一跳/两跳导航；未做跨客户端自动加载探针。

原评估会话的 `.agents/skills/kei-handoff/SKILL.md` 与 `docs/collaboration/handoff-automation.md` 首轮检查时尚未出现。收到派发补充后已实际读取两文件及 `execution-dispatch.md`，将 AGENTS 预留指针补为可点击链接，并再次冻结 H1 范围和检查导航。原会话报告工具 17 项开发测试通过、项目 hook 文件已安装；H1 未复跑这些测试，宿主信任审核、真实自动续接全链路和 GLM 独立验收均 `not run`，不写作已启用或已验收能力。工具文件不属于 H1 修改范围，最终并行文件状态另见原始清单。

## 未覆盖与下一合法动作

未执行产品数据库、浏览器、后端测试、性能测试或全库格式化；未验证 GLM/DSH 环境与 handoff 宿主自动触发。未运行 `scripts/backend.ps1 check`、未连接或清理 55432/55433、未修改 demo、未提交/推送/合并。

GLM 按[H1 交接](h1-handoff.md)实际核对文档和证据，再交 GPT 复核报告；H1 通过前不进入 H2。产品 M4.2b 独立验收仍按其固定交接执行，两条门禁不互相替代。
