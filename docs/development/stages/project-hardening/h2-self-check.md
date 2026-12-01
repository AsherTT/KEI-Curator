# H2 开发者自检

2026-11-17。执行者：GPT（Codex，开发会话 `01a1e943-5979-7343-a2c6-cadb29056855`）。范围：[H2 执行包](spec.md#h2把协作规则接到状态与检查入口)。状态：`awaiting_glm`，GLM 独立验收与其报告复核均 `not run`；产品 M4.2b 门禁不变。

## 用户价值与实现

新 Agent 接手只需一个 context 命令获得当前候选、实现摘要、角色、门禁和下一合法动作。真实事实存于 `docs/collaboration/state.json`；状态页由同一模型生成，拒绝手改投影漂移。状态推进检查候选、证据、开发历史、身份核实记录及 revision，而非凭自报模型或报告“通过”两字。

- 复用既有 Pydantic 2.14.3，生成并比对 JSON Schema，无新产品依赖；未知 schema/额外字段/错误类型拒绝。
- 新增 `scripts/collaboration.ps1` 和 `scripts/collaboration/runtime.py`：context、check、render、update、schema 及 SessionStart JSON 接口。状态更新有排他锁、revision 比较和 JSON 原子替换；投影写入失败可重建，不宣称跨文件事务。
- 实现清单包含未跟踪及预期删除成员；纯新增报告不使实现身份变化。更换候选要求新名字、回开发态并清空旧测试/复核；必测矩阵和开发历史不能在推进时删减。
- 接手入口和索引改指向当前状态/操作说明，保留旧状态前像；`.codex/hooks.json` 只追加一个 SessionStart handler，原容量交接 handler、PostToolUse、PreCompact 不变。
- H1 按[用户指定单项替代验收](h1-user-acceptance.md)收口，未冒称 GLM；真实产品 M4.2b 仍为 `awaiting_glm`、GLM `not run`，DS 原开发历史与已完成复测/技术核验保留。

开工先查 GitHub 的 [python-jsonschema](https://github.com/python-jsonschema/jsonschema)、[lychee](https://github.com/lycheeverse/lychee) 及 [Pydantic](https://github.com/pydantic/pydantic)，后者 MIT、页面显示约 29.5k Star。jsonschema 本机后端未安装，选既有 Pydantic 减少依赖。按 [OpenAI 官方 hooks 文档](https://learn.chatgpt.com/docs/hooks)核对 SessionStart matcher/输出形状和上下文上限，没有安装其它编排平台。

## 固定对象

主工作区 `E:/Codex存储/KEICurator`，`codex/m3-processing`，base=head=`1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。H2 开工基线/前像和 Git 状态在 `.tmp/project-hardening-h2/baseline.json`、`before/`、`git-status-before.txt`。只归属本轮范围，不把既有 HEAD diff 当 H2。

最终候选 **H2/candidate-02**，当前状态 revision **4**，实现清单 [h2-implementation-02.json](h2-implementation-02.json) 固定 5 个成员：runtime、行为测试、PowerShell 入口、生成 schema、项目 hook 定义。完整交付范围/前后摘要见[h2-scope.json](h2-scope.json)，报告和运行状态不混入实现清单；范围 JSON 不包含自身摘要。

完整本步源文件与开发证据快照保存在 `E:/Codex存储/KEICurator/.tmp/project-hardening-h2/candidate-02-r2`，metadata 指向各清单摘要；保留全局脏工作区基线摘要和本轮七份共享入口前像。它是本步范围快照，不冒称全仓产品候选。初次 `candidate-02` 范围包保留，r2 仅补正本文件对执行记录汇总的措辞，五个实现成员与 state revision 不变。

原拟写入 `E:/Codex存储/KEICurator-audits/project-hardening/H2/candidate-02`，实际创建父目录时遇到 Windows `PermissionError / WinError 5`，该仓库外落盘未完成；未更改 ACL 或触碰旧产品快照，改用 E 盘工作区内独立范围快照。此限制只针对该写入位置，不冒称整个 H2 测试 blocked。

candidate-01 为本步中间开发清单，保留 `h2-implementation.json` 与 `.tmp/project-hardening-h2/developer-candidate-01/` 的原状态/投影/清单。最后补入 context 中的实现范围路径与摘要后，走正常 update 命令，经 revision 2→3（回开发态、换 candidate-02、清空旧结果）→4（固定新清单、awaiting_glm），日志在 `candidate-transitions.log`。不是 GLM 测试后的修复，也没有覆盖旧产品候选。

## 实际检查

原始输出均在 `E:/Codex存储/KEICurator/.tmp/project-hardening-h2/`；完整链路每次执行 11 条命令，后续文档收尾检查另追加 `git diff --check` 记录。各次完整参数、执行目录、UTC 时间、耗时、退出码和日志摘要都在 `verification.json`，不把命令种类数当执行总次数。Python 使用 `-X utf8 -B`，TEMP/TMP 显式在 E 盘；只读已有 C 盘工具，没有安装或主动创建 C 盘产物。

| 检查 | 实际结果 / 原始证据 |
|---|---|
| 行为测试 | 30 tests / OK，exit 0；`unit-final.log`。全部在 E 盘临时 Git 仓库，fixture 提交仅为测试样本，主仓未提交 |
| Ruff 与格式 | 两项 exit 0；`ruff-final.log`、`format-final.log` |
| 真实状态检查 | `check` exit 0；M4.2b 原 179 个实现逐个通过、H2 五成员匹配、schema 与投影一致；`state-check.log` |
| 跨目录命令 | 从 `E:/Codex存储` 经 PowerShell 入口执行 context，exit 0，返回 revision 4、M4.2b/H2 的候选、实现摘要与下一步；`context-cli.log` |
| SessionStart 接口 | 对 startup/resume/clear/compact/fork，使用 `.codex/hooks.json` 实际 command 经 Windows cmd、stdin JSON 调用，五次 exit 0；输出含两条任务和完整门禁，长度 ≤4500 字符；`hook-*.log` |
| 交接工具保全 | 解析比较原 hook：旧 SessionStart handler、全部 PostToolUse/PreCompact 定义不变；通用技能、运行器、账本不修改 |
| 来源/实现保全 | H2 五实现成员测试前后零漂移；开工基线之外仅本轮范围及已归属的并行研究变化，产品代码、依赖、API/迁移零新增变更 |
| 文档和 Git | 本轮文档及其入链本地文件目标检查无失效，`git diff --check` exit 0；完整计数/并行文件单列见最终 verification |

30 项行为测试涵盖：正常上下文/合法通过；未知 schema；未跟踪实现漂移；新增证据；缺证据不写；旧候选 receipt；开发者自验与同模型子代理；未核实/错会话身份；未执行或失败的必测项；blocked/not run 差别；复核绑定；accepted 不授权 Git；旧 revision；开发历史/身份/矩阵防改写；两个真实 CLI 进程并发仅一个成功；活锁；投影漂移与写入失败恢复；路径逃逸/删除项；hook/长度上限；替代角色授权及跨阶段授权拒绝；换候选清空旧结果。

首轮 28 项通过，补入授权隔离/换候选场景后为 30 项。首轮 Ruff 发现 6 处导入、拼接和风格问题，修正后 lint/format 通过。Windows 初始化写入投影曾使用 CRLF，`git diff --check` 发现；经正式 render 原子字节写入恢复 LF，通过。最终综合检查首轮还发现阶段索引相对路径错误和并行研究变化，已修正导航并按真实归属单列，原 `verification-first.json` 保留；不是产品失败。

最终 source 冻结后的全链路脚本命令：

```powershell
./backend/.venv/Scripts/python.exe -X utf8 -B .tmp/project-hardening-h2/run_checks.py
```

后续只修交接文字/范围索引时，重跑该脚本 `--verify-docs-only`；它核实五成员仍一致并保留原命令执行记录，不把继承的测试写作重新运行。完整 Markdown 语法/浏览器及远程链接不在此静态检查覆盖内。

## 未覆盖与下一步

新 SessionStart handler 的**真实桌面触发、宿主审核、恢复后模型实际读到上下文**为 `not run`；手工命令通过不能替代这些结果。其它 DSH 客户端的启动机制也未验证，可先使用同一 context 命令。脚本不提供模型身份认证，身份/原始日志真实性仍由人工核实；可写的本地文件不构成抗恶意篡改的安全边界。

未运行产品数据库、后端全量、浏览器或性能测试，未连接/清理 55432/55433，未改 demo，未提交/推送/合并。H3/M4.2c 未启动。按[H2 交接](h2-handoff.md)交 GLM 实际独立验收，再由 GPT 核对报告；H1 的用户特例不外推本步。
