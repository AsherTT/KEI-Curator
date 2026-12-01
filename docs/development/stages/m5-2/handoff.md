# M5.2 开发交接

2026-11-28。收到用户开始后续任务的授权，当前实现范围为 [M5.2 Spec](spec.md)。原型确认见 [M5 批准记录](../../../design/direction-approved.md#m5-知识库与统一数据服务)，上一步的验收和接续回执见 [M5.1 技术复核](../m5-1/codex-review-candidate-02-2026-11-27.md)。

CSV 保留 UTF-8 文本、源行和重复记录。XLSX 复用 M3 固定发布的单元格证据，保留公式已有缓存及明确缺失。Portal 从查询结果固定一页。CSV 和 JSON 下载按相同版本、工作表、筛选和页范围重新核对。

## 开发自检

- 隔离 PostgreSQL 的 3 项定向测试通过。复核了多行 CSV 的源行、重复与空值、旧版固定、错误筛选、字节缺失或损坏、原件与派生撤回及许可失效。 [Junit](../../../../.tmp/m5-2-20261128/targeted-d7bfaf5c03aa/pytest.xml)
- Chrome 158 实际跑了 Portal、真实 API 和 Openpyxl/XML 加工发布链路。桌面复验复合筛选、分页、固定后修改条件、下载文件原始摘要、许可撤销、XLSX 单元格与旧文档检索。390、320 像素均核对整页宽度及表格独立滚动。 [浏览器自检](../../../../.tmp/m5-2-20261128/browser-45aec0280eaf/browser.json) · [工作簿加工](../../../../.tmp/m5-2-20261128/browser-45aec0280eaf/xlsx-run.json) · [数据库收尾](../../../../.tmp/m5-2-20261128/browser-45aec0280eaf/lifecycle.json)
- 后端全量 589 项通过。Ruff 格式及 lint、mypy、15 项前端单测、lint、Vite 构建通过。生成 OpenAPI 与前端契约，逐项比对历史接口和 Schema。 [后端全量](../../../../.tmp/m5-2-20261128/full-fbfc14ca4a72/pytest.xml) · [独立浏览器入口自检](../../../../.tmp/m5-2-20261128/browser-c2309ff8c3d8/lifecycle.json)

## 独立复验入口

由指定的 DSH 原生 DeepSeek 会话依 Spec 执行。先复算冻结成员和 SHA-256，按真实身份记录测试、浏览器工具和截图。测试仅用已核实的 55433 测试库，保留 55432。复验者用自己的隔离 schema 和原始证据，开发自检可用来对照。

在项目根设置 `$env:KEI_M52_DETACHED='1'`，可用 `backend/.venv/Scripts/python.exe -X utf8 -B .tmp/m5-2-20261128/guarded-run.py full` 执行后端。浏览器检查设置 `$env:KEI_M52_BROWSER_HOLD='1'` 并用同一入口的 `browser` 参数启动。新生成的 `browser-*/browser-endpoints.json` 提供 Portal 地址、样本 ID 及收尾标记路径。用 `dsh-browser-cdp` 实际操作 CSV 和 XLSX，核对桌面与窄屏截图、请求/响应、落盘文件及撤回许可后的固定清单。完成后创建该路径下的 `browser-stop.flag`，让验证入口移除 schema、核对公共数据并正常停库。后端和浏览器用同一测试端口，分开执行。

保存检查点并通过派发消息中的回传命令提交独立报告。报告绑定实际原生会话、候选清单及请求号。阶段账本由 Codex 核对独立实测和原始证据后登记。

## 固定候选

`M5.2/candidate-01` 固定 14 项，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，实现清单 SHA-256 `9b8e1f9540c0107bc869b4149be98a289ae84ca8b1a03ae7d6c8d1620b53a150`。 [实现清单](../../../../.tmp/m5-2-20261128/candidate-01/implementation-manifest.json) · [开发证据清单](../../../../.tmp/m5-2-20261128/candidate-01/developer-evidence.json)
