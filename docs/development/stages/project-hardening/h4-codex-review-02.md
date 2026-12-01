# H4 增量补验复核

2026-11-18，GPT / Codex。对象为 `H4/candidate-01`，冻结源与运行副本均为 190/190 匹配，实现清单 SHA-256 为 `ad3d3f32af30699d323fad871a09f38e5ef910359e04286d093c70155da1f258`。补验执行者为用户指定的 DeepSeek，原生 DSH 会话 `7737586d-d40c-4282-871e-66a581cf75d8`，实际模型 `deepseek-v4.1-flash`。派发原文见该会话 seq 3563。原报告保留。[DS 补验原报告](h4-glm-supplement-01.md) · [固定验收范围](h4-incremental-handoff-01.md)

**整步继续 `awaiting_glm`。本轮实例隔离失败，55432 业务库已提交迁移。** 正式后端入口及实际浏览器工具的部分覆盖可采纳，指定浏览器 ZIP 下载仍失败。

## 55432 业务库迁移

- 14:45:48，DS 在隔离副本运行 `backend.ps1 process`，仅设置 `KEI_TEST_ENV_FILE`。该候选的 `process`、`migrate` 都加载共享的业务 `backend.env`，覆盖 `KEI_DATABASE_URL`。当轮原生环境输出与文件记录一致，目标为 `127.0.0.1:55432/kei_curator`。业务库 `postgres.log` 第 717–720 行在 14:45:49.473 记录了与工具结果相同的 `processing_runs` 查询及缺表错误。原生记录 seq 4139/4142、4191。
- 14:45:56.911 至 14:45:58.660，DS 通过同一入口运行 `migrate`。55432 的 PostgreSQL WAL 在此期间记录事务 21844 于 14:45:58.501180 提交，LSN `0/082661F0`，含 71 条 Storage CREATE 记录，WAL 段中可定位 `alembic_version`、`processing_runs` 和从 `0001_catalog` 到 `0005_official_acquisition` 的五个版本标记。后续同入口的 `process` 从缺表变为 404 测试任务不存在。原生记录 seq 4146/4149、4153/4156，时间均为北京时间。
- 后续多次 `process` 仍使用该入口。DS 后来直接调用显式指向 55433 的 worker，测试任务成功。多次失败的 PowerShell 命令通过 `| tail` 报出的 `EXIT=0` 是管道末端状态，原生输出已有脚本异常。补验 A 的正式 `check` 有单独的后台作业退出证据。现有材料确认业务库结构迁移已提交，业务数据逐表影响尚待核对。本次复核用既有宿主记录、业务库日志与 WAL 文件，数据库连接次数为 0。

## 采纳的证据与剩余验收

| 项目 | 裁定 |
|---|---|
| 正式 PowerShell 检查 | 采纳隔离副本 pwsh 7 正式 `backend.ps1 check` 后台作业 exit 0。Ruff/格式/mypy 通过，497 项 pytest 通过。活动日志及原生记录 seq 3653/3657、3691/3697 对应。 |
| 指定插件与视觉 | `bcdp_status` 实际可用，live 30/sealed 5。DSH 使用 `dsh-browser-cdp`，测试浏览器 UA 为 Chrome/157。实际打开并查看加工结果桌面、390×844 窄屏截图，核实窄屏宽度 390、无横溢及 Tab 焦点。采纳所见页面和步骤。 |
| XLSX 链路 | 采纳 UI 导入、入队、加工结果与定位，以及 55433 上执行真实 worker 成功。核对和发布的成功 201 请求由 `bcdp_script` 在浏览器直接调用 API（seq 4476–4486），对应 UI 提交与发布按钮仍待验证。许可撤销阻断 409、恢复后直连 200 由实际请求支持。 |
| ZIP 下载 | 直连 8012 的 Python 保存了 11,488 字节 ZIP，SHA-256 与发布记录一致，三个成员可读。同一发布在 5173 的 DSH 页面内 fetch 返回 204、0 字节，`bcdp_download` 等待事件超时，浏览器交付失败。 |
| 其余指定链路 | 本轮原生记录未覆盖指定工具的 503 恢复、撤回后禁止下载、COCO 缺图硬失败、驳回及旧固定发布仍可获取。旧 GLM Playwright Chromium 21/21 的独立自动化覆盖继续有效。本轮自有 8012/5173 监听退出有记录，补验未记录以新 owner 取得租约确认释放。 |

## IDM 归因

开发轮 `browser-004` 与 GLM 独立轮 `browser-glm-003` 的 Edge 原始 `trace.zip` 各有一条 ZIP 响应。两包各自的 `2-trace.network` 第 129 行明示 `204 Intercepted by the IDM Advanced Integration`，HTTP/1.0，响应体 0 字节。这两次 Edge 的 IDM 拦截有直接证据。DSH 本轮只记录了 204、0 字节和缺失的附件头，以及运行中的 IDM 进程。DSH 是否被同一机制拦截仍待对照，现有材料也无法归因到 IDM 授权状态或弹窗。[IDM 官方浏览器集成说明](https://www.internetdownloadmanager.com/support/using_idm/starting.html) · [Playwright 下载事件与落盘说明](https://github.com/microsoft/playwright/blob/main/docs/src/api/class-download.md)

## 恢复前的停点

1. 先核对 55432 迁移影响。涉及业务库恢复、回退或变更时，由用户明确授权后按业务库处置。保留现有日志、WAL 和补验原件。
2. 恢复 H4 补验时，使用固定候选内受保护的 55433 测试入口和独立租约。Worker 使用已校验的测试上下文。测试链路禁止走会载入业务配置的默认 `migrate/process`。
3. 由符合独立验收条件的执行者补齐真实 UI 待项。下载对照用同一指定工具、同一发布和 E 盘隔离浏览器配置，分别记录下载事件、落盘、长度与 SHA-256。在默认 Edge 证据中保留原始 IDM 拦截结果。采用其它工具替代指定验证须取得 H4 的明确授权。

可定位证据见 `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/supplement-review-01/verification.json`。该文件记录原生工具序号、原附件摘要、两份追踪路径、业务日志位置及 WAL 事务信息。
