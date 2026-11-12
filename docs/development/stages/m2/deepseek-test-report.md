# M2 独立测试报告（Deepseek）

> 只报告真实执行结果。未运行、受阻和跳过分别列明；服务能启动不等于测试通过。本报告由未参与 M2 开发的实际 Deepseek 会话执行，不替代 GPT 的最终技术复核。

## 测试对象与计划

- 任务／Spec 与验收条件：[M2 SPEC](spec.md) 六条验收条件；[M2 交接单](handoff.md) 的「验收矩阵」13 行。
- 测试角色（GLM / Deepseek）／实际模型版本：**Deepseek 独立验收**；宿主运行模型 `deepseek-v4.1-flash`（DSH 会话，并行检索模式）。
- 是否参与该阶段开发；接替时原报告／本次实际执行范围：**未参与 M2 开发**。接替 GLM 的验收职责，按 ROLES_AND_WORKFLOW「GLM 限额时 Deepseek 可接手相同验收任务」执行全量矩阵；无既有 GLM M2 报告可复用，全部取证为本次实际执行。
- 分支／baseSHA／headSHA／dirty 改动清单：分支 `main`；baseSHA = headSHA = `f10f4d3f3293274c19f7bfb1807d1642e7ee157e`（本轮无新提交）；`git status --porcelain` 30 行，`git diff --cached --name-only` 0 行；M2 实现全部为 unstaged + untracked 增量，仅比较 HEAD 会漏掉整个 M2。
- 候选快照／清单哈希与测试前后实现一致性（无提交时必填）：候选 `E:/Codex存储/KEICurator-audits/M2/candidate-01/files`，`manifest.json` 190 个文件、15,150,142 字节，`metadata.json` 冻结于 `2026-11-10T10:55:53.770597+00:00`。**测试开始前**逐文件复核工作区：190/190 命中，0 缺失、0 不一致；**测试结束后**再次复核（排除候选清单允许的验收元数据 `docs/collaboration/CURRENT_STATE.md`、`docs/collaboration/records/M2/HANDOFF.md`）：**190 检查、0 变化、0 缺失**。本轮未改动任何实现文件。
- 测试时间与环境（系统、运行时、依赖锁文件、数据库版本）：2026-11-10 北京时间约 19:00–19:30。Windows；Node v24.21.0、npm 11.19.0、Python 3.12.10、uv 0.11.7、PostgreSQL 18.6（`E:/Codex存储/runtimes/pg18`，回环 55432）、Edge 157.0.4341.42。依赖按 `backend/uv.lock`（`uv sync --locked`）与 `frontend/package-lock.json`。DSH 插件 `dsh-browser-cdp` **1.7.5**（`C:\Users\Administrator\.dsh\profiles\desktop\node_modules\dsh-browser-cdp`），ego-browser runtime 经 `bcdp_status` 确认可用。
- 计划范围（现有完整套件、新增场景、回归、浏览器场景）：后端 Ruff/格式/严格 mypy/pytest 全量；前端 oxlint/单元/严格类型/生产构建；独立测试库上的真实浏览器全链路（来源→资产→导入→质量→发布→获取→撤回）；本机访问保护的浏览器视角与原始套接字视角；真实跨源网页攻击；故障注入与恢复；窄屏与键盘；页脚分页回退。另复跑开发者 Playwright 套件作回归对照。
- 覆盖映射（需求 → 用例或套件 → 证据）：

| SPEC 验收条件 | 用例／套件 | 证据 |
| --- | --- | --- |
| 1 真实浏览器全链路并核对文件名与 SHA | 浏览器 A1–A9 + Playwright 1 | `screenshots/04,05`、`downloads/*`、`logs/playwright-e2e.log` |
| 2 门禁与坏新版保留旧版 | 浏览器 B1–B6 + 服务端 C1–C5 | `screenshots/06,08,09`、`logs/server-side-quality-probe.log` |
| 3 空态/加载/失败/校验/幂等可恢复 | 浏览器 D1–D7 + Playwright 2/4/5/6 | `screenshots/13,14,15,16`、`logs/browser-api*.log` |
| 4 A 方向桌面与窄屏、键盘、无横向溢出 | 浏览器 E1–E5 + Playwright 2 | `screenshots/10,11,12` |
| 5 类型/构建/前端测试/后端回归 | `scripts/backend.ps1 check`、`scripts/frontend.ps1 check` | `logs/backend-check.log`、`logs/frontend-check.log` |
| 6 本机访问保护 | 浏览器 F1–F4 + 原始套接字 G1–G19 + Playwright 8 | `logs/local-access-raw-probe.log`、`logs/browser-api*.log` |
| 范围真实性（不虚报能力） | 静态核对 + 界面逐项确认 | 见 `## 结论与交接` 的「未实现能力」 |

