# M1 修复增量测试报告（Deepseek）

> 只报告真实执行结果。未运行、受阻和跳过分别列明；服务能启动不等于测试通过。
>
> **执行角色**：Deepseek（用户已授权在 GLM 限额期间接手独立验收；见 HANDOFF.md「本次独立增量要求」与新 AGENTS.md）。**实际模型**：`workbuddy/deepseek-v4.1-flash`（DSH Web GUI `http://127.0.0.1:62499`）。本报告不替代原 GLM 对 candidate-01 的记录，也不改写原报告；原报告原文与哈希保持。
>
> 前序会话（同一接手任务、模型 `zcode-start-plan/GLM-5.3-Flash`）已执行 `migrate` 与 `check`（50 passed），其结果在本报告中如实标注为「前序会话执行、本轮核对日志」，不冒称由本轮模型重新执行。

## 测试对象与计划

- 任务／Spec 与验收条件：M1 修复增量，见 [SPEC.md](SPEC.md)「修复增量另覆盖」与 [HANDOFF.md](HANDOFF.md)「本次独立增量要求」1–6 条。
- 验收对象：实现提交 `522624d255aaa4641b1ee92592a6f21602112467`（`feat(资产): 建立本地数据闭环并修复质检边界`），工作区实现零变更；文档增量按 `reviewer-policy-update-manifest.json`（62 文件，含 15 个角色规则文档）单列。
- 候选快照：`E:\Codex存储\KEICurator-review\M1\candidate-03`（60 文件，含 5 个实现文件修复）。
- 哈希核对：
  - `candidate-03` 清单 60/60 与工作区逐文件 SHA-256 一致（测前）。
  - 实现文件（backend/src、backend/tests、backend/migrations、scripts、pyproject、uv.lock）**27 个文件全部与 HEAD 提交一致**，其中与 candidate-03 清单唯一差异是 `backend/README.md`——该文件属角色规则文档增量（reviewer-policy-update），**非实现文件**，已单独核对。
  - `reviewer-policy-update-manifest.json` 62/62 与工作区一致。
  - 两份原 GLM 报告 SHA-256 与 candidate-03 metadata 记录一致（`459353ae…`、`5f7a746a…`），原文未被改写。
- 测试时间与环境：2026-11-09 15:04（migrate/check，前序会话）与 21:00–21:15（本轮 HTTP/浏览器）。Windows；PowerShell 7.6.9；Python 3.12.10；PostgreSQL 18.6（`127.0.0.1:55432`，pg_ctl PID 5496）；API `http://127.0.0.1:8878`（新进程 PID 19292，19:28:17 启动，加载 `m1-basic-2`）。
- 覆盖映射：HANDOFF 第 2–5 条 → 下表 A–F 组。
- 不在本轮范围：M1 已在 candidate-01 轮全量覆盖且未变更的功能（许可门禁、撤回、并发、数据库停启等）。交接单第 3 条明确「原实现未变部分可在核实后复用旧报告，修复差异须实际复测」；本轮据此复用原 GLM 报告对未变部分的结论，并单独复测全局 10 MiB 限制回归。

## 执行记录

