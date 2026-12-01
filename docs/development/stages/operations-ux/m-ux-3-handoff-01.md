# M-UX.3 并排核对候选 01

2026-11-29。开发自检完成，候选 `M-UX.3/candidate-01` 共 183 个实现成员。相对 M-UX.2 前像变更 7 个界面文件和 1 个浏览器测试文件。工作区为 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。按 [阶段 Spec](m-ux-3-spec.md) 交指定 GLM 独立验收。

[固定清单](../../../../.tmp/ops-ux-03/candidate-01/manifest.json) · [开发自检证据摘要](../../../../.tmp/ops-ux-03/candidate-01/developer-check.json)

## 开发自检

| 项目 | 实际结果 |
| --- | --- |
| 并排布局 | 用固定原样本 `semantic-1900.xlsx` 的 17 项走页面和弹窗，两种入口各测 2560×1304、1600×900、1440×900。从第 1 项滚到第 17 项，证据位置、填写操作、清单进度和页高保持一致。 |
| 草稿与响应 | 实测 810 像素编辑窗、三条长范围、一次失败和一次成功的真实尝试、两种入口继续编辑。核对 375×812、720×450 的 200% 窄宽等效、1440×470 低高度、局部横滚、键盘和触屏返回入口。证据摘要切换通过临时替换同尝试的浏览器读取响应验证。 |
| 产物与门禁 | 实际加工 XLSX、PDF、COCO、YOLO 和缺图 COCO，逐项对照下载响应的报告节点。用受控 503 验证加载、错误与恢复，对测试来源实际撤权并收到 409。端到端回归覆盖批准、驳回、冻结发布、原生 ZIP 保存、撤回及重开旧发布绑定的版本和尝试。 |
| 回归 | 后端 101 项通过。前端 lint、tsc、15 项单测和生产构建通过。Chrome 功能矩阵 17 条记录，另用现有隔离 Chromium 执行 3 项端到端回归，下载的 ZIP 大小和 SHA-256 与服务清单一致。 |

普通 Chrome 复跑时，下载端返回 204，同一下载的服务日志为 200，桌面出现下载管理器接管提示。后续采用本机已有的独立 Chromium 运行完整浏览器回归，取得原生下载事件及文件。加工进程先前在共享工作目录创建临时文件夹时超时，端到端复跑使用本轮隔离工作目录。三个最终运行均退出，清理独立 schema，public 指纹一致，55433 正常停库。保护 55432 和 demo。

[布局、交互与状态记录](../../../../.tmp/ops-ux-03/browser-05563e79680b/browser-check.json) · [桌面末项](../../../../.tmp/ops-ux-03/browser-05563e79680b/layout-1440-modal-last.png) · [375 像素表单](../../../../.tmp/ops-ux-03/browser-05563e79680b/form-375.png) · [后端 JUnit](../../../../.tmp/ops-ux-03/suite-5dec15584a73/pytest.xml) · [前端结果](../../../../.tmp/ops-ux-03/frontend-candidate.log) · [端到端日志](../../../../.tmp/ops-ux-03/browser-11fe17a81fef/check.log)

## GLM 独立验收

先运行 `./scripts/collaboration.ps1 check` 并核对本次原生会话、模型和清单。以下命令从仓库根目录执行，数据库运行串行。

~~~powershell
$stage = (Resolve-Path '.tmp/ops-ux-03').Path
$env:TEMP = $stage
$env:TMP = $stage
$env:TMPDIR = $stage
$env:NODE_COMPILE_CACHE = Join-Path $stage 'node-compile-cache'
$env:npm_config_cache = Join-Path $stage 'npm-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:KEI_M53_DETACHED = '1'
$env:KEI_M53_BROWSER_HOLD = '1'
backend/.venv/Scripts/python.exe -X utf8 -B .tmp/ops-ux-03/guarded-run.py suite tests/test_processing.py tests/test_releases.py tests/test_document_processing.py tests/test_table_processing.py tests/test_annotation_processing.py
Push-Location frontend
npm.cmd run lint
npm.cmd test
npm.cmd run build -- --outDir "$stage/web-glm"
Pop-Location
$env:KEI_MUX3_WEB = Join-Path $stage 'web-glm'
$env:KEI_MUX3_REGRESSION = '1'
backend/.venv/Scripts/python.exe -X utf8 -B .tmp/ops-ux-03/guarded-run.py browser
$env:KEI_MUX3_REGRESSION = '0'
$env:KEI_M5_REVIEW_TTL_SECONDS = '1800'
~~~

在独立后台进程运行 `backend/.venv/Scripts/python.exe -X utf8 -B .tmp/ops-ux-03/guarded-run.py browser`。等待新运行的 `browser-endpoints.json`。使用其中的 8918 地址和本轮实际 fixture 标识拼接固定路径，例如 `/portal/quality?asset=<asset>&version=<version>&run=<run>`。测试步骤按 Spec 的五个 ID 记录。

- **layout**。在指定 DSH 浏览器中打开 XLSX 页面和「在弹窗中核对」。检查三个桌面尺寸、17 项滚动、长范围和历史。保留起始及末项几何，并打开代表性原图。
- **responsive**。实测 375×812、低高度及 720×450 等效尺寸。核对表格局部横滚、证据栏顶部返回、原项焦点、编辑器收起后的焦点。打开代表性窄屏和长表单截图。
- **draft**。在同一次尝试跨页签和弹窗续填。对照测试数据的两次尝试，完成编号与摘要隔离检查。可用 `check-browser.cjs` 在另一次新 schema 补做摘要变化分支。
- **evidence**。打开 PDF、COCO、YOLO 和缺图 COCO 的实际产物，核对请求、报告节点和门禁。覆盖加载、空态、错误及恢复、来源许可撤销、硬失败驳回。受控响应按实际注入方式记录。
- **regression**。保留上面的后端、前端和端到端结果。浏览器必须实际调用 `dsh-browser-cdp` 并查看关键原图，记录插件、工具、原生事件位置、视口和视觉结论。优先把同视口的页面和弹窗对照后开启下一组。

结束时按当次 `browser-endpoints.json` 的 `stop` 路径创建标记，核对 `lifecycle.json`。按原请求号回传 `docs/development/stages/operations-ux/m-ux-3-glm-test-report.md`，保留未覆盖项、真实执行身份、试验限制和原始证据。
