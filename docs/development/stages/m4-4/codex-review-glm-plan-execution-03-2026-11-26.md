# M4.4 候选 02 第三轮待测计划复核与窄屏回归

2026-11-26，GPT Codex。复核 DeepSeek 对已有桌面证据的确认，补跑候选 02 的窄屏焦点和缺凭据开发回归。M4.4 继续等待 GLM 正式独立验收。[DeepSeek 原报告](deepseek-execution-03-glm-plan-2026-11-25.md) · [GLM 待测报告](glm-test-report-candidate-02-2026-11-25.md)

## 原报告裁定

- 原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e` 第 32 轮的 `deepseek-v4.1-flash` 实际查看了上轮桌面截图并复算 21 条引用。序号 10054 读取回执，10061 查看截图，10069 记录复算，10074 写报告。21 条引用均匹配。本轮属既有证据复核，桌面实测对应上一轮 GPT 开发回归。
- 采纳 TypeScript 参数更正。生成命令使用相对输入 `openapi.json` 和绝对输出 `schema-regen.ts`。所核对的输出摘要及实际退出记录成立。[第二轮复核](codex-review-glm-plan-execution-02-2026-11-25.md)
- 上一轮桌面回归使用受控官方上游。M4.4 另有真实官方 `bpe-2025-summary` 的 Dagster 开发实测，验证了日检查及重启后固定获取。复算原件 93,502 字节，两次 Dagster 运行与检查和导入记录对应。该轮记录的 82 个后端源码路径与当前字节一致。三类真实来源的开发证据均可保留，正式独立轮仍逐来源记录。[真实官方源交接](handoff.md) · [真实 HF 开发验证](codex-supplementary-04-review-candidate-02-2026-11-25.md) · [真实 Roboflow 开发验证](codex-supplementary-05-review-candidate-02-2026-11-25.md)

## 本轮窄屏开发回归

使用已核验的启动入口和新轮次 `gpt-plan03-narrow-01`，由 179 项源摘要吻合的工作区构建 Portal。Playwright 执行候选原有用例「窄屏检查 HF 固定获取与 Roboflow 缺凭据反馈」，视口 390×844。命令退出 0，1 项通过，约 14.3 秒。

- 受控 HF 从页面创建订阅、执行检查并完成固定获取。直达获取详情按 Escape 后，焦点回到关联任务行。当前列表没有对应行时，「返回列表」把焦点移到列表容器。
- Roboflow 缺凭据时，页面明确显示原因，检查按钮禁用。重新打开订阅再用 Escape 时，焦点回到原行。两处页面宽度均通过无横向溢出断言。实际查看缺凭据截图，提示可读，禁用状态清晰。
- 测试源码前后 179 项摘要匹配，55433 已正常停库。保留 Playwright 回执、截图、trace 和服务日志于 E 盘 `.tmp/m44-glm-plan-review-20261125/gpt-plan03-narrow-01/`。本轮复核证据在 `.tmp/m44-glm-plan-exec03-review-20261126/`。

正式独立测试和最终复核均为 `not run`。现有开发实测和历轮补充证据可供定位。GLM 需按待测报告完成独立 DSH 矩阵、三类真实来源和完整 Standards／Spec 审查，再交 GPT 最终复核。[当前任务](../../../collaboration/current-state.md#当前产品任务)