| 组 | 用例／套件 | 实际命令或操作 | 结果 | 证据绝对路径 |
|---|---|---|---|---|
| A | 依赖同步、迁移、静态检查与测试（**前序会话执行，本轮核对日志**） | `scripts/postgres.ps1 start`；`scripts/backend.ps1 migrate`；`scripts/backend.ps1 check` | pass（`50 passed in 7.13s`；Ruff `All checks passed`、22 文件已格式化、mypy `no issues in 15 source files`；alembic `0001_catalog`） | `evidence\glm-incremental-run\glm2-check.log`、`glm2-postgres-start.log` |
| A2 | 修复版进程识别（非旧 8877） | 查 8877/8878 占用；`Get-CimInstance` 取命令行；读 `/openapi.json` 的 `QualityReport.rule_version` | pass（8877 空闲；8878 = `uvicorn ... --port 8878`，PID 19292，19:28:17 启动；OpenAPI `rule_version` 默认 `m1-basic-2`） | `glm2-uvicorn-8878.log`、`bcdp-status.json` |
| B1 | APNG 有效两帧 → 隔离 | POST `/assets/{id}/versions` 上传 `apng-valid-2frame.png`（Pillow `save_all` 生成，实测 `mime=image/apng, n_frames=2`） | pass（201、`status=quarantined`、`image.frames` failed："本阶段仅支持单帧 PNG/JPEG，不支持 APNG。"、`rule_version=m1-basic-2`） | `glm2-http-incremental.json` `A_apng` |
| B2 | APNG 第二帧损坏 → 隔离 | 上传 `apng-corrupt-second.png`（fdAT 中部翻 2 字节且 CRC 不匹配；Pillow 实测第 1 帧 `load ok`、第 2 帧 `OSError: broken data stream`） | pass（201、quarantined、`image.frames` failed） | 同上 |
| B3 | APNG 帧数声明失真（acTL 声明 1、实际 2 帧）→ 隔离 | 上传 `apng-declared1-actual2.png`（重写 acTL 为 1 并重算 CRC；Pillow 实测 `n_frames=1` 但 `mime=image/apng`） | pass（201、quarantined、`image.frames` failed）。**关键**：此样本 `n_frames==1`，拦截由 MIME 判定生效，正是 spec「即使帧数声明为 1 也隔离」 | 同上 |
| B4 | 隔离版本禁止发布 | POST `/versions/{id}/publish`（对 B1） | pass（409 `{"detail":"质量检查失败的版本不能发布。"}`） | `glm2-http-incremental.json`、`browser2-apng-publish-409-response.png` |
| B5 | 单帧 PNG/JPEG 仍可交付 | 上传 `static-single.png`(116B)/`static-single.jpg`(645B)；publish；download | pass（均 `status=ready`、`quality.passed=true`、`image.frames` passed；publish 200；下载 200 且哈希 `336be41a…` 一致） | `glm2-http-incremental.json` `B_static_*`、`browser2-static-single-success.png` |
| B6 | 旧可用发布版不被坏批次替换 | GET `/assets/{id}/published` 于 APNG 隔离后 | pass（返回 version 5 = `static-single.jpg`，均为 ready 版本；坏批次未影响可交付集） | 同上 `B_latest_after_bad` |
| C1 | 长 ASCII CSV 字段（140000 字符 > 131072）可导入/发布/下载 | 上传 `id,memo\n1,<140000×A>\n`（140011 字节） | pass（201、`ready`、无失败检查；publish 200；下载 200，`content_equal=true`、哈希一致） | `glm2-http-incremental.json` `C_long_csv_ascii` |
| C2 | 长中文 CSV 字段（70000 汉字 / 210011 字节）可导入/发布/下载 | 上传 `id,memo\n1,<70000×测>\n` | pass（201、`ready`、`csv.records: 已检查 1 个数据行`；publish 200；下载 200，`content_equal=true`、哈希 `19e1e899…` 一致） | 同上 `C_long_csv_zh`、`browser-long-zh.csv` |
| C3 | 字段上限与字节限额自洽性（补充验证） | 导入 `kei.processing.quality` 后读 `csv.field_size_limit()` | 实测 `10485760`（=10 MiB 字符）；10 MiB 字节下中文最多约 349525 字符，字符上限始终高于可达值，不会二次截断 | `probe_fieldlimit.py` 输出 |
| D1 | 全局上传限额回归（10 MiB+1） | POST 10×1024×1024+1 字节 | pass（413 `{"detail":"文件超过上传大小限制。"}`） | `glm2-oversize-regression.json` |
| D2 | 幂等回归（隔离版本同键重试） | 同 key、同字节重试 B1 | pass（返回同一版本 number=1、状态 quarantined、`rule_version=m1-basic-2`） | `glm2-http-incremental.json` `D_idempotent_quarantined` |
| D3 | 新导入规则版本一致性 | 检查本轮全部新版本 | pass（PNG/JPEG/CSV×2/APNG 均 `m1-basic-2`） | 同上 `D_rule_versions_all_m1_basic_2` |
| D4 | **旧规则记录未被改写**（spec：旧版本保留原检查报告和规则编号） | 直接查库统计 `quality_report->>'rule_version'` 分布 | pass（`m1-basic-1`: 14 failed + 14 passed = 28 条历史记录完整保留；`m1-basic-2`: 9 failed + 13 passed = 22 条新记录） | `query_rule_versions.py` 输出 |
| D5 | 旧记录同键重试返回原版本与原规则 | 以历史 key `glm-browser-png-001` + 原文件 `browser-upload.png`(sha `c357edee…`) 重试 | pass（201，返回**同一版本** `065412a0-…`，number=1，`rule_version=m1-basic-1`，未被升级） | `old-rule-idempotent.json` |
| E1 | DSH 插件可用性与版本取证（原报告缺失项，本轮补） | `bcdp_status` 并保存原始输出 | pass（`available=true`，`exitCode=0`，runtime `dsh-browser-cdp/runtime/ego-linux/bin/ego-browser.mjs`，facades `taskSpaces/browser/page` 均 object） | `bcdp-status.json` |
| E2 | Swagger 打开 8878 并加载完整端点/schema | `bcdp_navigate` → `/docs`；snapshot | pass（OAS 3.1，12 操作 + 11 schema） | `browser2-*.png` 系列 |
| E3 | **多帧拒收**：浏览器上传 APNG 并看完整响应 | Swagger `POST /assets/{asset_id}/versions`：填 asset_id/filename/幂等键 + 文件选择 `apng-valid-2frame.png` → Execute | pass（201；响应体截图可见 `rule_version=m1-basic-2`、`passed=false`、`image.frames: passed=false, detail="本阶段仅支持单帧 PNG/JPEG，不支持 APNG。"`、`status=quarantined`、`download_allowed=false`） | `browser2-apng-multiframe-rejected.png`、`browser2-apng-frames-failed.png` |
| E4 | 浏览器发布隔离版本 → 409 完整响应 | Swagger `POST /versions/{id}/publish` | pass（409 `Error: Conflict`，"质量检查失败的版本不能发布。"） | `browser2-apng-publish-409-response.png` |
| E5 | **单帧成功**：浏览器上传单帧 PNG 并交付 | 同 E3 流程，文件 `static-single.png`；再 publish；再 API 复核下载 | pass（201、`passed=true`、`image.frames passed`、`image.decode: 完整解码成功`；publish 200；下载 200 哈希 `336be41a…` 一致） | `browser2-static-single-success.png`、`browser2-static-publish-200-response.png`、`glm2-browser-delivery-verify.json` |
| E6 | **长 CSV 发布交付**：浏览器上传长中文 CSV 并交付 | 同 E5，文件 `browser-long-zh.csv`(210011B)；publish；浏览器会话内 GET download | pass（201、`passed=true`、`csv.records 已检查 1 个数据行`；publish 200；下载 200 且字节与哈希 `19e1e899…` 一致） | `browser2-long-csv-import-201.png`、`browser2-long-csv-publish-200.png`、`glm2-browser-delivery-verify.json` |
| F1 | 测试后实现哈希复核 | 逐文件 SHA-256 + `git rev-parse HEAD` | pass（实现 27 文件零变更；HEAD 仍 `522624d`） | 本轮命令输出；见「哈希」节 |
| **G1** | **边界：acTL 帧数声明异常（0 / 0x80000001）的 APNG** | 构造 IHDR+acTL+fcTL+IDAT+fcTL+fdAT+IEND（真实两帧，fdAT 解压可得 20B 第二帧数据），仅改 acTL.num_frames；上传→publish | **fail**：Pillow 发 `Invalid APNG, will use default PNG image if possible` 警告后报 `mime=image/png`、`n_frames=1`，实现判定单帧 → 导入 201 `ready`、`passed=true`、无失败检查；**publish 200 → published（成为可交付数据）** | `FINDING-apng-actl-bypass.json`、`glm2-apng-actl-edge.json`、`probe_chunks.py`、`probe_fdat_payload.py`、`gen_edge_samples.py` |

