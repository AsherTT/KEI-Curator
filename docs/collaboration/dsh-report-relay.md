# Codex 与 DSH 测试往返

数据中台由 Codex GPT 开发、自检和复核。冻结候选后，由阶段账本指定的 DSH 测试者执行独立验收。整号大阶段完成独立验收及 Codex 技术复核后，停在用户审核。等待人审期间可继续收发报告和核对证据。Git 操作按各自授权执行。 [角色与交接](roles-and-workflow.md) · [当前任务](current-state.md)

## 派发与回传

- `.agents/dsh-relay.json` 指定 KEICurator 新请求的唯一活动目录 `.tmp/dsh-native-relay/`。该目录的 `route.json` 绑定工作区、已迁移的 DSH 桌面原生存储 `E:/deepseek-Harness/dsh-home`、指定会话和接收报告的 Codex 会话。M5.1 等历史请求按原有目录读取回执。 [活动目录配置](../../.agents/dsh-relay.json) · [报告中转入口](../../.agents/skills/codex-dsh-report-relay/SKILL.md)
- 通过迁移后的 DSH 桌面运行项目接棒组件。宿主心跳 `dsh-handoff/host.json` 应指向同一工作区、活动目录和 E 盘原生存储，并显示报告与接棒通知转发已启用。本机登录链接仅通过标准输入交给中转。 [桌面配置核验](../../.tmp/dsh-native-relay/runtime/desktop-profile-handoff-install.json) · [路由字段](../../.agents/skills/codex-dsh-report-relay/references/setup.md)
- 用 `node .agents/skills/codex-dsh-report-relay/scripts/workflow.mjs sync` 准备请求。`sync --deliver` 检查冻结候选、Spec、角色和实际模型，也检查同一目录的有效宿主心跳及所选会话在 E 盘的原生目录。宿主未就绪时，派发停在送出之前。同一请求保留一份正式受理回执。
- 测试者从持有请求的原生会话运行 `relay.mjs return <请求号> <E盘报告绝对路径>`，保存报告回执。项目宿主复算冻结摘要、报告摘要和实际归属，等 Codex 后继核验完成后向正确会话入队。Codex 核对原生执行者和测试证据。正式受理、报告保存、入队和实际收件各有记录。

## 容量接续

- Codex 沿项目现行容量监测执行。后继用同一运行器验证源包，核对 `target_thread_id` 与实际会话 ID，再把 `source_thread_id`、`successor_thread_id`、`request_id`、`rotation_count`、`verified` 写入同包的 `successor-verification.json`。报告中转沿这些已验证记录找到接收会话。 [Codex 接续流程](handoff-automation.md)
- 测试者每完成一组实测，通过 DSH 接续技能把本轮检查、证据与剩余项保存为 E 盘检查点。已挂载容量插件的 DSH 宿主按实际投影，在安全停点按原工作区、原模型与权限创建后继。后继用同一请求号完成原生接棒核验后继续。 [DSH 宿主接入](../../.agents/skills/dsh-context-handoff/references/host.md)
- DSH 宿主以 80% 容量或原生自动压缩为信号，在原轮空闲且已有同请求检查点时预约后继。后继继承工作区、实际模型、推理强度和权限，须在已完成的原生验证轮产生接棒回执后才能接管。用户主动中止的轮次保持停止。 [DSH 宿主接入](../../.agents/skills/dsh-context-handoff/references/host.md)
- 验证完成后，宿主发送 `[DSH-HANDOFF <请求号>]` 通知，正文包含原会话 ID、新会话 ID 和验证回执。Codex 接棒待核验时保留该通知，每个源会话的同一接棒只入队一次。后继的测试报告等自己的接棒通知入队后再回传。Codex 收到通知后，运行活动目录的 `relay.mjs dsh-route` 核对最新已验证会话，再向该会话派发。

## 2026-11-29 测试会话切换

用户指定 `session-ccab1c7a-7601-4da7-bbf3-20680d660dfb`，由 GLM 暂时接替 DeepSeek 的后续测试。活动路由已更新。E 盘原生日志第 1 轮的最终助手消息和完成事件确认 `glm/glm-5.3-flash`。核对了项目宿主心跳、DSH 目标和 Codex 实际回传会话。M5 既有独立验收执行者为 DeepSeek。 [会话核对记录](../../.tmp/dsh-native-relay/runtime/glm-session-binding-20261129.json)

## 2026-11-28 迁移后入口

