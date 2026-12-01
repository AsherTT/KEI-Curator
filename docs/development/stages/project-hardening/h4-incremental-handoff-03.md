# H4 candidate-03 独立复验交接

2026-11-18，GPT Codex（`gpt-6.2-sol / max`，会话 `01a1ef29-1b07-7630-be27-74f61da1aa81`）完成开发自检。H4/candidate-03 为 `awaiting_glm`，本候选的独立测试和报告复核均为 `not run`。[H4 Spec](spec.md#h4统一测试入口并保护实例) · [candidate-02 报告复核](h4-codex-review-03.md)

## 固定对象

运行副本为 `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/workspace-03`，冻结源为同级 `candidate-03/source`。分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。目录内的私有配置、依赖和缓存属于本机运行环境。

| 清单 | 成员 | SHA-256 |
|---|---:|---|
| `candidate-03/source-manifest.json` | 192 | `ddcca401e5b08c964c04c2eb70f3fc6e787e37d15dc4b38ead50c0177f057c6c` |
| [实现清单](h4-implementation-03.json) | 21 | `1cea47473ccab52a1d37c3a8c760077156712d5a4458f1d83a97cf124fc455e8` |
| `candidate-03/developer-evidence-manifest.json` | 62 | `9eb7396a0913666b992b8e5cbece5367fb71b9208a74df3a6c3a9698e4c7e094` |

相对 candidate-02 变更四项。迁入 M4.2b/candidate-04 中相同的 HF 实现和 HTTP 测试，新增 CAS 回归并修复 `BlobStore`。共同基线为 H4 起步时的 M4.2b/candidate-03。待应用补丁 `candidate-03/h4-candidate-03.patch` 对照主工作区校验通过，含 19 个成员。HF 两项已在主工作区对应产品候选内。H4 改动目前保存在隔离副本和冻结源。

## 开发自检

| 范围 | 实测结果 | 原始证据位于 `candidate-03/developer-evidence/` |
|---|---|---|
| HF 看门狗 | 旧实现在 `resolve`、`check`、`fetch` 三处误报 `upstream_unavailable`。迁入两份文件后 HTTP 模块 59 项通过。 | `hf-before.*`、`hf-after.*` |
| Windows CAS | 旧实现的正式入口 509 通过、1 例并发导入误拒绝。六线程在本机复现同一文件解析为 `\\?\E:\…`，而存储根为普通路径。修复在路径边界比较时统一盘符和 UNC 的延长前缀，继续使用已解析目标作边界判断、使用原路径读写。六个确定性用例由 3 失败、3 通过变为 6 通过。原并发导入两种模式通过，200 轮六线程的 1,200 次写入均通过，真实越出对象根的目录联接被拒。 | `cas-probe/result.json`、`cas-red.*`、`cas-hf-green.*`、`cas-catalog.*`、`cas-stress.log` |
| 正式 PowerShell 入口 | 在隔离副本执行 `pwsh -NoProfile -File ./scripts/backend.ps1 check`，退出 0。Ruff、87 个文件的格式检查、39 个源文件的 mypy 检查及全部 516 个 pytest 用例通过。先前环境变量清理及 pytest 缓存参数失败的日志保留。 | `backend-check-fixed.*`、`full-target-*.log` |
| Chromium XLSX | Playwright 1.65.0 调用 E 盘固定 Chromium。真实 worker 后从界面核对、发布并点击获取，捕获原生 `download` 事件并保存 23,081 字节 ZIP。ZIP、响应头、发布摘要、清单和两个成员逐项匹配。查看了桌面和窄屏发布截图。 | `browser-retry/playwright.xml`、`browser-check.json`、`browser-ui/` |
| Chromium COCO | 真实 worker 产出缺图硬失败。界面显示阻断和缺图位置，批准与发布按钮禁用，点击驳回返回 201 并显示已记录。旧固定包按钮可用，HTTP 取回复核摘要。查看了硬失败和驳回状态截图。Playwright 完成两项浏览器用例，首轮配置加载错误单独保留。 | `browser-retry/playwright.log`、`browser-check.json`、`browser-ui/` |

测试前后核验了 `127.0.0.1:55433/kei_curator_test`、角色 `kei_m3_audit`、实例 ID `7708048035022225280` 和用途标记 `KEICurator disposable test database v1`。浏览器启动后本地上下文、API 直连与 UI 代理吻合。结束后 `8014`、`5184` 释放，实际取得新租约并退出。CAS 的现象也与 CPython 3.12.10 在核验普通路径时可能保留原前缀的实现相符。路径修复沿用 Python 标准库。[CPython 3.12.10 实现](https://github.com/python/cpython/blob/v3.12.10/Lib/ntpath.py) · [CPython 许可](https://github.com/python/cpython/blob/v3.12.10/LICENSE)

## 独立复验

1. 由未参与 H4 开发的 GLM 核对原生会话和固定清单，测试前后核对成员摘要。按候选后端 README 设置私有 E 盘测试配置，在经核实的 `55433` 持租约实跑 HF 三入口看门狗及 HTTP 模块，CAS 六个边界用例和两项并发导入。按已核实、未变化的对应实现复用 candidate-01/02 的入口、守卫、崩溃恢复、前端静态检查及其它已完成覆盖。[原矩阵](h4-handoff.md#实际独立验收矩阵) · [复用依据](h4-codex-review-03.md)
2. 浏览器验收为必测。确认 `8014`、`5184` 归本轮使用且 UI 代理、API 直连与租约上下文为同一运行 ID。核对 XLSX 和标注运行身份。用 `dsh-browser-cdp` 点击 XLSX「获取派生包」，保留浏览器原生下载事件、正常保存的文件、长度、SHA-256 及清单核对。若仅获得 200 或 Blob，记录实际停在哪一步。
3. 用同一资料的正常 COCO 旧版和缺图新版复验。在 DSH 界面查看缺图定位、批准禁用、点击「驳回本次范围」及记录反馈，核对发布仍禁用。再从派生发布历史实际取得旧固定包并验证摘要。查看桌面和窄屏的按钮、反馈、文字、遮挡与适用的键盘焦点，记录视口、截图和工具调用。
4. 释放自有服务，实际验证新租约，记录各项 `passed`、`failed`、`not run` 或有证据的 `blocked`，交 GPT 复核。整个 H4 的下一动作是独立复验。M4.2b/candidate-04 继续走其独立门禁。[角色规则](../../../collaboration/roles-and-workflow.md#glm--deepseek-的-dsh-浏览器测试) · [当前状态](../../../collaboration/current-state.md)
