# H4 candidate-02 测试入口修复与复验

2026-11-18。开发与自检由 GPT‑6.2‑Sol 执行。候选状态 `awaiting_glm`，独立实测与独立报告复核均为 `not run`。

## DeepSeek 补验裁定

采纳正式 PowerShell 入口 497 项通过、指定 DSH 工具可用、加工结果桌面和窄屏视觉，以及已有记录支持的 XLSX 交互。核对和发布返回 201 的请求由浏览器脚本直接发 API，实际 UI 提交待测。Python 直连 ZIP 的 200、长度与摘要成立，DSH 经不同端口的代理拿到 204 空响应，下载事件超时。两份旧 Edge trace 明示 IDM 拦截，DSH 204 的原因仍待同地址对照。原报告和原始证据保留。[DeepSeek 报告](h4-glm-supplement-01.md) · [技术复核及证据定位](h4-codex-review-02.md)

原报告称未连接 55432。进程记录、PostgreSQL 日志和 WAL 证实，`process` 先连接到业务库，`migrate` 随后使 `kei_curator` 从 `0001_catalog` 升到 `0005_official_acquisition`。事务 21844 在北京时间 14:45:58.501180 提交。既有只读快照记录新增 11 张空业务表，并对旧表新增外键引用触发器。离线核对的 WAL 窗口内，旧业务关系无引用，迁移事务也未向新增业务表写入数据行。事前逐行比对缺少基线。业务库恢复或回退须由用户另外授权。证据位于 `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/supplement-review-01/55432-readonly-impact.json`。

## 实现与自检

- 业务 `migrate`、`serve`、`process`、`recover` 检测测试环境变量，在读取业务配置及启动 uv 之前失败。正常业务会话中的命令仍按原入口运行。旧业务配置里的兼容测试 URL 字段保留可读格式，业务命令只装入应用 URL 和存储目录。
- 浏览器 API 的迁移及 XLSX worker 继续使用现有的 `TestDatabase` 身份核验和 PostgreSQL 租约。后端及前端 README 展示 55433 环境、同一运行上下文和正确入口。调研核对了 Django 的独立测试库机制及 Testcontainers 的 PostgreSQL 容器方案，现有独立实例可以复用，增加依赖会改变部署条件。[Django 测试库](https://github.com/django/django/blob/main/docs/topics/testing/overview.txt#the-test-database) · [Testcontainers Python](https://github.com/testcontainers/testcontainers-python)
- 回归实际调用 PowerShell 脚本，替身只记录业务配置读取和 uv 派发。旧入口 8 失败、2 通过，修复后 10 项通过。正式入口退出码 0，Ruff 检查、86 文件格式检查、39 入口 mypy 及 507 项 pytest 全部通过。第一次全量启动传入反斜线路径，pytest 拆分选项后临时目录无效。改用正斜线后，另一次全量 506 通过、1 项旧 HF 慢分块看门狗用例失败，原模块单独复跑 56 项通过。HF 代码沿用 candidate-01 的固定源。
- 真实开发自检在 55433 启动受保护 API。核对直连身份和 worker 租约一致后导入固定 XLSX 样本，worker 成功输出 `workbook.json` 和 `table-quality.json`。服务端口退出后成功取得新的 owner 租约。本轮没有在指定 DSH 浏览器执行下载和视觉复测。

固定源位于 `E:/Codex存储/KEICurator/.tmp/project-hardening-h4/candidate-02/source`，共 191 个成员，较 candidate-01 变更 4 个。运行副本是同级 `workspace-02`。[实现清单](h4-implementation-02.json)记录相对 H4 共同基线的 17 个变更，SHA-256 为 `99b56d594cbfe9bb3eec4a7f9fa3226e91218256b9d736210af64603daee7d41`。冻结目录的 `developer-evidence` 保存 JUnit、日志、XLSX 探针及租约结果，所对应的摘要见 `developer-evidence-manifest.json`。

## 独立复验

1. 核对候选清单与实际会话身份。只使用已核验的 `127.0.0.1:55433/kei_curator_test`、`kei_m3_audit` 和 `system_identifier=7708048035022225280`。把 `KEI_TEST_ENV_FILE` 指向 E 盘已核验的私有配置文件，保持对象目录隔离。依候选后端 README 执行实际 PowerShell `check`，核对 10 项入口回归。用合成业务配置和替身验证拒绝发生在读取配置及派发之前。已有 GLM 的 55433 保护负例、崩溃恢复和前端静态覆盖在对应源摘要一致时可复用。测试迁移、worker 及恢复用候选的受保护入口。
2. 确认 8014 和 5184 空闲，启动自有受保护 API 和同源 Vite。业务写入前核对本地有效租约上下文、API 直连和 UI 代理的 `/api/v1/_test/run` 返回同一运行 ID。在 `dsh-browser-cdp` 中实际点击 XLSX 核对提交和发布确认，再用下载按钮验证固定 ZIP。记录运行工具、版本、调用与实际视觉。覆盖许可撤销及恢复、503 提示及恢复、撤回后 409 与 UI 禁取，以及 COCO 缺图禁批与驳回、旧固定发布仍可下载。检查关键反馈的桌面、窄屏布局及键盘焦点。[原矩阵](h4-handoff.md#实际独立验收矩阵) · [现有 UI 步骤](h4-incremental-handoff-01.md#补验b指定浏览器工具和实际视觉)
3. 下载对照固定同一发布、路径和预期摘要。在撤销许可前，先用普通 HTTP 客户端分别从 API 直连和 UI 代理取得 ZIP，再用同一指定插件从同一 UI 地址实际下载。如果工具支持附加自有浏览器，比较同一浏览器二进制的原环境与新建 E 盘隔离配置，记录浏览器及配置差异。每轮保留协议、状态和原因短语、附件头、下载事件、落盘长度及 SHA-256。仅在该轮追踪明确出现 IDM 标记时归因该次拦截。第三方软件设置由用户管理。
4. 结束自有服务，确认端口退出并实际取得新租约。记录每项 `passed`、`failed`、`not run` 或已确认的 `blocked`，提交测试报告给 GPT 技术复核。旧轮补验失败证据与本候选回归证据分别保留。
