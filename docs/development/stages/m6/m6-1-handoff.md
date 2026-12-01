# M6.1 候选与独立验收交接

2026-11-30。按用户要求从 M-UX.3 已验收的工作区继续，认领 M6.1。先实现两种入口共用的已有数据检索和证据服务。已有对话原型及隔离模型验证见 M6 总 Spec。正式候选及实测证据在自检后固定。

r167 已接上 M5 的文档引用、CSV／XLSX 固定查询和 COCO 范围。实际覆盖月份与源行条件、必需字段空值、对外用途授权、许可撤销及重开时的固定摘要。受守护的测试库中 Curator 与 M5 定向回归 17 项通过，Ruff 和类型检查通过。当前继续接同一 API 的任务、调用方和运行边界，随后实测两种入口。

[定向回归及数据库收尾](../../../../.tmp/m6-1-20261130/suite-15e3eb8c7553/lifecycle.json)

[本步 Spec](m6-1-spec.md) · [上一阶段最终复核](../operations-ux/m-ux-3-final-review.md)

## 固定范围

`M6.1/candidate-01` 实现 Portal 对话和业务 Agent 共用的取数任务。自然语言更新任务条件，查询复用 M5，业务服务检查项目、调用方、用途、来源许可、发布与完整性。任务轮次保存在 PostgreSQL。每任务允许 12 轮和 8 次模型调用，每轮限时 60 秒。当前轮以同一步号重试，续答后旧步号及旧证据下载失效。直接 M5 接口继续服务单次固定查询。

Portal 沿用用户要求继续开发时的多轮对话方向和现有银墨灰工作台。首页示例与阶段原型保留各自入口。固定候选、当前角色及回传对象从协作账本读取。 [原型](../../../../design-demos/m6-curator/index.html) · [实现清单](m6-1-implementation-01.json) · [当前状态](../../../collaboration/current-state.md)

2026-11-30 开发自检结束。开发者为 Codex GPT-6.2-Sol 的两次连续会话。清单固定 200 个文件，32 项实现变更，SHA-256 `6ea475cf46adbc31fb9711c4f7c8e9cfca8f6990e66068a7d869db0096854533`。GLM 独立实测和 GPT 报告复核等待本候选的原始结果。 [自检证据清单](../../../../.tmp/m6-1-20261130/candidate-01/developer-evidence.json)

| 检查 | 开发实测 | 原始证据 |
| --- | --- | --- |
| 后端与迁移 | 604 项通过。Ruff、格式和 mypy 通过。固定证据实测撤权、撤回、损坏、隔离、幂等、取消、超时和共享预算。 | [JUnit](../../../../.tmp/m6-1-20261130/full-d98e3012ab2c/pytest.xml) · [守护记录](../../../../.tmp/m6-1-20261130/full-d98e3012ab2c/lifecycle.json) |
| Portal | Chrome 158 在 1440、390 和 320 像素宽度实测。覆盖查缺、续答、切换用途、下载校验、刷新恢复和新对话。JavaScript 页面异常为零，控制台只有站点图标请求 404。 | [浏览器记录](../../../../.tmp/m6-1-20261130/browser-1d4f0513835e/portal.json) · [桌面表格](../../../../.tmp/m6-1-20261130/browser-1d4f0513835e/desktop-table.png) · [窄屏标注](../../../../.tmp/m6-1-20261130/browser-1d4f0513835e/narrow-coco.png) |
| 业务 Agent | 真实模型自主调用 `request_data` 和 `get_data_task`，同一任务中澄清及续答。两入口返回同一文档、CSV 和 COCO 证据，XLSX 另与直接 M5 核对。主动撤权后证据下载返回 409。 | [父 Agent 工具调用](../../../../.tmp/m6-1-20261130/browser-1d4f0513835e/parent.json) · [等价对照](../../../../.tmp/m6-1-20261130/browser-1d4f0513835e/comparison.json) · [守护记录](../../../../.tmp/m6-1-20261130/browser-1d4f0513835e/lifecycle.json) |
| 前端工程 | lint、15 项单测、TypeScript 与构建通过，重建产物与浏览器使用的版本逐文件一致。 | [命令结果](../../../../.tmp/m6-1-20261130/frontend-final/results.json) |