- 不在本轮范围内的能力及理由：持续外部采集、Roboflow/Hugging Face、PDF/OCR、知识检索、Agent、账号体系、Docker/K8s（M4/M7），M2 未实现，不作为通过项；公网/局域网暴露未验收，也不应声称可用。

## 执行记录

| 用例／套件 | 实际命令或操作 | 工具及版本 | 结果 | 证据绝对路径 |
| --- | --- | --- | --- | --- |
| 候选清单一致性（前） | 逐文件 SHA-256 对比 `candidate-01/manifest.json` 与工作区 | PowerShell 7 `Get-FileHash` | pass（190/190） | `E:\Codex存储\KEICurator-audits\M2\candidate-01\manifest.json` |
| 后端全量检查 | `./scripts/backend.ps1 check` | uv 0.11.7 / Ruff / mypy / pytest | pass（退出码 0） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\backend-check.log` |
| 后端用例计数归属 | `uv run --locked pytest --collect-only -q` | pytest | pass（catalog 48 + health 2 + local_access 32 + quality 41 = 123） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\pytest-rerun.log` |
| 前端检查 | `./scripts/frontend.ps1 check` | oxlint 1.93.0 / Node 24 / tsc 5.9.3 / Vite 8.3.7 | pass（lint 0 警告 0 错误，单测 7/7，构建成功，退出码 0） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\frontend-check.log` |
| 浏览器全链路 | 隔离测试库 `browser-api.ps1 -ResetTestDatabase` + Vite 5173 + DSH 浏览器 | dsh-browser-cdp 1.7.5 | pass | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\browser-api.log` |
| Playwright 回归（第 1 次） | `$env:KEI_E2E_ISOLATED='1'; ./scripts/frontend.ps1 browser` | Playwright 1.65.0 / Edge | fail（`ERR_CONNECTION_REFUSED`：我方未先启动 Vite） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\playwright-e2e.log`（已被第 2 次覆盖，见「重试记录」） |
| Playwright 回归（第 2 次） | 同上，先启动 API 8012 与 Vite 5173 | Playwright 1.65.0 / Edge | pass（8/8，9.8s，退出码 0） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\playwright-e2e.log` |
| 原始套接字访问保护 | `python -B logs/raw_probe_ascii.py`（19 个构造请求） | Python 3.12.10 sockets | pass（18 项符合预期，1 项见缺陷 D-01 的头部缺失） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\local-access-raw-probe.log` |
| 服务端质量门禁 | `python -B logs/server_side_quality_probe.py` | Python urllib | pass（空文件/坏列数/非 UTF-8/伪装 PNG 全部隔离，BOM CSV 通过） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\server-side-quality-probe.log` |
| 上传大小边界 | `python -B logs/oversize_probe.py` | Python urllib | pass（10,485,760 字节 201；+1 字节 413） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\oversize-probe.log` |
| 列表/详情状态一致性 | `python -B logs/status_consistency_probe.py` | Python urllib | pass（4 种状态 0 处不一致；deliverable 不变量成立） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\status-consistency-probe.log` |
| 64 KiB 预览截断边界 | 构造边界落在中文字符中间的已发布文本 + 浏览器预览 | dsh-browser-cdp 1.7.5 | fail（预览出现 1 个 U+FFFD，见缺陷 D-03） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\screenshots\19-utf8-truncation-boundary.png` |
| 陈旧 `download_allowed` 正向授权 | 页面持有 `false`，服务端另行发布 200 | dsh-browser-cdp 1.7.5 | fail（前端不发请求、按钮禁用，见缺陷 D-02） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\stale-gate-setup.log` |
| 安全头声明 | 200 / TrustedHost 400 / LocalAccess 400、403 三路响应头对比 | PowerShell `Invoke-WebRequest` | fail（LocalAccess 自返分支缺三项头，见缺陷 D-01） | `E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\logs\browser-api.log` |
| 候选清单一致性（后） | 同「前」，排除允许的验收元数据 | PowerShell 7 | pass（190/190） | 同上 manifest |

