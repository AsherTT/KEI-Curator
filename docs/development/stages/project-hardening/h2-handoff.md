# H2 状态、上下文与检查入口：独立验收交接

2026-11-17。开发者：GPT（Codex），状态 `awaiting_glm`，GLM 独立验收及其报告复核 `not run`。范围以执行包 [H2](spec.md#h2把协作规则接到状态与检查入口)和本步清单为准；H1 已获用户单项替代验收，M4.2b 仍 `awaiting_glm`。

本步实现状态数据/schema、生成状态页、统一 context/check/update 命令、SessionStart 接口和配置，以及 E 盘隔离行为测试。开发者自检已完成，真实宿主触发仍未执行，不充作 GLM 通过。

GLM 领取时先读[状态操作说明](../../../collaboration/state-workflow.md)、[开发自检](h2-self-check.md)、[当前状态](../../../collaboration/current-state.md)及[角色规则](../../../collaboration/roles-and-workflow.md)。只验证本步脚本，不执行产品数据库测试；保留 55432/55433、demo、产品候选和旧交接技能。

## 固定对象

- 主工作区 `E:/Codex存储/KEICurator`，分支 `codex/m3-processing`，base=head=`1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，dirty/untracked 保留，暂存区未改。
- **H2/candidate-02**：五个实现成员固定于 [h2-implementation-02.json](h2-implementation-02.json)，完整交付固定于[h2-scope.json](h2-scope.json)；先记录两份清单 SHA，再逐项核对。不要只看 HEAD diff 或漏掉 `.codex/hooks.json`。
- 当前 state revision **4**；H2 与 M4.2b 均 `awaiting_glm`。H1 仅本次按用户接受替代收口，不能在 GLM 栏补写 passed。
- 本步完整范围源文件/开发证据快照：`E:/Codex存储/KEICurator/.tmp/project-hardening-h2/candidate-02-r2`；先核对 metadata 记录的范围和证据清单 SHA，再逐成员核对，不覆盖该快照。初次 `candidate-02` 包保留；r2 仅补正自检执行次数汇总，五个实现成员及 revision 4 不变。仓库外审计目录实际 WinError 5，本步采用 E 盘工作区内的小阶段范围快照，原产品候选保留。
- 基线与精确前像：`.tmp/project-hardening-h2/baseline.json`、`before/`；自检过程、日志/摘要、并行研究变化归属见 `.tmp/project-hardening-h2/verification.json`。原 candidate-01 开发清单与状态保留，验收仅用本次 candidate-02。

## 独立执行矩阵

| 面向 | GLM 实际执行与判据 |
|---|---|
| 接手上下文 | context/check 从项目内和外部目录运行；拿到两条任务、实现摘要、spec/交接及合法下一步；数据超上限不能静默截掉门禁 |
| 状态/投影 | schema 版本、字段、引用/摘要、Git 身份/投影漂移均拒绝；render 可恢复投影 |
| 证据 | 缺证据、错候选、未执行必测项/非零退出、未复核均不能 accepted；失败不写原状态 |
| 身份与独立性 | 原开发者、同模型子代理、未核实/错会话身份拒绝；替代 GLM 授权绑定本阶段，不能复用 H1 用户特例 |
| 历史与范围 | 开发历史不删除；matrix/spec/Git 基线不借状态推进改写；未跟踪/删除项验证；换候选回开发态并清空旧结果 |
| 并发与恢复 | 旧 revision 拒绝；两个 CLI 进程同 revision 只有一个成功；活锁不抢；JSON 已提交但投影失败可恢复，不重放旧提案 |
| 真实 hook | 经宿主审核后，记录新增 SessionStart 命令实际触发和模型实际收到的 revision/门禁；startup/resume/compact/fork 按适用事件现场验证，未触发项明确 not run |
| 保全 | 原 handoff handler/技能/账本和产品候选不改；M4.2b 独立门禁保留；验收不自动授权 commit/push |

最小命令（TEMP/TMP 和所有输出在 E 盘，保存自己的日志，不覆盖开发结果）：

```powershell
./scripts/collaboration.ps1 context
./scripts/collaboration.ps1 check
./backend/.venv/Scripts/python.exe -X utf8 -B scripts/collaboration/test_runtime.py
./backend/.venv/Scripts/python.exe -X utf8 -B -m ruff check scripts/collaboration
./backend/.venv/Scripts/python.exe -X utf8 -B -m ruff format --check scripts/collaboration
```

状态转换、错误注入、并发等使用 E 盘隔离 fixture；勿为测拒绝路径改真实 `state.json`。行为测试只在临时 Git fixture 创建空提交，不修改主仓 Git 历史。原始命令/receipt/identity 来源真实性要人工核实，不能照抄 fixture 的 `human_reviewed`。

宿主缺工具或审核条件时先实际确认，按 blocked/not run 区分记录；不得以命令模拟成功冒充桌面触发通过。报告建议 `h2-glm-test-report.md`，记录实际模型/会话、候选清单摘要、命令时间/退出码、日志、前后哈希和未覆盖项，并登记阶段索引。

## 失败恢复与下一步

详见[操作说明](../../../collaboration/state-workflow.md#失败与恢复)。仅撤回本轮时按 H2 前像与范围处理，保留其它任务文件；不要 reset/clean。原交接工具候选的 hook 定义现在因 H2 新增 handler 而变化，旧快照不回写，不能再称整个 hooks.json 与旧工具候选相同；原 handler 内容已单独比对不变。

GLM 实际完成本矩阵后交 GPT 核对报告；失败先修本步并固定增量。通过前不进入 H3，不自动提交/推送，不用 H2 结果替代 M4.2b 产品验收。
