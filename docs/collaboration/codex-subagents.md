# Codex 子代理设置

现行要求（2026-11-18）：子 Agent 使用调度时当前主会话实际选择的同一个模型，推理强度默认 **High**。模型跟随当前主会话，推理强度独立固定为 high；不固定某个模型型号。

自动交接创建的是独立主会话，其模型与推理强度均按[交接说明](handoff-automation.md#接续会话的模型与推理强度)继承源会话；两种入口分别设置。

已写入本项目 [.codex/config.toml](../../.codex/config.toml)：`[agents] default_subagent_reasoning_effort = "high"`。不设置子代理默认模型，也不修改顶层主代理模型/强度。该字段由[官方配置参考](https://developers.openai.com/codex/config-reference)和[官方子代理文档](https://developers.openai.com/codex/subagents)支持。

作用域为受信任的本项目。真实全局配置位于 C 盘，按用户 E 盘约束保持只读，因此不宣称其它项目全局生效。新会话读取此项目配置；未验证现有会话热加载。显式调用参数和自定义 agent 文件仍可覆盖默认值，本设置是默认而非锁定。

授权调度子 Agent 时，先按[源会话设置读取方法](../../.agents/skills/context-handoff/references/codex.md#读取源会话的模型与推理强度)确认当前主会话实际模型，显式传入 `model=<当前主会话模型>`、`reasoning_effort="high"`、`fork_turns="none"`，按任务补足上下文。不要省略模型而受其它角色配置影响，也不要全量 fork 继承主代理的推理强度。若工具不支持该模型的 high，说明不兼容，不静默换模型或改强度。本设置不自行授权调用子 Agent，也不改变独立验收规则。

既有配置验证：本机 Codex `0.159.0-alpha.12.1` 使用 `app-server --strict-config` 和实际 `config/read` 验证，没有命令行 effort 覆盖，项目配置层未禁用，返回 `default_subagent_reasoning_effort: "high"`；主代理字段在隔离测试中未设置。仅在 E 盘隔离运行目录补充 trust，不复制凭据或调用模型。真实 C 全局配置前后 SHA256 相同。

验证证据保存于 E 盘本项目 `.tmp/project-subagent-high-verification.json`，复跑脚本为 `.tmp/verify-project-subagent-high.py`。首次命令行 trust 探测被忽略，已另存未受信任层结果；不将字段可解析与项目层已加载混为一谈。此记录不代表 GLM/Deepseek 或其它模型的推理设置。
