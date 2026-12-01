# H2 补充报告最终技术复核

2026-11-18；GPT / Codex，源会话 `01a1e943-5979-7343-a2c6-cadb29056855`。复核对象为 [GLM 补充报告](h2-glm-supplement-01.md)与 H2/candidate-02。原报告、候选和历史失败裁定均保留。

## 裁定

H2 的本地状态机制、独立脚本测试与 **Codex 的实际上下文注入**满足本步范围，可以收口并进入 H3。这里没有把 DSH 的 blocked 改成成功：DSH 自动注入仍受阻，需手动运行 `scripts/collaboration.ps1 context`。H2 不承诺所有宿主均自动接入。

依据是 GLM 的独立执行证据与另行找回的 Codex 原生事件记录共同闭环，而非接受“7/8 通过即可豁免最后一项”。Codex 事件发生在 GPT 开发会话；其证据由本轮 GPT 核对，**不记作 GLM 在桌面亲自触发**。GLM 实际执行的是状态/错误/恢复测试及 hook 输入输出协议。本步无需为缺桥接的另一宿主安装全局插件或修改信任设置。

| 项目 | 结论与依据 |
|---|---|
| 固定对象 | 五实现逐文件 SHA 与 `h2-implementation-02.json` 一致；独立证据清单的 8 个成员 SHA/字节数全部一致。原清单不回写。 |
| 独立执行者 | DSH 原生模型消息记录为 **GLM-5.3-Flash**，会话 `87b3b297-e89b-42b9-87f7-a894d11060ac`；H2 补验区段 64 条模型消息均一致。报告自称 DeepSeek 属身份误记，宿主品牌不等于模型家族。 |
| 用户指定 | 找回该原生会话中的结构化选择，用户确实选了“本会话继续验收”。选项自身误写 DeepSeek；按实际 GLM 路由登记默认验收角色，不复用 H1 特例，也不需要再次询问同一授权。 |
| 脚本及门禁 | 五命令成功，30 项行为测试通过；专门门禁以本轮 verbose 单元断言为准，原 gate-matrix 五条 schema 拒绝不升级为业务分支实测。 |
| Codex 实机 | 原生 rollout 第 654 行发生 compact，第 661 行收到 developer 上下文。文本与冻结 revision 4 的 `context()` 输出逐字一致，包含两任务、候选摘要、门禁和下一动作；文本 SHA `c7a3d6a56c1d49ae40bb4e5784265374c8df3374b9fe9a4f3a8e8f12eebd9531`。对应 runtime/hooks 定义与当前候选一致。 |
| DSH 实机 | 采纳本轮阻塞诊断的环境边界；不将其外推到具有原生项目 hook 支持的 Codex。未接桥接的 DSH 仍只能走手动 context 入口。 |
| revision 差异 | 独立报告对应 revision 6；当前 revision 7 仅增加 M4.2b 交接说明。H2 五实现和 H2 任务未变，已有测试仍对应同一候选。 |
| 编码疑点 | GPT 按原 PowerShell 5.1 调用方式定向复现，输出与直接 Python 的 UTF-8 字节一致；不改 wrapper。独立 context.log 的乱码保留为日志捕获问题，不称产品输出已损坏。 |

## 真实宿主覆盖边界

| 宿主/事件 | 实际记录 |
|---|---|
| Codex compact | 实际触发并收到上下文；原生开发会话记录，GPT 本轮核实 |
| Codex startup/resume/clear/fork | 本轮未分别现场触发，`not run`；不能从 compact 推导为全部通过 |
| Codex 审核 | 已存在的真实注入说明该历史执行可运行；没有操作信任库，也不宣称当前每条 hook 都获审核 |
| DSH startup/resume 与审核 | `blocked`，本轮 GLM 确认缺桥接/接线；未修复该宿主 |
| DSH compact/clear/fork | `not run`，本轮宿主能力限制；不以手工协议冒充桌面事件 |

Codex 官方说明支持项目 `.codex/hooks.json` 和 SessionStart；非托管 hook 要由宿主审核。来源：[Codex hooks](https://learn.chatgpt.com/docs/hooks)。本次验收依据实际事件而非配置存在，不绕过审核。

## 证据与状态落位

本轮审核证据：`E:/Codex存储/KEICurator/.tmp/project-hardening-h2/report-review-03/`：

- `input-verification.json`：五实现与 8 个独立证据成员核对。
- `dsh-h2-executor-host-record.json`：原生会话、模型、执行关联、用户原始问答摘录；不含凭据。
- `glm-command-events.json`、`glm-hook-events.json`：独立原生命令与相关结果；两次缺/错 stdin 的失败也保留，不采纳管道 `head` 造成的假 `EXIT=0`。有效协议输出对应 seq 3310/3311，不能称其为真实桌面触发。
- `codex-local-record-inspection.json`、`codex-actual-compact-context.json`：真实压缩事件、developer 消息及冻结内容一致性。
- `powershell51-reproduction.json` 和两份 `.bin`：GPT 定向编码复现。
- 原始独立证据：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/h2/`，8 成员另加 manifest，共 9 文件；原报告“8 文件含清单”计数有误。

新增身份、测试、复核 receipt 明确分开独立执行与本轮原生宿主证据审核。`session-start` 的独立执行记录仅代表协议测试成功；真实 Codex 事件来源单列在 receipt 中，不篡改执行者。身份来源采用实际宿主记录与用户指定会话的交叉核实，不把任意角色字符串视为认证。

H2 状态按正式 update 提案推进至 accepted；原失败 receipt 保留。M4.2b 任务及 179 个冻结实现保持原样，仍等待未参与开发的 GLM 独立验收。H3 涉及相同 backend 文件，必须在 E 盘隔离副本中开发，禁止覆盖 candidate-03。

下一维护步骤见 [H3 交接](h3-handoff.md)。提交、推送、合并、部署未获授权。