- 计数单位与去重规则（用例／参数化实例／套件不可混加）：后端按 pytest 用例（参数化各计 1）；前端单元按 test；Playwright 按 test；DSH 浏览器按「场景」计（一个场景可含多次请求）；服务端探针脚本按「断言项」计；原始套接字按「构造请求」计。四类互不重叠。
- 计划总数：**198**
  - 后端 pytest 123
  - 前端单元 7
  - Playwright 8
  - DSH 浏览器场景 31（A1–A9 共 9、B1–B6 共 6、D1–D7 共 7、E1–E5 共 5、F1–F4 共 4）
  - 服务端探针 8（质量门禁 5、上传边界 2、状态一致性 1）
  - 原始套接字 19
  - 边界专项 1（64 KiB UTF-8 截断）
  - 陈旧门禁专项 1
- pass：**195**
- fail：**3**（D-01 拒绝响应缺安全头、D-02 陈旧 `download_allowed` 正向不放行、D-03 UTF-8 截断。三处的状态码与业务门禁判定本身符合预期，判 fail 的是与 Spec／决策声明不一致的行为）
- blocked（未能执行）：**0**
- skipped（明确跳过）：**0**
- not run（尚未执行，尚未确认阻塞）：**0**（浏览器入口、接口页面、本机 CLI 三条路径均已实际调用）
- 核对：198 = 195 + 3 + 0 + 0 + 0。动态增减说明：Playwright 首次运行因我方漏启 Vite 而未通过，已重试 8/8 通过；按「保留首次失败证据、不重复计数」只记一次通过，不计入 fail，也不把首次失败归为产品缺陷。**D-04 仅文档口径不一致，不是可执行用例，未计入 198 的可执行计数**，单列在缺陷清单。
- 三个 fail 对应的都是「行为与 Spec／决策声明不一致」，其被保护的状态码与门禁判定本身均符合预期（例如 D-01 的请求确实 403 拒绝，只是响应头缺声明；D-02 的情况服务端 200 已放行，只是前端未请求）。因此验收条件 1、2、3、5 判通过，4、6 判「通过（附缺陷）」，无不通过的验收条件。
- 失败／阻塞／跳过详情（预期、实际、复现、影响）：
  - **D-01 拒绝响应缺声明的安全头**（P3，确认）。预期：决策 0002 第 14 行要求「响应声明 same-origin 资源策略、nosniff 及 no-store」。实际：`LocalAccessMiddleware` 自行返回的 400（空端口 Host）和 403（跨源/null Origin、重复 Origin、重复 Host→由 TrustedHost 处理除外、跨站 Sec-Fetch-Site、跨源预检）**不带** 这三项头；而同进程 200 响应和 TrustedHostMiddleware 返回的 400 都带。复现：`Host: 127.0.0.1:` 或 `Origin: https://evil.example` 观察响应头。影响：拒绝分支仍可被缓存或按内容嗅探（浏览器实际拦截依赖同源策略与 CORS，不等于放行），属声明与实现不一致，不改变「请求被拒绝」的结论。
  - **D-02 陈旧的「不允许」无法被服务端纠正**（P3，确认）。预期：SPEC 第 13 行「固定版本获取以实时服务端结果为准」。实际：页面若持有 `download_allowed=false` 的旧对象，`api.fileBlob` 在发请求前直接抛 409（`frontend/src/api/client.ts:66`），按钮亦按该缓存禁用（`AssetDetail.tsx:130`）；实测服务端已发布并 200 可下载时，前端不发请求、按钮仍禁用、无任何提示。反向（陈旧 true → 服务端 409）已由单元测试与浏览器验证正确。影响：本机单用户、单标签页场景下需手动刷新或重新进入详情即可自愈；不构成越权放行。
  - **D-03 文本预览按字节截断切裂 UTF-8**（P4，确认）。预期：预览内容作为数据安全呈现且可读。实际：`slice(0, 64*1024)` 后 `.text()`，边界落在 3 字节中文字符中间时产生 1 个 U+FFFD（本次实测 `len=65536`、`replacements=1`）。复现：`logs/truncate_boundary_setup.py` 构造 65,535 字节 ASCII + 「中」，浏览器预览。影响：仅最后 1 个字符显示为替换符，原文可取回（下载 66,238 字节哈希一致）；不影响安全与门禁。
