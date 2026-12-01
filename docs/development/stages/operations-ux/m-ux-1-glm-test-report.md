# M-UX.1 独立验收报告（GLM）

- 固定请求：`fe991da9-dd0f-591d-8eeb-8bc88a602be2`（independent-review）
- 候选：`M-UX.1/candidate-01`（manifest SHA-256 `2d61631d30f876637c434278574bb42a24d1e04dabbce15bf3153fc9ee0a60c4`，181 项）
- 阶段/修订：M-UX.1，协作状态 revision 149
- 实际模型：GLM-5.3-Flash（zcode-start-plan 通道，原生 DSH 会话，未用同模型子代理替代）
- 会话：`session-ccab1c7a-7601-4da7-bbf3-20680d660dfb`（relay 请求指定的接收会话，即本报告执行会话）
- 浏览器插件：DSH `dsh-browser-cdp`（`bcdp_*` 工具族；插件运行时路径 `dsh-home/profiles/desktop/node_modules/dsh-browser-cdp`）
- 日期：2026-11-29；分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`
- 前置核对：request.json / spec.md / handoff-01.md 三项 SHA-256 全部 MATCH；候选目录 181/181 与清单一致；工作树零漂移 **测试前 181/181、测试后 181/181**；`scripts/collaboration.ps1 check` 开始与结束均 exit 0（`passed revision=149`）

## 结论汇总

| 验收项 | 结论 | 备注 |
| --- | --- | --- |
| catalog | **passed** | 隔离与派生共存、固定版本链接、撤权后列表移除与受控获取均有 UI + API 证据 |
| subscription | **passed** | UI 全流程保存首条计划；并发/冲突/回滚/旧请求由固定套件覆盖 |
| browser | **passed（附限制说明）** | 必测项全部实际执行；视觉结论受模型图片输入限制，以 DOM/几何测量佐证，截图留存待 GPT 复核 |
| regression | **passed** | 套件 139 通过；静态检查、单测、构建全部 exit 0 |

## catalog（真实 PostgreSQL，55433/kei_curator_test 隔离 schema）

- **原件隔离与派生发布共存**：园区月报 XLSX 详情显示原件已隔离（SHA `bfed5edb…dfa5`）且页面明示"原件处于隔离状态，不能以派生核对解除"，同一页面派生发布 `b924cf4c…` 状态"当前可获取"（16.5 KiB，Manifest SHA `7ee76b24…e901`，ZIP SHA `947d313a…43aa`）。季度收入核对样例（PDF）最新原件"已隔离"，同时保留"查看已发布引用 · v1"入口。
- **引用/发布链接指向固定版本**：引用页固定事实为"固定版本 v1 / 来源 财务文档样本来源 / 许可 本机试验许可 / 质量 派生内容经人工核对发布 / 发布日期 2026-11-29 14:37"，并提供 `查看来源版本` 链接（`/portal/assets?asset=a718bca4…&version=92fbf642…`）；派生发布链接携带 `asset=5d73800d…&version=6773e7bc…&release=b924cf4c…` 固定输入版本。
- **撤回/撤权后受控**：以 `PATCH /api/v1/sources/dccbf869…/approval` 将财务文档样本来源 `approved_for_use=false`（HTTP 200）后：工作台该行"已发布交付"变为"来源许可受限"（派生入口移除，截图 `glm-11`）；固定引用链接 `/portal/knowledge?citation=f322ae8a…` 显示"固定引用已不可用——此引用的版本、许可或内容当前不可用"（截图 `glm-10`）；`GET /api/v1/knowledge/citations/f322ae8a…` 返回 **HTTP 409**。撤回发布路径由固定套件 `tests/test_releases.py` 覆盖（本轮 139 项内）。

## subscription

- UI 全流程（第二轮浏览器运行）：新增订阅填草稿 → 「登记或核对来源」登记 **GLM 订阅演练来源**（HF origin `https://huggingface.co` + 本机演练许可 + 已核准，`glm-07`）→ 返回后草稿保留（快照 `value=草稿往返验证`，`glm-16`）→ 目标资产选「新建接收更新的资产」→ 新资产名称「园区订阅接收资产」→ HF 目标 `glm-demo/park-monthly` · `data/report.csv` · `main` → 保存成功；订阅详情：计划=仅手动检查、来源许可=已准入、目标资产=园区订阅接收资产（`glm-09`）。
- 检查计划、事务回滚、并发重试、旧请求兼容由固定套件覆盖，代表用例：`test_first_subscription_creates_one_asset_under_concurrent_retry`（首条订阅并发重试只建一个资产）、`test_creation_idempotency_conflict_and_subscription_pagination`、`test_creation_rejects_unapproved_source_and_asset_from_another_source`（来源与目标不符）、`test_license_is_rechecked_at_queue_execution_and_result_commit`、`test_subscription_checks_do_not_modify_existing_original_or_publication`。

## browser（必测项，实际调用 dsh-browser-cdp）

两轮受保护运行：`browser-e71e1c4fc4c2`（首轮）与 `browser-69c9ad8d36b7`（补轮），均经 `guarded-run.py browser`（`KEI_M53_BROWSER_HOLD=1`，`KEI_M5_REVIEW_TTL_SECONDS=900`）伺服本轮构建 `candidate-web` 于 `http://127.0.0.1:8918/portal`。

