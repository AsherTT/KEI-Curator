# M1 GLM 全量测试报告

> 只报告真实执行结果。未运行、受阻和跳过分别列明；服务能启动不等于测试通过。本报告由实际 GLM 会话（zcode-start-plan/GLM-5.3-Flash，DSH）于 2026-11-09 02:50–03:15（北京时间）执行。

## 测试对象与计划

- 任务／Spec 与验收条件：[M1 SPEC.md](SPEC.md)（本地数据资产闭环：来源许可/批准、资产登记、UTF-8 文本/CSV/PNG/JPEG 导入、原件与固定版本、基础质检/隔离、显式发布/撤回、许可撤销、最新发布查询、固定版本下载）+ [交接单](HANDOFF.md) 执行顺序 1-6。
- 测试角色（GLM / DeepSeek）／模型版本：GLM 职责由用户直接调用本会话执行；实际模型 zcode-start-plan/GLM-5.3-Flash（DSH Web GUI http://127.0.0.1:61827）。
- 分支／baseSHA／headSHA：分支 main；基线提交（baseSHA）`93b0bd10612d554d6ed45c72fd47423d7917a236`；M1 为未提交候选，headSHA 不存在（`git status` 与 metadata.json 记录一致：8 个修改 + 13 个新增路径）。
- 候选快照／清单哈希与测试前后实现一致性：候选 `E:\Codex存储\KEICurator-review\M1\candidate-01`（57 文件）。测试前逐文件 SHA-256 核对 57/57 一致、无清单外 Git 可见文件；两份 manifest 自身哈希与 candidate-01-metadata.json 一致；测试完成后复核对 57/57 仍一致、清单外新增文件 0、HEAD 未变——**测试期间被测实现零漂移**。
- 测试时间与环境：2026-11-09 02:50–03:15（北京时间）；Windows；PowerShell 7.6.9；Python 3.12.10；uv 0.11.7；PostgreSQL 18.6（EDB 二进制，`127.0.0.1:55432`，pg_ctl 确认 PID 运行中）；API `http://127.0.0.1:8877`（本会话重新启动的 uvicorn 进程，加载冻结候选代码；接手时发现 8877 上有开发者 02:37 遗留进程，已停止后重启，避免误测旧进程）；Alembic current = `0001_catalog (head)`。
- 计划范围：开发者完整套件复跑（sync/migrate/check）、独立 HTTP 验收矩阵（5 组）、数据库真实停启持久化、DSH dsh-browser-cdp 浏览器 Swagger 全流程、只监听本机核实、实现哈希前后一致。
- 覆盖映射：见下方执行记录表；Spec 验收矩阵各项 → 对应用例/HTTP 组/浏览器场景 → 证据文件。
- 不在本轮范围内的能力及理由：外部采集、周期更新、Roboflow/HF 订阅、PDF/OCR、XLSX、ZIP、标注集、RAG、Agent、认证、多租户、公网部署、备份恢复、容量与长期稳定性——M1 spec 明确排除，未实现的功能不纳入通过统计。

## 执行记录

计数单位：pytest 为测试用例数；HTTP 组为独立验证组（组内多个断言）；浏览器为场景数。