- 重试记录与最终结果（保留首次失败证据，不重复计数）：
  - Playwright 第 1 次：我方在只启动 `browser-api.ps1`、未启动 Vite 的情况下执行，8 项中 1 项 `ERR_CONNECTION_REFUSED`，其余未运行。日志已被第 2 次运行覆盖，首次失败事实在此如实记录，不冒充产品缺陷。
  - Playwright 第 2 次：先启动 API 8012 与 Vite 5173，8/8 通过。
  - 前端检查曾以 `Tee-Object` 追写日志，`EXIT=0` 已记录；后端同样。
  - 原始套接字探测第 1 次使用中文标签，控制台代码页导致标签乱码但状态码可读；改用英文标签重跑并留存（`raw_probe_ascii.py`）。

## DSH 浏览器测试

- 实际使用的插件：DSH / `dsh-browser-cdp` 1.7.5，通过 `bcdp_status` 确认可用（ego-browser runtime 路径已返回），`bcdp_help`/`bcdp_doctor` 未报环境缺失。
- 实际调用的插件工具全名与调用记录位置：`bcdp_status`、`bcdp_navigate`、`bcdp_snapshot`、`bcdp_js`、`bcdp_script`、`bcdp_click`、`bcdp_fill`、`bcdp_download`、`bcdp_screenshot`、`bcdp_tab`、`bcdp_cdp`、`bcdp_page_info`。每次调用的参数与返回已随本会话留存；截图与下载落在下方证据目录。
- 浏览器版本／入口 URL／账号权限（不含凭据）：Edge 157.0.4341.42（ego-browser 驱动）；工作台 `http://127.0.0.1:5173`，测试 API `http://127.0.0.1:8012`；无账号系统，同机进程可信。

