# 协作状态与接手命令

H2 提供的状态操作入口。当前产品和维护事实保存在 [state.json](state.json)，[current-state.md](current-state.md) 完全由其生成；角色规范仍见[角色与交接](roles-and-workflow.md)。这里提供命令、证据格式与失败恢复，脚本不执行产品测试或调用其它模型。

## 接手和检查

在主工作区执行（也可从其它目录用脚本绝对路径）：

```powershell
./scripts/collaboration.ps1 context
./scripts/collaboration.ps1 check
```

`context` 输出当前阶段、候选、开发参与者、测试/复核状态、下一合法动作及 spec/交接路径。输出有长度上限；超限报错，保留门禁，不静默截断。`check` 核对 schema、Git 身份、spec/证据摘要、实现成员和状态页。实现清单含未跟踪文件及预期删除项，报告新增不改变实现身份。

复用现有 `backend/.venv` 的 Pydantic 2.14.3，无新依赖。模型和 JSON Schema 来自同一 Python 定义：运行 `schema` 输出 schema，保存为 `docs/collaboration/state.schema.json`；`check` 对照以拒绝两份规则分叉。未知版本、额外字段、类型错误均拒绝。环境缺依赖时核实后报告限制，不能照搬产品清库命令。

## 状态推进

1. 读取当前 `state_revision`，在 E 盘准备状态提案 JSON；revision 恰好加一。任务开发历史只追加，同一已固定任务的 spec/必测矩阵不借推进改写。
2. 记录独立执行者的实际模型/会话、必测项、原始日志及报告摘要；人工核实身份来源后才使用 `human_reviewed`。身份未知保持 `unverified`，不能靠 `--role glm` 通过。
3. 运行 update；脚本先验证全部条件，再在排他锁内比较 revision 并原子替换状态 JSON，随后更新 Markdown 投影。

```powershell
./scripts/collaboration.ps1 update --proposal E:/Codex存储/KEICurator/.tmp/h2-proposal.json --expected-revision 1
```

提案不允许删除当前任务、改写已有 actor 的模型/会话、删开发者或缩减必测矩阵。新阶段迁移须另外固定基线并按授权实施，本 H2 不提供自动创建下个产品阶段。更换已固定实现清单需要回到开发态、换候选名，旧测试/复核清空，不继承旧通过。

测试记录状态为 `not run / blocked / failed / passed`；`blocked` 要有已确认原因和证据。`awaiting_review` 要求独立测试通过；`accepted` 还要求 GPT 技术复核通过并绑定同一测试记录。独立测试者参与本阶段开发或与开发者同模型家族时拒绝；替代 GLM 需显式用户授权证据。验收通过不授予 Git 操作权限。

替代验收授权为单列 JSON：`decision: replace_glm`、明确的 `stage`、`model_family` 及原始用户决定的 `evidence` 引用；不同阶段的授权不互用，人工核实后才登记。

执行 receipt 为 JSON，含 `actor`、`session_id`、`candidate_sha256`、`evidence`（路径/SHA-256 数组）；测试 receipt 再有 `checks`（Spec 必测 ID 到实际命令退出码 0 的映射），复核 receipt 再有 `verdict: passed` 及 `test_receipt_sha256`。证据引用是 `{path, sha256}`，绝对证据限 E 盘项目同级存储区，仓库相对路径不能逃逸。完整示例由隔离测试 fixture 给出，不能把 fixture 当真实验收。

身份核实记录单列 JSON：`actor`、`session_id`、`model_family`、`source`（host_record 或 user_confirmation）和指向实际来源的 `evidence` 引用。脚本验证引用和内部一致性，人工须核实其来源是否真实。**本地可写文件不是身份认证边界**；它不能证明日志内容真实，也不能阻止恶意改写 state/脚本。工具输出不声称已认证模型或覆盖所有宿主。

## 宿主与跨 Agent

项目 `.codex/hooks.json` 增加独立 SessionStart handler，调用同一核心的 `hook` 命令，覆盖 startup/resume/clear/compact/fork。已有 context-handoff 的容量提示与接续处理器保留，H2 不改其技能、runtime 或账本。

```powershell
# 仅为手工重现 JSON 接口，不等于宿主已触发
'{"hook_event_name":"SessionStart","source":"startup"}' | & ./backend/.venv/Scripts/python.exe -X utf8 -B ./scripts/collaboration/runtime.py hook
```

宿主需审核新增命令后才能实际触发；配置存在与手工接口通过不代表新会话已自动收到上下文。按[官方 hooks 文档](https://learn.chatgpt.com/docs/hooks)核对 SessionStart 输出形状。已找回 Codex compact 真实注入记录，执行来源与未覆盖事件见 [H2 最终复核](../development/stages/project-hardening/h2-codex-review-03.md)；DSH 缺桥接仍受阻。不支持 hook 的客户端可运行同一 `context` 命令，仍按当前实际角色领取任务。

## 失败与恢复

- 校验失败、旧 revision 或锁冲突：原状态不变，保留提案和错误，重读状态后处理。
- 进程在 JSON 写入前退出：保留旧状态；JSON 原子替换后、Markdown 写入前失败：JSON 为权威，运行 `render --write` 恢复投影，不重放旧 revision。两个文件不宣称跨文件原子事务。
- `.tmp/collaboration/state.lock` 遗留：先确认写入 PID 已退出、保存锁和账本证据，再人工移走遗留锁。活锁不按年龄删除。
- 实现或 spec 漂移：记录差异，固定新候选；旧证据保留，不能更新旧清单来掩盖变化。
- 局部回退：以 H2 前像和本轮范围处理，保留其它任务改动。若需停止新 handler，仅停本次新增命令，保留原交接 hook。

开源检查已先核对 [Pydantic](https://github.com/pydantic/pydantic)（MIT、约 29.5k Star）和 [python-jsonschema](https://github.com/python-jsonschema/jsonschema)；后者本机后端环境未安装。选用既有 Pydantic 生成/校验 schema，减少新依赖。Star 与官方能力不能替代本项目实测。