- 计数单位：pytest = 用例数；其余为独立验证组（组内多断言）。
- 计划总数：22 组。
- pass：21。
- fail：1（G1）。
- blocked：0。
- skipped：0。
- not run：0（本轮范围内）。
- 核对：22 = 21 + 1 + 0 + 0 + 0。
- **失败详情（G1）**：
  - **预期**（SPEC.md:26）：`识别为 APNG 的文件即使帧数声明为 1 也隔离`；多帧图片不在 M1 支持范围，应 `quarantined` 且禁止发布。
  - **实际**：含完整动画结构（acTL + 2×fcTL + IDAT + 带有效第二帧压缩数据的 fdAT）的 PNG，因 acTL.num_frames 被设为 0 或 `0x80000001`，Pillow 将其降级为普通 PNG（`image/png`、`n_frames=1`、`is_animated=False`，仅告警），实现据此放行并成功发布。
  - **复现**：`gen_edge_samples.py` 生成样本 → 上传 → publish；证据 `glm2-apng-actl-edge.json`（两组均为 `import_status=201, quality_status=ready, publish_status=200`）。
  - **影响**：本应被隔离的多帧内容以单帧身份进入可发布/可下载集合。属 spec 明文要求拦截的情形；虽需刻意构造畸形 acTL，但上传方完全可控这些字节，因此不是不可达的理论边界。
  - **严重性建议**：P1（实现缺陷，非 spec 空白）。门禁依赖 `Pillow.get_format_mimetype()`/`n_frames`，而 Pillow 对畸形 acTL 会静默降级；不依赖第三方判定的替代做法是扫描 chunk，出现 `acTL`/`fcTL`/`fdAT` 即隔离。
  - **范围界定**：正常 APNG（acTL=2）、帧数声明失真（acTL=1 但两帧）均被正确隔离；仅帧数字段为 0 或超大值的畸形情形绕过。本轮同时实测 `apng-actl-declared1-only` 等变体以确认边界。
