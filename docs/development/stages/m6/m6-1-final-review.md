# M6.1 最终技术复核

2026-11-30。`M6.1/candidate-01` 通过 DeepSeek 独立验收和 GPT 技术复核。工作区、冻结副本及两份报告回执指向同一清单，200 个成员逐文件校验一致。验收范围是已有数据检索与固定证据交付，外部调查和受控获取属于 M6.2。 [实现清单](m6-1-implementation-01.json) · [首报复核](m6-1-codex-review-01.md) · [独立补验报告](m6-1-deepseek-supplement-01.md)

## 原生身份与候选

原生会话 `session-ccab1c7a-7601-4da7-bbf3-20680d660dfb` 执行了两份独立报告。第 2357 条请求头实际为 `trae/deepseek-v4.1-flash`、`xhigh`。第 21 轮结束后，第 22 轮沿该模型配置收到补验请求，Trae 重试记录与独立工具记录均对应同一轮。第 2909 条正式回传补验报告。两份报告的 SHA-256 分别为 `79d6a7234f737c88041a07f60f7a85b9ae8e3fcfde26d8b4bcb4c008aa2c2282` 和 `4d8d7b4041b017e48d8a92e57d1a425c17b9923f3f033859f13a3e3a58ce42f4`。 [首报回执](../../../../.tmp/dsh-native-relay/requests/db4b0fc7-4512-564b-83a9-bc377fb572a4/dsh-receipt.json) · [补验回执](../../../../.tmp/dsh-native-relay/requests/321e70d6-a76a-56a3-8fae-0c4c12ff20a6/dsh-receipt.json)

## 验收结论

| 必测项 | 核实结果 |
| --- | --- |
| `conversation` | 真实对话澄清月份、8 月部分满足、9 月满意、对外用途拦截后恢复。DSH 实际 Enter 提交，10 月无源行，重开后清空原对话并可重新取数。新任务 ID 与旧任务不同。 |
| `evidence` | 同一隔离样本上，PDF、CSV、XLSX、COCO 与直接 M5 查询一致。8 月 CSV 缺值定位于第 3 源行。固定交付的文件内容和 SHA-256 已复算。 |
| `access` | 项目与调用方隔离、用途拦截、撤销授权或来源许可、撤回发布或损坏字节后停止交付均有实测。 |
| `limits` | 实际 API 与 PostgreSQL 集成路径覆盖并发幂等、取消、超时、跨轮预算与耗尽后的 429。测试用可控慢模型触发边界。 |
| `entrypoints` | Portal 和真实父 Agent 分别实跑。7 次 `request_data` 和 1 次 `get_data_task` 由父 Agent 自主选择。固定版本、定位、质量范围和缺口等价，模型用量见首报复核。 |
| `regression` | 独立后端及 M5 定向 22 项通过。`npm run lint`、`npm test`（15 项）和 `npm run build` 均退出 0。独立构建与守护预览所用目录 45 个文件逐字节一致。DSH 和自动浏览器的各自交互均有证据。 |

前端命令和退出码在原生第 2750–2751 条。第 2789、2807、2824、2855 条记录 `bcdp_key` 的 Enter。第 2833 条给出 10 月无结果，第 2845 和 2864 条记录新对话及重新提交。第 2875、2877、2879 条为读取原图的子调用，第 2888–2890 条将实际图片作为 `ptc-mode` 消息交给模型。三个附件摘要与磁盘原图一致。桌面可辨识证据字段、表格和操作按钮，390 CSS 像素下页面无横向溢出，证据在对话区内滚动。原图中的 DeepSeek 输入浮标来自测试工具。 [桌面原图](../../../../.tmp/m6-1-20261130/ds-supplement/shots/ds-sup-06-1440.png) · [窄屏原图](../../../../.tmp/m6-1-20261130/ds-supplement/shots/ds-sup-06-390.png) · [无结果原图](../../../../.tmp/m6-1-20261130/ds-supplement/shots/ds-sup-03-october-empty.png)

补验的 HOLD 预览因到期前未写停止标记而退出 1，保留原始失败。实测对话与请求已记录，守护日志确认独立 schema 回收、public 指纹一致，55433 正常停库，55432 入场和收尾均离线。 [守护日志](../../../../.tmp/m6-1-20261130/browser-3dd8d0d08f42/lifecycle.json) · [HTTP 日志](../../../../.tmp/m6-1-20261130/browser-3dd8d0d08f42/api.log) · [复核取证](../../../../.tmp/m6-1-20261130/final-review/native-dsh-evidence.json)