| 页面与场景 | 前置条件 | 实际步骤 | 预期 | 实际结果 | 截图／日志证据 |
| --- | --- | --- | --- | --- | --- |
| A1 空态 | 重置独立测试库 | 打开 5173 | 显示「把第一份资料放进来」与 0 份 | 与预期一致 | `screenshots/01-empty-catalog.png` |
| A2 登记来源 | A1 | 填名称/网址/许可/用途并提交 | 201 并出现在列表 | 201，提示「已登记来源…」 | `screenshots/02-source-manager.png` |
| A3 批准来源 | A2 | 勾选「已批准使用」并保存 | PATCH 200，卡片显示允许使用 | 200，提示「来源许可与使用状态已保存。」 | 同上 |
| A4 导入文本 | A3 | 选来源/名称/类型/文件，提交 | 201，显示「已导入 v1」并标注待发布 | 与预期一致 | `logs/browser-api.log` |
| A5 详情与质量 | A4 | 打开详情，切「质量」 | 三条检查均通过，规则 m1-basic-4 | 与预期一致 | `screenshots/04-text-preview-published.png` |
| A6 发布与预览 | A5 | 发布 v1，再预览 | 发布 200；预览以 `<pre>` 纯文本呈现，`<script>`/`<img>` 不执行 | 纯文本呈现，DOM 内 0 个 script/img | 同上 |
| A7 浏览器保存文本 | A6 | 点「获取 v1」 | 触发下载，文件名与字节一致 | `notes.html.txt`，146 字节，SHA 相同 | `downloads/notes.html.txt` |
| A8 CSV 引号/逗号/多行 | A3 | 导入 `quoted.csv` 并发布预览 | 表格正确还原 `"含,逗号"`、`多行\n第二行`、`引号"转义` | 与预期一致 | `logs/browser-api.log` |
| A9 浏览器保存 CSV | A8 | 点「获取 v1」 | 下载字节与源文件一致 | 87 字节，SHA 相同 | `downloads/quoted.csv` |
| B1 PNG 预览与保存 | A3 | 导入 `grid.png`，发布，预览，获取 | 图片 32×24 渲染；下载 130 字节 SHA 一致 | 与预期一致 | `screenshots/05-image-preview.png`、`downloads/grid.png` |
| B2 JPEG 预览与保存 | A3 | 导入 `grid.jpg`，发布，预览，获取 | 32×24 渲染；下载 770 字节 SHA 一致 | 与预期一致 | `downloads/grid.jpg` |
| B3 坏新版隔离且保留旧版 | A6 后 | 向同一资产导入伪装成 `.txt` 的 PNG | 新版本 201 但隔离；「最新版本 v2（已隔离）」「当前可获取 v1」；v2 获取禁用 | 与预期一致，质量报告显示 `!text.utf8 不是有效 UTF-8` | `screenshots/06-quarantined-v2-keeps-v1.png` |
| B4 撤回 | A6 后 | 填撤回原因并确认 | 200，显示「已撤回，不能再次发布」；可获取变「暂无」 | 与预期一致 | `logs/browser-api.log` |
| B5 撤回后门禁 | B4 | 直接调 publish 与 download | 409 | 409「撤回版本不能再次发布」/「该版本当前不允许下载」 | 同上 |
| B6 来源撤销后门禁 | B1 后 | PATCH 撤销批准，再取已发布版本 | 409；可交付版本消失 | 200 前置可用 → 撤销后 409，deliverable 变空 | 同上 |
| C1–C5 服务端质量门禁 | 独立测试库 | 空文件 / 坏列数 CSV / 非 UTF-8 / 伪装 PNG / BOM CSV | 前四项隔离，BOM CSV 通过 | 与预期一致（隔离状态均为 `quarantined`） | `logs/server-side-quality-probe.log` |
| D1 数据库暂不可用 | 停 PG | 刷新列表 | 健康仍 200，业务 503，界面显示可理解错误与「重新读取」 | 「暂时读不到资料 / 数据库暂不可用。」 | `screenshots/13-db-down-error-state.png` |
| D2 恢复后重试 | 重启 PG | 点「重新读取」 | 恢复列表 | 恢复为「共 34 份资料」，错误态消失 | 同上（对话内实测） |
| D3 来源登记响应丢失 | 拦截 fetch 制造丢响应 | 提交来源 | 提示不确定并停止重复登记；来源只建 1 条 | 提示「登记结果暂不确定…」，提交与字段集禁用，库内仅 1 条 | `screenshots/14-source-create-uncertain.png` |
| D4 资产登记响应丢失 | 拦截 fetch 制造丢响应 | 导入新资料 | 提示不确定并停止；资产只建 1 条 | 与预期一致，返回列表可见该资产 | `screenshots/15-asset-create-uncertain.png` |
| D5 空资产继续导入 | D4 后 | 从该资产详情「导入第一个版本」 | 沿用同一资产，产生 v1 | 已导入 v1，资产仍只有 1 个版本 | `logs/browser-api.log` |
| D6 上传响应丢失后重试 | 拦截 fetch 制造丢响应 | 提交后再点「重试导入」 | 沿用同一幂等键，只产生 1 个版本 | 提示「重试会沿用同一次导入」；重试后 201，库内 1 个版本 | `screenshots/16-upload-retry-single-version.png` |
| D7 空文件 / 超限 / 坏 CSV 校验 | 详情内导入 | 选 0 字节 / 11 MiB / 坏 CSV | 前端拦截 0 字节与超限；服务端隔离坏 CSV | 「文件为空，请检查后重新选择。」「文件超过 10 MiB，请选择较小的文件。」 | 对话内实测 + `logs/server-side-quality-probe.log` |
| E1 375 窄屏列表 | CDP 设备指标 375×812 | 观察列表 | 无横向溢出，单列 | `scrollWidth == clientWidth == 375`，`grid 343px`，0 越界元素 | `screenshots/10-mobile-375-list.png` |
| E2 375 窄屏长详情 | E1 | 打开详情并滚到底 | 弹窗自身可滚，底部操作可达 | `dialog` 可滚（scrollHeight 1101 / clientHeight 823），操作区 bottom 751 < 视口 | `screenshots/11,12` |
| E3 键盘打开/关闭与焦点恢复 | 桌面 | Tab 聚焦卡片 → Enter 打开 → Esc 关闭 | 打开成功；关闭后焦点回到原卡片 | 与预期一致（焦点回到该 `.asset-card`） | 对话内实测 |
| E4 键盘完成导入 | 桌面 | Enter 打开「导入资料」，Tab 顺序填字段，Enter 提交 | 提交成功 | 已导入 v1 | 对话内实测 |
| E5 跳过链接与 aria-live | 桌面 | 读结构 | 有 skip-link；数量用 `aria-live="polite"` | 与预期一致 | 对话内实测 |
| F1 跨源 fetch 读取 API | 从 8890 设计原型页 | `fetch('http://127.0.0.1:8012/api/v1/...')` | 被阻断 | `Failed to fetch`；服务端日志 403 | `logs/browser-api.log`（403 段） |
| F2 跨源读取 Vite 代理 | 同上 | `fetch('http://127.0.0.1:5173/api/v1/...')` | 被阻断 | `Failed to fetch` | `logs/vite.log`、`logs/browser-api.log` |
| F3 跨源普通表单 POST | 同上 | 真实 `<form enctype=text/plain>` 提交到 API | 不写入业务数据 | 服务端 403；来源数仍为 2 | `logs/browser-api.log` |
| F4 拒绝后工作台仍可用 | F1–F3 后 | 回到 5173 | 正常读取 | 34 份资料正常列出 | 对话内实测 |
| G1–G19 原始套接字 | 8012 在跑 | 19 个手工构造请求 | 见下表 | 18 项符合预期；LocalAccess 自返分支（G2/G7–G15 中的 400/403）缺安全头（D-01） | `logs/local-access-raw-probe.log` |