- 重试记录：B5 首次通过；无失败重试。构建 APNG 样本时迭代 3 版（手工组块 fcTL 长度错误 → 改 Pillow `save_all` → 修正 fdAT 破坏偏移），属**样本构造**返工，不属被测实现失败，保留脚本 `make_apng*.py` 供复核。
- 未测项（单列，不代表通过）：
  1. **浏览器"另存为"型附件下载**未完成——无头环境 `bcdp_download` 等待下载事件超时；改用浏览器会话内 HTTP GET 取证（`bcdp_http` browser 模式，200 + 完整字节），该结果只支持 API 交付，不等于浏览器附件下载交互通过。
  2. 原 GLM 报告的未变功能（许可门禁、撤回、许可撤销、数据库停启/持久化、并发序号、迁移回退）**本轮未重跑**，按交接单第 3 条复用原报告；本轮独立核实了实现文件哈希未变（27 文件）以保证复用前提成立。
  3. APNG 超大帧数声明（`0x80000001`）等极端值未在 HTTP 层单独测；Pillow 侧另有第三方会话探针（见下节）。

## 并发改动记录（如实披露，非本轮执行）

本轮取证期间（21:12:37）发现工作区出现**非本会话创建的**文件 `backend/.tmp_probe.py`（1505 字节，未跟踪、未被 gitignore 忽略），内容是用 `tests.conftest.animated_png_bytes` 探测 acTL 声明 0/huge/损坏情形的 Pillow 行为。判断为另一会话（很可能为 GPT 复核）并行产生的探针。本会话**未执行、未修改、未删除**该文件，仅记录；它不在 `reviewer-policy-update-manifest.json` 内，按交接单「清单外新文件需检查」列为待确认项，由 GPT 复核时处置。该文件未纳入任何本轮证据。

同时记录：工作区有 15 个文档 M 状态（含 SPEC/HANDOFF/AGENTS/ROLES 等），来源为 GPT 的 `reviewer-policy-update`（metadata 时间 11:47:52 UTC = 19:47:52 北京），内容为「GLM 验收」→「GLM 或 Deepseek 独立验收」的角色措辞与流程表述更新。**实现文件零变更**已逐文件核对。其中 `SPEC.md` 的契约条文（单帧/APNG/IEND/长字段/`m1-basic-2`/旧报告保留）经逐行比对**未被削弱**，仅状态与角色措辞变化。

## DSH 浏览器测试

- 实际使用的插件：DSH `dsh-browser-cdp`，`bcdp_status` 返回 `available=true`、`exitCode=0`、runtime `.../dsh-browser-cdp/runtime/ego-linux/bin/ego-browser.mjs`、facades 三项均 object（原始输出存 `bcdp-status.json`）。**原 GLM 报告未留存该项，本轮按要求补齐。**
- 实际调用的插件工具：`bcdp_status`、`bcdp_navigate`、`bcdp_snapshot`、`bcdp_click`、`bcdp_fill`、`bcdp_upload`、`bcdp_js`、`bcdp_screenshot`、`bcdp_scroll`、`bcdp_wait`、`bcdp_http`。
- 浏览器／入口／权限：ego-browser（DSH 内置）；`http://127.0.0.1:8878/docs`；无认证（M1 边界：仅可信本机）；视口 1264×805。