| 用例／套件 | 实际命令或操作 | 工具及版本 | 结果 | 证据绝对路径 |
| --- | --- | --- | --- | --- |
| 候选哈希与清单核对（测前） | 逐文件 Get-FileHash SHA-256 对照 candidate-01-manifest.json；`git status --short`；清单外文件对照 | pwsh 7.6.9 | pass（57/57） | 本报告"测试对象"节；manifest 与 metadata |
| 依赖同步+迁移 | `.\scripts\postgres.ps1 status`；`.\scripts\backend.ps1 migrate` | uv 0.11.7 / alembic | pass（0001_catalog head） | `evidence\glm-run\glm-postgres-status.txt`、`glm-migrate.log` |
| Ruff+格式+mypy+pytest | `.\scripts\backend.ps1 check` | uv 0.11.7 | pass（41 passed in 7.57s，无警告；含真实 PostgreSQL 集成、迁移回退/升级） | `evidence\glm-run\glm-check.log` |
| HTTP 组1-3：来源许可默认/门禁、幂等、冲突、发布、下载哈希、撤回、许可撤销 | POST/PATCH/GET 全套 REST 调用（见 glm-http-matrix.json） | Invoke-WebRequest (pwsh) | pass（14 项断言全过） | `evidence\glm-run\glm-http-matrix.json`、`glm-http-matrix-steps.log` |
| HTTP 组4-5：CSV/PNG/JPEG 质检正反例、坏批次不替换旧发布、413 超限、422 路径文件名、空文本、无效 UTF-8 | 构造正反例字节流上传（见 glm-http-quality-matrix.json） | Invoke-WebRequest (pwsh) + System.Drawing | pass（19 项断言全过） | `evidence\glm-run\glm-http-quality-matrix.json` |
| 旧发布版下载哈希三方一致（header=计算=记录） | GET /versions/{id}/download 复核 | Invoke-WebRequest | pass（98d546e7… 三方一致） | 会话记录（uvicorn.log 请求行） |
| 数据库真实停启 | `postgres.ps1 stop`→health/数据接口探测→`start`→5 组持久化对比+下载 | pwsh + pg_ctl | pass（停机 health=200/sources=503；重启后来源/资产/版本/哈希全等） | `evidence\glm-run\glm-db-restart.log` |
| DSH 浏览器：/docs 加载与健康接口执行 | dsh-browser-cdp 打开 /docs、Try it out、Execute | dsh-browser-cdp (ego-browser) | pass（200 + `{"status":"ok","service":"kei-curator"}`） | `evidence\glm-run\browser-docs-initial.png`、`browser-health-response.png` |
| DSH 浏览器：创建来源（含 approved 默认 false） | Swagger 表单 POST /sources | 同上 | pass（201；approved_for_use=false、license=null） | `browser-create-source-response2.png` |
| DSH 浏览器：批准来源（显式许可） | Swagger PATCH /approval | 同上 | pass（200；approved=true） | `browser-approve-source-200-response.png` |
| DSH 浏览器：创建资产 | Swagger POST /assets | 同上 | pass（201） | `browser-create-asset-response2.png` |
| DSH 浏览器：文件上传导入（幂等键+文件选择器） | Swagger POST /versions（octet-stream 上传 PNG） | 同上 | pass（201；sha=c357edee… 与本地文件一致、quality 5 项 checks 全过） | `browser-import-filled.png`、`browser-import-201-quality.png` |
| DSH 浏览器：发布 | Swagger POST /publish | 同上 | pass（200） | `browser-publish-200-response.png` |
| DSH 浏览器：浏览器会话内下载 | 浏览器上下文 GET /download | bcdp_http (browser 模式) | pass（200；PNG 二进制完整） | 会话记录（uvicorn.log 两个 200 行） |
| DSH 浏览器：坏 PNG 隔离 | Swagger 上传截断 PNG | 同上 | pass（201 但 quarantined；image.decode 失败项记录原因） | `browser-bad-import-quarantined.png` + API 复核 |
| DSH 浏览器：撤回 | Swagger POST /withdraw（reason） | 同上 | pass（200；status=withdrawn、download_allowed=false；下载 409） | `browser-withdraw-200.png` + API 复核 |
| 错误路径：不存在来源/资产的 404 | 伪造 UUID 调 approval/versions | Invoke-RestMethod | pass（404"来源不存在。"/"资产不存在。"） | `browser-import-404.png`、会话记录 |
| 只监听本机 | Get-NetTCPConnection 查 8877/55432 LocalAddress | pwsh | pass（均 127.0.0.1） | 会话记录 |
| 测试后哈希复核 | 57/文件 SHA-256 复核 + `git rev-parse HEAD` | pwsh | pass（零漂移） | 会话记录 |

- 计数说明：pytest 41 项（用例数）；HTTP 矩阵计 5 组共 33 项断言；浏览器计 10 个场景。
- 计划总数：19 行执行项。
- pass：19。
- fail：0。
- blocked：0。
- skipped：0。
- not run：0（本报告范围内无；范围外能力见"不在本轮范围"节，不计入）。
- 核对：19 = 19 + 0 + 0 + 0 + 0。
- 失败／阻塞／跳过详情：无。
- 重试记录：测试过程中出现 2 次 HTTP 404（审批、导入）与 1 次 422，经核实均为**测试方转写 UUID 错误**（截图读取时将 `95f7ca7a` 误读为 `f951fca7`、`b4d16735` 误读为 `b4d16755`）；用伪造 UUID 复现确认实现 404 行为正确后，以正确 UUID 重测通过。首次失败证据保留于 `browser-import-404.png` 与 uvicorn.log，不重复计数，不记为实现缺陷。另：首轮测试脚本因 PowerShell `-SkipHttpErrorCheck` 用法错误产生一次无效运行（glm-http-catalog-checks.json），已废弃并以 glm-http-matrix.json 重跑替代。

## DSH 浏览器测试

- 实际使用的插件：DSH / dsh-browser-cdp——`bcdp_status` 确认 available=true（runtime `dsh-browser-cdp/runtime/ego-linux/bin/ego-browser.mjs`，exitCode 0，facades taskSpaces/browser/page 均 object）。
- 实际调用的插件工具全名：bcdp_status、bcdp_navigate、bcdp_snapshot、bcdp_click、bcdp_fill、bcdp_upload、bcdp_js、bcdp_screenshot、bcdp_scroll、bcdp_wait、bcdp_tab、bcdp_http（调用记录在本会话转录及证据截图中）。
- 浏览器版本／入口 URL／账号权限：ego-browser（DSH 内置 Chromium 系）；入口 `http://127.0.0.1:8877/docs`；无认证（M1 边界：本地可信使用）；视口 1264×805。

