# M6.1 首份独立报告技术复核

2026-11-30。采纳 DeepSeek 对固定候选的后端和双入口实测结果。阶段仍待独立前端工程回归和 DSH 浏览器补验。首份报告及回执保留原字节。 [独立报告](m6-1-independent-test-report.md) · [回传回执](../../../../.tmp/dsh-native-relay/requests/db4b0fc7-4512-564b-83a9-bc377fb572a4/dsh-receipt.json)

## 身份与证据

报告 SHA-256 `79d6a7234f737c88041a07f60f7a85b9ae8e3fcfde26d8b4bcb4c008aa2c2282`。请求、报告、回执与冻结清单匹配。工作区与冻结副本逐文件复算，200 个成员一致。原生会话 `session-ccab1c7a-7601-4da7-bbf3-20680d660dfb` 的 GLM 第 20 轮已中止。第 21 轮请求头第 2357 条实际为 `trae/deepseek-v4.1-flash`，`xhigh`。第 2668 条记录双入口命令实际退出 0，第 2698 条记录同轮正式回传。用户对 M6.1 的替代授权已固定。 [实现清单](m6-1-implementation-01.json) · [用户授权](../../../../.tmp/m6-1-20261130/temporary-deepseek/user-authorization-native.json)

| 必测项 | 技术判断 |
| --- | --- |
| `conversation` | 采纳真实对话的澄清、部分满足、续答、用途拦截和恢复。自动浏览器完整记录五轮，成功的 DSH 手动运行有四次发送，恢复内部用途后仍是 8 月部分满足。9 月续答及其后恢复为满意结果来自独立自动浏览器。 |
| `evidence` | 采纳 PDF、CSV、XLSX 和 COCO 与直接 M5 一致的结果。8 月 CSV 缺值定位于第 3 源行。Playwright 自动运行的固定文件字节、任务结果和 SHA-256 一致。DSH 手动下载另有受控 GET 200，使用该次运行各自的任务和轮次 ID。 |
| `access` | 采纳调用方及项目隔离、改变用途后的阻断和恢复。定向集成测试实际改变授权文件、来源许可、发布状态和文件字节，均有相应交付断言。双入口现场运行另实测了来源撤权后的 409 与结果清空。 |
| `limits` | 采纳定向集成测试。并发同键只产生一个任务。受控慢模型在实际 API 与 PostgreSQL 路径上触发取消、超时与额度耗尽，跨轮状态和 429 均有断言。 |
| `entrypoints` | 采纳独立运行的 Portal 与真实父 Agent 对照。父 Agent 实际选择 7 次 `request_data` 和 1 次 `get_data_task`，两端证据和缺口等价。 |
| `regression` | 采纳后端与 M5 定向 22 项、Chrome 自动交互和实际 `bcdp_*` 交互。前端 lint、单测和构建的独立命令及退出记录尚未出现。第 2587 条 `read_image` 子调用返回一张图，紧接的模型工具结果载入图像元数据。窄屏原图目视和 DSH 键盘提交、开启新对话仍待补证。 |

复算真实模型用量。Portal 共 7 次，3,032 ms，输入 3,809、输出 222 tokens。父模型共 16 次，7,981 ms，输入 33,720、输出 685 tokens。业务入口内的 Curator 共 7 次，3,189 ms，输入 3,808、输出 222 tokens。本机服务的计费字段为空。报告中的 Portal 5 次是 CSV 多轮子集。 [双入口结果](../../../../.tmp/m6-1-20261130/browser-59e42dc5e9ea/comparison.json) · [Portal 原始记录](../../../../.tmp/m6-1-20261130/browser-59e42dc5e9ea/portal.json) · [父 Agent 工具记录](../../../../.tmp/m6-1-20261130/browser-59e42dc5e9ea/parent.json)

四个守护运行均由 `55433/kei_curator_test` 清理本轮 schema，公共表指纹前后一致，55432 的原集群在入场与收尾均离线。首次 DSH 预览因缺停止标记超时退出 1，成功的后续运行和该次失败各自保留。后端 JUnit 22 项无失败、错误或跳过。 [后端 JUnit](../../../../.tmp/m6-1-20261130/suite-847ffafcdad6/pytest.xml) · [失败运行](../../../../.tmp/m6-1-20261130/browser-72e4f153d24c/lifecycle.json) · [成功手动运行](../../../../.tmp/m6-1-20261130/browser-3423e4f7a424/lifecycle.json)

## 补验范围

继续同一冻结候选。补齐前端工程命令、DSH 键盘提交与新对话、无结果反馈和桌面及窄屏实际原图检查。首份报告的其余有效结果直接沿用。原生 DeepSeek 会话已受理补验请求 `321e70d6-a76a-56a3-8fae-0c4c12ff20a6`，第 22 轮收到该请求。 [补验范围](../../../../.tmp/m6-1-20261130/review-01/supplement-scope.md) · [受理回执](../../../../.tmp/dsh-native-relay/requests/321e70d6-a76a-56a3-8fae-0c4c12ff20a6/dsh-admitted.json)