| 页面与场景 | 前置条件 | 实际步骤 | 预期 | 实际结果 | 证据 |
|---|---|---|---|---|---|
| Swagger 加载 | 8878 运行 | 打开 `/docs` | 页面与端点渲染 | 一致（12 操作、11 schema、OAS 3.1） | 会话快照 + 截图 |
| APNG 导入（多帧拒收） | 来源已批准、image 资产就绪 | 填 asset_id/`browser-apng-valid.png`/幂等键，选择本地 APNG，Execute | 201 且隔离并给出原因 | 一致（`image.frames` failed + `status=quarantined` + `download_allowed=false`，响应体完整可见） | `browser2-apng-multiframe-rejected.png`、`browser2-apng-frames-failed.png` |
| APNG 发布 | 上一场景 | 填 version_id，Execute | 409 | 一致（409 "质量检查失败的版本不能发布。"） | `browser2-apng-publish-409-response.png` |
| 单帧 PNG 导入 | 同上 | 上传 `static-single.png` | 201 且 passed | 一致（`passed=true`，五项检查含 `image.frames passed`、`image.decode 完整解码成功`） | `browser2-static-single-success.png` |
| 单帧发布 | 上一场景 | Execute publish | 200 published | 一致 | `browser2-static-publish-200-response.png` |
| 长 CSV 导入 | table 资产 | 上传 `browser-long-zh.csv`(210011B) | 201 且 passed | 一致（`csv.records` 已检查 1 行，字段未被误拒） | `browser2-long-csv-import-201.png` |
| 长 CSV 发布 | 上一场景 | Execute publish | 200 published | 一致 | `browser2-long-csv-publish-200.png` |
| 长 CSV 下载 | 已发布 | 浏览器上下文 GET `/download` | 200 且内容一致 | 一致（200，正文为完整长中文 CSV） | `glm2-browser-delivery-verify.json` |

- 未测页面／路径：`/redoc`（spec 未要求）；浏览器"另存为"附件下载（见「未测项」1）。
- 插件可用，无替代工具冒充；截图均含完整响应体（本轮针对原报告「仅有表单无响应」的缺陷专门改进）。

## 结论与交接

- 对验收条件的结论：**HANDOFF 第 2–5 条增量要求通过 21 组，发现 1 组真失败（G1）**。
  - 修复方向本身正确：50 项测试、`m1-basic-2` 进程识别、标准三种 APNG 隔离+禁发+旧发布不受影响、单帧 PNG/JPEG 交付、超 131072 字符 ASCII/中文长字段导入发布下载且字节哈希一致、全局限额与幂等回归、旧规则记录未被改写（28 条历史 `m1-basic-1` 保留 + 同键重试返回原版本）。
  - **但单帧门禁可被畸形 acTL 绕过（G1）**：含真实第二帧数据的 APNG 在 acTL.num_frames 为 0 或超大值时被 Pillow 降级为 `image/png`，通过质检并被发布。这是对 SPEC.md:26「识别为 APNG 的文件…也隔离」的偏离，建议定级 **P1 实现缺陷**。
  - 据此本轮结论为 **changes_requested（增量不通过）**：修复 G1 后需重测 G1 及 APNG 相关回归；其余 21 组结论可复用。
- 未覆盖与限制：浏览器附件另存为下载（not run）；未变功能复用原 GLM 报告（依据实现哈希零变更）；未穷举所有畸形 PNG chunk 组合（G1 由针对性构造发现，提示同类"依赖 Pillow 判定"的门禁都可能被畸形输入绕过，例如 `image.format` 判定）。
- 剩余风险：`csv.field_size_limit` 为进程级全局设置，实测 20 线程读取一致、模块重载后保持，对单机单进程服务无实际风险；若未来多租户或共享进程，需改为解析器实例级配置。
- 报告、日志与截图位置：`E:\Codex存储\KEICurator-review\M1\evidence\glm-incremental-run\`（48 个文件）；逐文件哈希见 `E:\Codex存储\KEICurator-review\M1\deepseek-incremental-evidence-manifest.json`；增量 diff 证据 `evidence\glm-incremental-run\review-diff-candidate-02-to-03.patch`（53,808B）。原 GLM 证据与报告保持原样。
- 下一角色与任务：GPT 独立复核本报告与 `DEEPSEEK_INCREMENTAL_CODE_REVIEW.md`；复核通过前 M1 不设 accepted、不进入 M2、不推送。本会话**未做任何 commit/push/merge**，未修改实现、未删除他人文件。
