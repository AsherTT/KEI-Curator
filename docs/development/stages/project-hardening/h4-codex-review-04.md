# H4 candidate-03 独立测试复核

2026-11-19，GPT Codex 复核 GLM 的 [原始报告](h4-candidate-03-independent-test-2026-11-19.md) 与 [固定交接](h4-incremental-handoff-03.md)。**H4/candidate-03 仍为 `awaiting_glm`。** GLM 的 XLSX 原生下载和 COCO 缺图驳回分别有实测。固定交接要求同一 COCO 资产的新旧版本，原生记录中的两次下载均指向同一个 XLSX 发布，COCO 同资产旧包项记 `not run`。

## 已采纳的证据

| 项目 | 复核结果 |
|---|---|
| 候选及角色 | 冻结源与运行副本各 192/192，21 项实现和 62 项开发证据均匹配；c02 的 17 项实现摘要仍匹配。DSH 会话 `e098668b-d633-4038-9ae5-e4088eda5ebe` 实际模型 GLM-5.3-Flash，未参与 H4 开发。原生嵌套记录核实 `dsh-browser-cdp` 的实际调用，本机插件包版本 1.9.51。 |
| 回归及正式入口 | HF 三入口旧实现 3 失败、c03 3 通过。Windows CAS 旧实现 3 失败 3 通过、c03 6 通过，真实并发导入 2 通过。候选 `backend.ps1 check` 退出码 0，Ruff、87 文件格式、39 源文件 mypy、516 个测试通过。结束后实际取得新租约。 |
| XLSX | DSH 初次 UI 入队及 worker 成功对应 `e489c876…`。服务中断后 API 重建 `2aed2020…`，随后用 DSH 勾选 17 项、记录核对、发布并原生下载。原生序号 1078 和 1471 的文件都绑定发布 `ee44b9e3…`。两份 ZIP 均为 23,050 字节，SHA-256 `820cf10f8638deb1b83d6acaf7c5679bc0ad29e7b4e32118e4264a716133357a`，manifest 与每个产物摘要匹配。窄屏历史与键盘焦点可查。 |
| COCO 缺图 | 正确 split 的任务 `acab81ca…`、尝试 `392b9e02…` 显示 `image.missing`。原生记录 1413 确认禁批，1451 确认驳回反馈，发布 API 返回 409。原桌面重拍选中了早先声明错误的任务 `2d686d6d…`，正确缺图任务的桌面关键状态截图随补验补齐。 |

正式入口回执中的脚本摘要取自启动器的工作目录，落到了主工作区同名文件（`b8bb1bfc…`）。原生序号 222 的调用与 `glm-c03-run.py` 确认子进程使用 `cwd=WORK`，即候选 `workspace-03`，其脚本摘要为 `f4208396…`。采纳实际运行和退出记录，保留原回执；两份摘要及启动器摘要记在 `verification.json`。

## GPT 针对性自检

复用项目的 [Playwright](https://github.com/microsoft/playwright) COCO 用例，在隔离副本外置测试中把旧包 HTTP 探测扩展到点击「获取派生包」、监听浏览器下载事件、落盘和核对 ZIP。Chromium 实跑 **1/1**。同一个资产 `91392622…` 的 v1 `coco-truth.zip` 完成固定发布 `b9627f24…`，v2 `coco-missing-image.zip` 经真实 worker 检出缺图。UI 禁批、驳回后发布仍禁用；在 v2 页面从该资产历史下载 v1 ZIP，manifest 指向同一资产与 v1，成员长度和摘要逐项吻合。旧包 9,543 字节，SHA-256 `982bc211ceb4ba63ef12f53c5772529d0362c7d97beb81c2198fad6e6d587a84`。1440px 与 500px 截图显示旧发布仍可获取。

测试日志在 `.tmp/project-hardening-h4/report-review-04/coco-browser-03/`，复核索引在同级 `host-execution.json` 与 `verification.json`，浏览器 ZIP、截图和版本身份见 `workspace-03/.tmp/h4-review-04/evidence/run-8i2uLd/`。第一轮测试准备因产物目录超出运行副本被前置检查拦下，第二轮因隔离实例离线停止。核对磁盘实例 ID、端口和运行进程后，仅启动 `127.0.0.1:55433/kei_curator_test`；只读前检确认用途标记、零占用，复跑结束释放 8014/5184、取得新租约并停回原先离线状态。GPT 执行记录归入开发自检；固定候选和原 GLM 报告未改写。

## GLM 指定补验

1. 在同一固定候选中先给一个 COCO 资产导入并发布 v1 `coco-truth.zip`，记录资产、输入版本、发布 ID 和摘要。按 [固定交接](h4-incremental-handoff-03.md#独立复验) 核实测试实例、运行身份与租约。PG 离线时先核实隔离实例 ID，再按既有 `127.0.0.1:55433` 启动方式恢复。
2. 对同一资产导入 v2 `coco-missing-image.zip` 并运行 `detection-package`。使用 `m3-4/truth.json` 的 `coco_splits` 映射。指定 DSH 环境中查看正确任务的缺图位置、禁批、驳回反馈和发布按钮状态，保存桌面和窄屏对应视图并实际查看。
3. 保持 v2 为当前任务，从同资产发布历史点击 v1「获取派生包」，留存原生下载事件、ZIP、manifest 及摘要，并将 manifest 的资产 ID 和 v1 输入版本与当前 v2 对照。补验完成后交 GPT 复核。当前未发现需修改 H4 产品代码的缺陷，H5 在本项独立补验及复核通过后开始。