| 页面与场景 | 前置条件 | 实际步骤 | 预期 | 实际结果 | 截图／日志证据 |
| --- | --- | --- | --- | --- | --- |
| Swagger UI 加载 | API 运行 | 打开 /docs | 页面渲染 12 端点+11 schema | 一致（OAS 3.1 徽标、全部分组可见） | browser-docs-initial.png |
| 健康接口交互执行 | 同上 | Try it out → Execute | 200 + ok JSON | 一致（Server response 200，body 全等，content-type application/json） | browser-health-response.png |
| 创建来源 | 同上 | 填 JSON → Execute | 201、approved 默认 false | 一致（id=95f7ca7a…，approved_for_use:false，license_name:null） | browser-create-source-response2.png |
| 批准来源 | 上一场景 | 填 UUID+许可 → Execute | 200、approved true | 一致（先因我方 UUID 转写错误得 404，修正后 200） | browser-approve-source-200-response.png |
| 创建资产 | 同上 | 填 source_id/kind=image → Execute | 201 | 一致（id=b4d16735…） | browser-create-asset-response2.png |
| 导入 PNG（幂等键+文件选择） | 同上 | 填参数 → 选择本地 PNG → Execute | 201、ready、sha 与本地一致 | 一致（sha=c357edee… 与本地 Get-FileHash 相等；quality checks 含 file.nonempty/image.format/image.pixels 全过） | browser-import-filled.png、browser-import-201-quality.png |
| 发布 | 同上 | version_id → Execute | 200 | 一致（status=published） | browser-publish-200-response.png |
| 浏览器内下载 | 已发布 | 浏览器上下文 GET /download | 200 二进制 | 一致（PNG 魔数开头完整字节流；Swagger 附件下载按钮因无头下载等待超时不适用，改用浏览器会话内 HTTP 取证） | uvicorn.log 两个 200 行 + bcdp_http 记录 |
| 坏 PNG 隔离 | 同上资产 | 上传 60% 截断 PNG | 201 且 quarantined | 一致（image.decode 失败："图片无法安全完整解码。"） | browser-bad-import-quarantined.png |
| 撤回 | 已发布版本 | 填 reason → Execute | 200、withdrawn | 一致（download_allowed=false；随后 GET /download = 409"该版本当前不允许下载。"） | browser-withdraw-200.png |

- 未测页面／路径／浏览器与理由：/redoc 未单独打开（spec 只要求 /docs 与 openapi.json 交互）；多浏览器兼容不在验收矩阵；上传超大文件在浏览器 UI 中未做（413 已由 HTTP 矩阵与 pytest 覆盖）。
- 插件可用，无替代工具冒充问题；唯一注记：无头环境对"另存为"型下载触发 `waitForEvent` 超时（bcdp_download），该场景改用浏览器会话内请求取证，结果等价且已如实记录。

## 结论与交接

- 对验收条件的结论：**M1 Spec 验收矩阵全部通过**（来源许可/批准、三类格式正反例、同键重试与冲突、并发/幂等、超限/路径文件名、发布门禁、坏批次保留旧发布、撤回、许可撤销停止下载、固定版本下载哈希、文件损坏、DB 停启持久化、HTTP 数据流、Swagger 浏览器操作、迁移与真实 PostgreSQL）。证据齐备，无 blocked/not run 遗留。
- "全量"对应套件清单：backend 全部 41 项 pytest（含 12 个 catalog 集成用例与 3 个 quality 参数化用例）+ 5 组独立 HTTP 矩阵 + 10 个浏览器场景 + DB 停启；未覆盖项仅为 spec 明确排除的能力，无矩阵内遗漏。
- 剩余风险／修复后需重测范围：无失败项；实现哈希零漂移，候选 candidate-01 仍是有效验收对象。双轴代码审查（另报告）如有修复要求，按影响范围重测。
- 报告、日志和截图位置：`E:\Codex存储\KEICurator-review\M1\evidence\glm-run\`（33 个文件，逐文件 SHA-256 见 `E:\Codex存储\KEICurator-review\M1\glm-run-manifest.json`；运行中的 uvicorn.log 以 snapshot 副本入清单）；快照 diff 证据 `evidence\review-diff-baseline-to-candidate-01.patch`（208,294 字节）。
- 下一角色与任务：GPT 独立复核本报告与 GLM_CODE_REVIEW.md；复核通过后按用户新规则决定 M1 状态与提交授权。未做任何 commit/push。