1. 工作台 → PDF 引用：资产目录「季度收入核对样例」行"查看已发布引用 · v1"进入引用定位页（固定版本/来源/许可/质量/发布日期齐备）。`glm-01`、`glm-02`。
2. 资产库 → 园区月报 XLSX 固定派生发布及已完成人工核对：派生发布页"当前可获取"、"获取派生包"入口、Manifest/ZIP SHA；「查看发布任务」→「问题与核对」→「核对与发布」：**核对人"开发自检 Codex"，2026-11-29 14:37 完成核对**，人工核对历史"第 1 次 · 通过"。`glm-03`～`glm-06`。
3. 订阅全流程：草稿 → 补登记来源 → 返回（草稿保留）→ 新建目标 → 保存首条计划。`glm-07`、`glm-08`、`glm-09`、`glm-16`。
4. 导入表单格式说明：「导入新版本」表单明示"单文件不超过 10 MiB。此入口接收 UTF-8 文本、CSV、静态 PNG 和 JPEG。PDF、XLSX 和标注 ZIP 的已登记版本可在「加工与质量」中处理。"`glm-15`。
5. 撤销许可后固定链接拒绝：见 catalog 节；`glm-10` + HTTP 409 记录。
6. 390px 布局：CDP Emulation（同一 CDP 会话内覆盖+测量+截图）实测 `innerW=390 / scrollW=390 / overflow=false`，无横向溢出；截图 `glm-14`（780x1688 = 390x844 @2x）。

**限制与失败操作如实记录**：

- 本模型（GLM-5.3-Flash）不声明图片输入，本会话无法直接目视审读截图；布局与内容结论基于 ARIA/DOM 快照、几何测量与元素可见性完成，全部截图按轮保存，视觉复核留待 GPT（能力与角色匹配时）。
- 首轮窗口为插件原生 500x881，`Emulation.setDeviceMetricsOverride` 跨会话不生效，首轮"桌面"截图（`glm-01`～`glm-12`）实际为 500px 视口；补轮在同一 CDP 会话内取得 1280x800（`glm-13b`、`glm-15`）与 390x844@2x（`glm-14`）。首轮的 `glm-13`（1280 试图）实际仍 500x881，原样保留。
- 首轮 900s TTL 内订阅保存两次失败：来源下拉 React Query 刷新滞后 + 选择器按 value 匹配差异；第三次以 option value（UUID）完成。失败操作与恢复路径均在此记录。

## regression（命令与退出码，均自仓库根目录）

| 命令 | 结果 | 退出码 |
| --- | --- | --- |
| `KEI_M53_DETACHED=1` + `backend/.venv/Scripts/python.exe -X utf8 -B .tmp/ops-ux-01/guarded-run.py suite tests/test_subscriptions.py tests/test_releases.py tests/test_catalog.py tests/test_knowledge.py` | **139 passed** in 36.62s | 0 |
| `backend/.venv/Scripts/ruff.exe check --no-cache src tests`（Push-Location backend） | All checks passed! | 0 |
| `backend/.venv/Scripts/mypy.exe --cache-dir ../.tmp/ops-ux-01/glm-mypy src` | no issues in 52 source files | 0 |
| `frontend`：`node_modules/.bin/oxlint.cmd src tests` | 0 warnings / 0 errors（75 files） | 0 |
| `frontend`：`node_modules/.bin/tsc.cmd --noEmit` | 无错误 | 0 |
| `frontend`：`node --experimental-strip-types --test tests/unit/*.test.ts` | 15 pass / 0 fail | 0 |
| `frontend`：`node node_modules/vite/bin/vite.js build --outDir E:/Codex存储/KEICurator/.tmp/ops-ux-01/candidate-web --emptyOutDir` | built in 287ms | 0 |
| `KEI_M53_BROWSER_HOLD=1` + `KEI_M5_REVIEW_TTL_SECONDS=900` + `guarded-run.py browser`（两轮） | 每轮正常退出 | 0 |

- 套件证据：`.tmp/ops-ux-01/suite-91974337653f/`（`pytest.xml`、`check.log`、`lifecycle.json`：`schema_removed=true`、public 指纹前后一致、before/after `shut down`、`original_after` `shut down`、`listener_after=false`、`other_clients=0`）。
- 浏览器两轮 lifecycle（`browser-e71e1c4fc4c2`、`browser-69c9ad8d36b7`）同上全部一致；两轮 schema `m53_e71e1c4fc4c2`、`m53_69c9ad8d36b7` 均已清理。
- 与 handoff 命令的偏差仅一处：vite build 追加 `--emptyOutDir`（清空既有输出目录，保证浏览器伺服的是本轮构建；不影响候选源文件）。
- 环境隔离：TEMP/TMP/TMPDIR/NODE_COMPILE_CACHE 指向 `.tmp/ops-ux-01/glm-evidence`；`PYTHONDONTWRITEBYTECODE=1`；55432 全程未触碰（`original_before=original_after=shut down`）；仅使用 55433/kei_curator_test 的一次性 schema。

## not run / blocked

- 无 blocked 项。四项验收均已实际执行。
- 单列说明：同资产旧版本发布的 HTTP 获取路径未在本轮 UI 单列演练（固定套件 `tests/test_releases.py` 覆盖）；截图视觉复核受模型能力限制（见 browser 节），已留存全部原始截图。

## 证据索引

- 首轮浏览器：`.tmp/ops-ux-01/browser-e71e1c4fc4c2/`（`glm-01`～`glm-11` 截图、`lifecycle.json`、`browser-endpoints.json`、`check.log`、`portal.log`）
- 补轮浏览器：`.tmp/ops-ux-01/browser-69c9ad8d36b7/`（`glm-13`～`glm-16` 截图、`lifecycle.json`、`browser-endpoints.json`、`check.log`、`portal.log`、样本产物）
- 套件：`.tmp/ops-ux-01/suite-91974337653f/`
- 静态/前端临时目录：`.tmp/ops-ux-01/glm-evidence/`、`.tmp/ops-ux-01/glm-mypy/`
- 本报告：`docs/development/stages/operations-ux/m-ux-1-glm-test-report.md`