原始套接字结果（`logs/local-access-raw-probe.log`）：

| 用例 | 构造 | 状态码 | 判定 |
| --- | --- | --- | --- |
| normal_host | `Host: 127.0.0.1:8012` | 200 | pass |
| bad_port_host | `Host: 127.0.0.1:99999` | 400 | pass |
| empty_port_host | `Host: 127.0.0.1:` | 400 | pass（缺安全头 D-01） |
| evil_host | `Host: evil.example` | 400 | pass（带安全头） |
| suffix_evil_host | `Host: 127.0.0.1.evil.example` | 400 | pass |
| duplicate_host | 双 `Host` | 400 | pass |
| cross_origin | `Origin: https://evil.example` | 403 | pass（缺安全头 D-01） |
| null_origin | `Origin: null` | 403 | pass（缺安全头） |
| same_host_other_port_origin | `Origin: http://127.0.0.1:8001` | 403 | pass |
| cross_hostname_origin | `Origin: http://localhost:8012` | 403 | pass |
| https_origin_same_port | `Origin: https://127.0.0.1:8012` | 403 | pass |
| duplicate_origin | 双 `Origin` | 403 | pass |
| cross_site_metadata | `Sec-Fetch-Site: cross-site` | 403 | pass |
| same_site_metadata | `Sec-Fetch-Site: same-site` | 403 | pass |
| duplicate_site_metadata | 双 `Sec-Fetch-Site` | 403 | pass |
| cross_origin_preflight | OPTIONS + 跨源 Origin | 403，无 ACAO | pass |
| direct_navigation_none | `Sec-Fetch-Site: none` | 200 | pass |
| forged_forwarded_headers | `X-Forwarded-For/Host`、`X-Real-IP` | 200 | pass（伪造头不改变判定） |
| ipv6_loopback_host | `Host: [::1]:8012` | 200 | pass |

- 未测页面／路径／浏览器与理由：仅使用 Edge（项目约定的 `channel: 'msedge'`）；Firefox/Safari 未测。非回环 peer 的拒绝只在 pytest 中覆盖（`client=(非回环)`），真实网卡来源未构造（需从另一台机器发起，本机无第二环境）；`X-Forwarded-*` 伪造已用原始套接字覆盖。`/docs` 与 `/openapi.json` 只验证了可达与 12 条路径，未逐个点击 Try it out。
- 插件不可用时：未出现；本轮插件可用且被实际调用，未使用替代工具冒充 DSH 结果。

## 缺陷清单（供 GPT 逐条独立核实）