用户指定 `session-2c6abcee-305e-417e-9b64-b38941064fe7`。已核对 E 盘原生日志、KEICurator 工作区及 `trae/deepseek-v4.1-flash` 的 `xhigh` 强度。活动路由以此 ID 为起点，交接后沿已验证链解析实际接收会话。已在隔离原生 DSH 宿主验证一次接棒通知和一次报告入队，并核对两条消息都携带同一个后继 ID。 [实际会话绑定](../../.tmp/dsh-native-relay/runtime/desktop-session-binding.json) · [隔离复验](../../.tmp/dsh-handoff-repair-20261127/native-bGDkb7/result.json)

## 2026-11-27 M5.1 续接故障

- 候选 01 原 DSH 会话第 8 轮被用户中止。手动新建的会话能读取原请求和检查点，但原请求仍归正式受理会话，缺少原生接棒回执。实际四次回传被拒，报告随后经本机队列送达。运行中的桌面配置没有项目续接组件。E 盘准备过的补丁和旧宿主记录都无法证明当时的实际桌面已挂载。 [候选 01 核验](../development/stages/m5-1/codex-review-candidate-01-2026-11-27.md) · [原回传尝试](../../.tmp/m51-ds-independent-01/relay-return-attempt.log)
- 候选 02 首份报告在正式受理前尝试回传，当时返回 `Invalid DSH session identity`。该请求使用单独目录，且桌面检查只运行了一次探测。后来同请求完成正式派发和中转收件。当前中转会明确报告受理缺失，并在接棒未验证时拒绝建立新回执。 [候选 02 技术复核](../development/stages/m5-1/codex-review-candidate-02-2026-11-27.md) · [正式收件](../../.tmp/m5-1-20261127/candidate-02/relay/requests/c855d452-bfd9-51eb-8a74-35bcd3158baf/codex-formal-received.json)
- E 盘隔离复现中，原生 DSH 会话已成功接棒，但受限测试会话启动队列命令返回 `EPERM`。现由测试会话保存可信回执，项目宿主负责发送。活动目录统一派发、接续和回传，宿主不可用时派发明确停止。隔离实测使用真实 DSH 宿主和测试模型，容量到达 88,014/100,000 后恢复原请求。Codex 后继待核验时保留报告，通过核验后只向目标发送一次。 [隔离失败记录](../../.tmp/dsh-handoff-repair-20261127/native-f1YZfW/failure.json) · [修复后原生复验](../../.tmp/dsh-handoff-repair-20261127/native-hxcYIj/result.json)
- E 盘专用宿主已在 KEICurator 现场启动并验证挂载和报告转发，探测时可调用模型为零。真实 DeepSeek 需在 E 盘宿主授权后，核对实际模型和工作区再派发。 [实际宿主探测](../../.tmp/dsh-native-relay/runtime/host-preflight.json)
- 22:28 恢复了同一条 E 盘原生会话，宿主由独立本机进程运行。Codex 的接续通知沿原 M5.1 请求留档，同号通知在 E 盘 DSH 原生日志记录一次，并进入第 1 轮。该轮调用 `deepseek-official` 时以 `MISSING_CREDENTIAL` 结束。通过该宿主的「模型」页补齐授权后，从原会话继续生成。正式验收沿用冻结候选的独立派发流程。 [实收与执行记录](../../.tmp/dsh-native-relay/runtime/callback-continuation.json)
- 用户随后明确指定 KEICurator 的现有桌面会话 `session-ed136458-9b4d-4a91-81ea-e5540306a8ea`。Codex 在该会话发送针对原请求 `c855d452-bfd9-51eb-8a74-35bcd3158baf` 的续接确认，DSH 原生日志记录一条输入，第 7 轮实际使用 `trae/deepseek-v4.1-flash` 回复「已接续 KEICurator」，并确认账本后续是 M5.2。续接已有对话时按用户指定的原生 ID 核对实际工作区和原请求，E 盘专用宿主属于独立的会话存储。 [指定会话接续回执](../../.tmp/m5-1-20261127/candidate-02/relay/requests/c855d452-bfd9-51eb-8a74-35bcd3158baf/codex-to-specified-dsh.json)

保留现有原生会话和队列接口。重试沿用稳定请求号，先检查已保存的发送记录和原生收件，再决定是否恢复。参考 [Temporal 的幂等重试](https://github.com/temporalio/documentation/blob/main/docs/best-practices/error-handling.mdx) 与 [Codex 原生会话接口](https://github.com/openai/codex/blob/main/codex-rs/app-server/README.md)。

M4.4 两轮实测沿用用户指定的原生会话 session-82426471-4b54-40cb-94e1-23135878ca1d，实际模型为 WorkBuddy 路线的 deepseek-v4.1-flash。候选 02 完成全量矩阵，候选 03 完成两项修复增量复验。两份报告按原生队列证据回到本项目，整号 M4 已进入人审。 [M4 人工审核材料](../development/stages/m4-4/m4-human-review-2026-11-27.md)