本轮 Portal 的 Curator 7 次调用共 3.207 秒，输入 3,809、输出 222 tokens。业务入口的父模型 16 次调用共 8.588 秒，输入 33,748、输出 759 tokens。该入口内的 Curator 7 次调用共 3.577 秒，输入 3,808、输出 222 tokens。用量来自本机服务响应，未提供计费字段。受守护的测试 schema 已清理，两份守护记录均核对了测试库公用表指纹和 55432 的离线状态。 [调用与用量](../../../../.tmp/m6-1-20261130/browser-1d4f0513835e/parent.json) · [Portal 用量](../../../../.tmp/m6-1-20261130/browser-1d4f0513835e/portal.json)

## 独立实测

1. 运行 `scripts/collaboration.ps1 check`，核对固定清单及 `git` 工作区身份。冻结字节位于 `.tmp/m6-1-20261130/candidate-01/files`。开发者保留在同工作区的未提交改动按清单识别。本步独立验收者为用户指定的原生 GLM 会话 `session-ccab1c7a-7601-4da7-bbf3-20680d660dfb`。
2. 使用 `.tmp/m6-1-20261130/guarded-run.py`。PowerShell 设置 `KEI_M53_DETACHED=1`，从仓库根运行 `backend/.venv/Scripts/python.exe -X utf8 -B .tmp/m6-1-20261130/guarded-run.py full`，或使用 `suite tests/test_curator_tasks.py tests/test_curator.py tests/test_knowledge.py tests/test_table_query.py tests/test_dataset_query.py`。结束后核对本轮 `lifecycle.json` 的集群身份、schema 已清理和业务库状态。所有测试、浏览器产物与临时目录留在 E 盘，使用守护入口核实 `55433/kei_curator_test`。
3. 真实双入口运行 `guarded-run.py browser`。模型为本机 llama.cpp `b12855` 加载 Qwen3-4B-Q4_K_M，端口 `59361`，阶段验证的安装包和 GGUF 位于 `.tmp/m6-1-20261130/model`。若模型进程已退出，按下列启动参数从该目录重启。记录真实父 Agent 的工具选择、调用次数、耗时和用量，并核对直接 M5 的相同证据。
4. 浏览器项适用且必须执行 DSH 指定浏览器插件。单独运行浏览器守护模式，设置 `KEI_M53_BROWSER_HOLD=1`，读取新证据目录的 `live.json`，用 `dsh-browser-cdp` 打开该 Portal。检查桌面和窄屏、键盘提交、追问月份、续答、查看源行与质量范围、固定证据下载、用途变更及新对话。保存交互和截图并实际检查内容。写入 `live.json` 给出的停止文件后确认本轮服务和测试实例退出。两种守护模式串行运行。
5. 按 Spec 的 `conversation`、`evidence`、`access`、`limits`、`entrypoints`、`regression` 六项记录命令、真实身份、结果和证据。复验调用方隔离、授权文件撤权、来源撤权、发布撤回、内容损坏、重试、超时、取消和预算续接。报告放本阶段目录，使用正式请求号通过项目中转回传。 [DSH 浏览器规则](../../../collaboration/roles-and-workflow.md#glm--deepseek-的-dsh-浏览器测试) · [报告往返](../../../collaboration/dsh-report-relay.md)

```powershell
Push-Location -LiteralPath 'E:/Codex存储/KEICurator/.tmp/m6-1-20261130/model'
try {
    & './llama-b12855/llama-server.exe' -m 'Qwen3-4B-Q4_K_M.gguf' --host 127.0.0.1 --port 59361 --alias Qwen3-4B-Q4_K_M -ngl 99 -c 12288 -np 2 --jinja --reasoning off --no-webui
} finally {
    Pop-Location
}
```

模型验证使用实际本机运行。Portal 与真实父 Agent 分别建立调用方，结构化请求不消耗模型调用。PDF 由实际 Docling 解析并经过发布，XLSX 和 COCO 使用合成发布样本验证查询与交付。部署时使用宿主提供的工作区授权和模型地址。外部调查归 M6.2。 [模型权重](https://huggingface.co/Qwen/Qwen3-4B-GGUF/tree/bc640142c66e1fdd12af0bd68f40445458f3869b) · [llama.cpp 固定版本](https://github.com/ggml-org/llama.cpp/releases/tag/b12855) · [后端接入方式](../../../../backend/README.md#curator-本机入口)
