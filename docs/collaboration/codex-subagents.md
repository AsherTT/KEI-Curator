# Codex 子代理设置

2026-11-14，用户要求子代理推理默认使用 **High**，不继承主代理推理强度。

已写入本项目 [.codex/config.toml](../../.codex/config.toml)：`[agents] default_subagent_reasoning_effort = "high"`。不设置子代理默认模型，也不修改顶层主代理模型/强度。该字段由[官方配置参考](https://developers.openai.com/codex/config-reference)和[官方子代理文档](https://developers.openai.com/codex/subagents)支持。

作用域为受信任的本项目。真实全局配置位于 C 盘，按用户 E 盘约束保持只读，因此不宣称其它项目全局生效。新会话读取此项目配置；未验证现有会话热加载。显式调用参数和自定义 agent 文件仍可覆盖默认值，本设置是默认而非锁定。

当前会话调度同模型子代理时显式传入 `reasoning_effort="high"`，使用 `fork_turns="none"` 或必要的少量上下文，按任务补足交接信息；避免全量 fork 自动继承主代理强度。本轮配置核查与原型自检两个新子代理已如此启动，不额外改变其模型。

本机 Codex `0.159.0-alpha.12.1` 使用 `app-server --strict-config` 和实际 `config/read` 验证：没有命令行 effort 覆盖，项目配置层未禁用，返回 `default_subagent_reasoning_effort: "high"`；主代理字段在隔离测试中未设置。仅在 E 盘隔离运行目录补充 trust，不复制凭据或调用模型。真实 C 全局配置前后 SHA256 相同。

验证证据保存于 E 盘本项目 `.tmp/project-subagent-high-verification.json`，复跑脚本为 `.tmp/verify-project-subagent-high.py`。首次命令行 trust 探测被忽略，已另存未受信任层结果；不将字段可解析与项目层已加载混为一谈。此记录不代表 GLM/Deepseek 或其它模型的推理设置。