| 编号 | 等级 | 位置 | 现象 | 影响 | 建议 |
| --- | --- | --- | --- | --- | --- |
| D-01 | P3 | `backend/src/kei/api/local_access.py:59-83` 对比 `:85-91` | 中间件自返的 400/403 不带 `Cross-Origin-Resource-Policy`/`nosniff`/`no-store` | 与决策 0002 第 14 行声明不一致；不影响「被拒绝」结论 | 抽一个 `_deny(status, detail)` 统一走 `protected_send` |
| D-02 | P3 | `frontend/src/api/client.ts:66`、`AssetDetail.tsx:130` | 缓存 `download_allowed=false` 时前端短路不发请求，服务端已放行也不自愈 | 与 SPEC「以实时服务端结果为准」有偏差；不越权 | 按钮点击仍请求服务端，由 409/200 决定结果；或提示「状态可能已变化，请刷新」 |
| D-03 | P4 | `frontend/src/features/catalog/AssetDetail.tsx:45,73` | 64 KiB 按字节截断切裂多字节字符 | 末字符显示 U+FFFD；仅预览，原件完好 | 用 `TextDecoder(..., {stream:true})` 或按码点截断 |
| D-04 | P4（文档） | `docs/design/implementation-polish.md:21` | 写「浏览器 6 组回归通过」，实际 `lifecycle.spec.ts` 为 8 个 test，HANDOFF 与 CURRENT_STATE 也写 8 组 | 证据口径前后不一致，易被误读为覆盖缩水 | 改为 8 组或注明 6 组的时点 |

静态审查（未运行）另发现两项「部分实现」，见 [DEEPSEEK_CODE_REVIEW.md](deepseek-code-review.md) 的 Spec 轴第 1、2 条：撤回原因入库但无任何出口、来源状态读取失败只有提示无重试按钮。

## 结论与交接

- 对验收条件的结论（通过／不通过／证据不足，附依据）：
  1. **通过**。真实浏览器完成来源→资产→导入→质量→发布→固定版本获取→撤回；四份附件（文本/CSV/PNG/JPEG）浏览器保存后的文件名、字节数与 SHA-256 均与源文件逐一相同。
  2. **通过**。未批准来源不能发布；无许可批准被 422 拒绝；来源撤销后已发布版本立即 409 且从「可获取」消失；隔离版与撤回版不能获取；坏新版隔离且旧可交付版保留；列表「最新版本」与「当前可获取」分别展示。
  3. **通过**。空态、加载、503 错误态与「重新读取」、表单校验、三类响应丢失下的停止重复登记与幂等重试均已实测；HTTP 201 隔离未被误报为质量通过（导入结果页明确写「未通过基础检查，已保留原件并隔离」）。
  4. **通过（附 D-03）**。1440 与 375 均无横向溢出；长弹窗自身滚动且底部操作可达；键盘可完整完成打开、表单提交与关闭，焦点恢复；文本预览作为纯文本渲染，`<script>`/`<img>` 不执行。
  5. **通过**。后端 123 项（含 32 项本机访问、48 项目录/资产）与前端 7 项单元、lint、严格类型、生产构建全部通过；Playwright 8/8 复跑通过。
  6. **通过（附 D-01）**。非回环 peer、非法 Host/端口、重复头、跨源/`null`/跨站 Fetch Metadata、跨源预检、伪造转发头均按预期被拒且未写入业务数据；正常 Vite 代理、`/docs`、`/api/v1/health` 仍可用；三项监听均在 127.0.0.1。
- 「全量」对应的套件清单与遗漏情况：本轮「全量」= 后端 123 pytest + 前端 7 单测 + 8 Playwright + 本文列出的 31 个浏览器场景 + 19 个原始套接字请求。遗漏：非回环真实来源（需第二台机器）、Firefox/Safari、`/docs` 逐个 Try it out、M1 已有 JPEG Exif 边界（不在 M2 增量范围，未重复）。
- 剩余风险／修复后需重测范围：D-01 修复后需重跑 19 项原始套接字与头部断言；D-02 修复后需复验「陈旧 false→服务端已放行」与「陈旧 true→服务端 409」双向；D-03 修复后需复验 64 KiB 边界与超长文件提示；D-04 仅改文档。修复产生新候选后按 ROLES_AND_WORKFLOW 复测失败项与影响范围，旧报告不自动覆盖新实现。
- 报告、日志和截图位置（均为 E:\Codex存储 下路径）：`E:\Codex存储\KEICurator-audits\M2\evidence\deepseek-acceptance\`，其 `manifest.json` 记录 46 个文件的大小与 SHA-256，含 `logs/`、`screenshots/`、`downloads/`、`fixtures/`。
- 下一角色与任务：交 **GPT 最终技术复核**，逐条核对 D-01～D-04 与两条部分实现，决定采纳/驳回/延后；修复后由未参与开发的实际 GLM 或 Deepseek 复验失败项。本轮不提交、不 push、不合并，不进入 M3。
