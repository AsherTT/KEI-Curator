# M5.2/candidate-02 增量独立验收报告（DeepSeek / DSH）

2026-11-28。执行者：DSH 原生会话 `session-2c6abcee-305e-417e-9b64-b38941064fe7`，模型 `trae/deepseek-v4.1-flash`（推理强度 `xhigh`，权限 `danger-full-access`，审批 `never`），工作区 `E:\Codex存储\KEICurator`。请求 `f86b5b21-ed1d-51fc-8839-92db491ef517`，候选 `M5.2/candidate-02`。

本报告由本会话实测得出。候选 01 的查询、访问、交付与后端回归在本轮 14 项逐字节一致后引用，其余全部重跑或重测。

## 结论

- 候选 02 的唯一变更（`frontend/src/features/portal/portal.css` 在 `@media(max-width:560px)` 内为页头标题补 `min-width:0` 与 `white-space:normal`）**实测修复了候选 01 记录的 320 像素页头裁切**，且未引入新的溢出、遮挡或换行问题。
- `browser`、`regression` 两项本轮**实测通过**；`query`、`access`、`delivery` 依 14 项逐字节一致引用候选 01 证据，并对交付链路在本轮重新实测一遍（结果一致）。
- 15/15 成员测试前后与清单 SHA-256 一致，清单哈希 `8f3a839f…29b0` 与请求一致；HEAD 仍为 `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。

## 固定对象

| 项目 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 未提交状态 | 145 项（含本轮新增报告与证据目录），测试前后实现文件未变 |
| Spec | `docs/development/stages/m5-2/spec.md`，SHA-256 `ca6f0994…91cb9`（与请求一致） |
| 交接 | `docs/development/stages/m5-2/incremental-handoff-02.md`，SHA-256 `580b6c95…825d8`（与请求一致） |
| 实现清单 | `.tmp/m5-2-20261128/candidate-02/implementation-manifest.json`，2,727 B，SHA-256 `8f3a839f4f080f9de5326f9fb32fe94da745dde7d0b6917d5e95ad4cc83229b0`（与请求一致） |
| 成员 | 15/15 哈希与字节数匹配；候选 01 的 14 项逐字节未变；新增 1 项 `portal.css` |

环境：Windows 10.0.19045、PowerShell 7.6.9、Node v24.21.0、`backend/.venv` 既有环境、Chrome 158.0.8127.38、`dsh-browser-cdp` 1.9.51。

数据库：仅用 `127.0.0.1:55433/kei_curator_test`（system ID `7712719795111669484`），一次性 schema；`55432` 全程 `free`，M3 审计集群（`7708048035022225280`）保持 `shut down`。

## 变更内容（实测 diff）

```
@media(max-width:560px){ … .portal-header h1{font-size:15px}
+                         →  .portal-header h1{min-width:0;font-size:15px;white-space:normal}
```

仅此一处；`git diff` 显示为单行 CSS 声明变化，无其他改动。

## 320 像素页头（本轮核心）

实测条件：`Emulation.setDeviceMetricsOverride` 320×844，`deviceScaleFactor:1`、`mobile:false`，页面实际出现经典纵向滚动条，`innerWidth=320`、`clientWidth=305`（与交接描述一致）。

| 度量 | 候选 01（缺陷） | 候选 02（本轮） |
|---|---|---|
| 标题 `white-space` | `nowrap` | `normal`（`min-width:0`） |
| 标题盒宽 | 105（单行不收缩） | 82（两行：知识与数据 / 服务） |
| 标题右缘 / 工具区左缘 | 166 / 173（差 7 px） | 143 / 150（差 7 px，不重叠） |
| “导入资料”右缘 | 318 | **295** |
| 相对内容宽 305 | **+13（被 `overflow:clip` 裁切）** | **−10（完整可见）** |
| 右缘命中测试 | 落在裁切区外 | `elementFromPoint` 命中 `A` 元素“导入资料” |
| 整页横向溢出 | 无 | 无（`scrollWidth = clientWidth = 305`） |
| 页头高度 | 64 | 64（两行标题未撑高页头） |

几何明细（`320-tables-header.png`、`viewport-320-header.png`）：导航按钮 10–54，标题 61–143（高 38，两行），工具区 150–295，导入按钮 197–295，页头 0–305 / 高 64。标题与工具区、标题与导航按钮的矩形**均不重叠**。

宽度扫描（同一页面，320→1440，逐档实测）：320 时标题两行且不溢出；360–560 标题单行不换行（`white-space` 在 `max-width:560px` 内为 `normal`，但文字宽度足够）；561 以上回到 `nowrap`；768 以上页头高 72。**全部档位**标题右缘均小于工具区左缘（无重叠），导入按钮右缘均小于内容宽（无裁切），整页均无横向溢出。

点击验证：320 下实际点击“导入资料”→ 跳转 `/portal/assets` 并打开“导入资料”对话框（截图 `320-import-entry.png`），入口可命中、导航可用。

## 执行记录

| 用例／套件 | 实际命令或操作 | 结果 | 证据绝对路径 |
|---|---|---|---|
| 成员核对 | Python 逐文件 SHA-256 + 字节数，比对 candidate-01/02 清单 | pass（15/15；14 项未变；新增 portal.css） | 本报告表格 |
| targeted | `KEI_M52_DETACHED=1 backend/.venv/Scripts/python.exe -X utf8 -B .tmp/m5-2-20261128/guarded-run.py targeted` | pass（3 passed, 0.94s） | `…\.tmp\m5-2-20261128\targeted-01f8b783994b\pytest.xml` |
| full | 同上 `full` | pass（589 passed, 189.40s） | `…\full-f518d469f526\pytest.xml` |
| ruff | `-m ruff format --check .` + `-m ruff check .` | pass（105 files formatted；All checks passed） | 本报告命令输出 |
| mypy | `-m mypy src` | pass（49 source files） | 本报告命令输出 |
| 前端 lint | `npx oxlint src tests` | pass（0 warnings 0 errors，73 files） | 本报告命令输出 |
| 前端单测 | `node --experimental-strip-types --test tests/unit/*.test.ts` | pass（15/15） | 本报告命令输出 |
| 前端构建 | `npx tsc --noEmit && npx vite build` | pass（built in 237ms） | 本报告命令输出 |
| 契约 | `create_app().openapi()` 导出比对 + `openapi-typescript 7.13.0` 重生成 | pass（40 paths/69 schemas 语义一致；重生成 `schema.ts` 逐字节相同） | `…\m5-2-review-c02\openapi-live.json`、`schema-regenerated.ts` |
| browser（320 页头/交互） | 受控入口 `guarded-run.py browser` + `bcdp_*` | pass | `…\browser-9fdf3021163b\`、`…\m5-2-review-c02\320-*.png` |
| browser（390 / 1440） | 同上 | pass | `viewport-390-header.png`、`1440-tables.png` 等 |
| delivery 复测 | 320 与 1440 各固定并下载一次 CSV/JSON，改条件后重开 | pass | `320-fixed.csv/json`、`desktop-fixed*.csv/json` |

计数：计划 12 项 → pass 12、fail 0、blocked 0、skipped 0、not run 0。pytest 按用例实例计（targeted 3、full 589）。

## DSH 浏览器测试

插件 `dsh-browser-cdp` 1.9.51（`bcdp_status` → `available:true`）。实际调用：`bcdp_status`、`bcdp_navigate`、`bcdp_snapshot`、`bcdp_click`、`bcdp_fill`、`bcdp_select`、`bcdp_key`、`bcdp_js`、`bcdp_script`、`bcdp_cdp`、`bcdp_download`、`bcdp_screenshot`。浏览器 UA `Chrome/158.0.0.0`，真实 Vite + 真实 uvicorn + 隔离 schema。

| 场景 | 步骤 | 预期 | 实际 | 证据 |
|---|---|---|---|---|
| 320 页头 | 320×844 打开 `/portal/knowledge?view=tables` | 标题、两侧操作、导入按钮完整可见可点 | 符合（按钮 197–295，命中 A） | `320-tables-header.png`、`viewport-320-header.png` |
| 320 宽表滚动 | 选 CSV 表并横向滚动结果区 | 表格容器内滚动，整页不溢出 | 符合（600/219，`scrollLeft=200`，`scrollWidth=clientWidth=305`） | `320-tables-scrolled.png` |
| 320 导入入口 | 点击“导入资料” | 进入资产库导入流程 | 符合（跳转并打开对话框） | `320-import-entry.png` |
| 320 固定与下载 | 筛选→查询（30 行）→下一页（27–31）→固定→下载 | 5 行固定，落盘摘要一致 | 符合（CSV 322 B；JSON 25,098 B 为第 1 页 25 行） | `320-pinned-csv.png`、`320-fixed.csv` |
| 320 文档检索 | 切标签 | 页头同样完整 | 符合（右缘 310 < 320） | `320-documents-header.png` |
| 320 其他页回归 | assets/quality/sources/工作台 | 不溢出、不裁切 | 符合（四页 overflow 均 ≤ −10） | `320-page-*.png` |
| 390 页头 | 390×844 | 单行标题，按钮完整 | 符合（标题 61–166 单行，按钮右缘 365 < 375） | `390-tables-header.png` |
| 1440 桌面 | 1440×900 | 原样，标题 nowrap | 符合（`white-space:nowrap`，页头高 72） | `1440-tables.png` |
| 桌面固定/重开 | 固定第 2 页→改条件→重开交付 | 固定清单不变 | 符合（重开 JSON 与首次**逐字节相同**，6,794 B） | `1440-pinned-dialog.png`、`desktop-fixed*.json` |
| 文档检索回归 | 更新索引→搜 INV-201→固定引用→下载 | 可用 | 符合（1 处引用，下载 `kei-citation-…json`） | `1440-citation.png`、`desktop-citation.json` |

视觉检查结论：320 页头标题换行为两行，与左侧导航按钮、右侧工具区留有 7 px 间距，无遮挡、无截断、无抖动；按钮保持 98×40 完整点击区；页头高度仍为 64 px，未挤压内容；390 与桌面与候选 01 视觉一致（仅标题恢复单行）。表格区在窄屏仍是自身容器横滚，页面无横向滚动条。

## 引用与复算

- `query`/`access` 沿用候选 01 报告与本轮 14 项逐字节一致；本轮未重复 blob 损坏、撤回、许可撤销等破坏性序列（候选 01 已实测，且相关代码与测试文件字节未变）。
- `delivery` 本轮重新实测：固定第 2 页 → CSV SHA-256 `d924dabf5f725755275ac8d2f0b61be06e8b23365be79b681125aeab8c9c8ca8`（与候选 01 同条件下载逐字节相同）；JSON 清单 `result_sha256 = 6c9a94bb…12b3`，按实现口径独立复算一致；改条件后重开清单与首次逐字节相同。
- 原始断言见 `backend/tests/test_table_query.py`（3 项 targeted 全通过）；CSV 重复行与 XLSX 同名列键的期望以该文件为准。

## 过程记录（如实保留）

1. 首次 `guarded-run.py targeted` 失败：`original_before` 断言不成立——当时上一轮 held browser 运行仍占用 55433（我自己的调度顺序问题，非产品问题）。停止该 held 运行、确认 `55433=free` 后重跑，3 passed。
2. `full` 运行结束后，`guarded-run.py` 末尾的“已停库”断言失败一次：`pg_ctl stop -t 25` 在 25 秒内返回 “server does not shut down”，实际关闭在 27.8 秒完成（shutdown checkpoint `sync=25.239s`，`sync files=31917`）。随后核对：`pg_controldata` → `Database cluster state: shut down`；55433 `free`；`lifecycle.json` 中 `schema_removed:true`、`public_before == public_after`、`other_clients_before_stop:0`。判定为入口脚本 25 秒超时偏紧导致的时序断言，**不是产品缺陷**，但记录在案，供后续调整该入口的超时。

## 未覆盖与风险

- 未测 Firefox/Safari、真实物理 320 px 设备、系统缩放 125%/150%（与候选 01 相同的未覆盖项）。
- 标题换行后 320 px 页头为两行，属预期行为；未验证超长页面标题（当前标题最长 7 字）在两行下的极端情况。
- 候选 01 遗留的未覆盖项（超宽 XLSX、合并单元格、容量）不在本增量范围。

## 证据位置

- 本报告：`docs/development/stages/m5-2/deepseek-incremental-test-report-m52-candidate-02.md`
- 独立证据根：`E:\Codex存储\KEICurator\.tmp\m5-2-review-c02\`（截图、`320-fixed.csv/json`、`desktop-fixed*.csv/json`、`openapi-live.json`、`schema-regenerated.ts`、`desktop-citation.json`）
- 运行目录：`…\.tmp\m5-2-20261128\targeted-01f8b783994b`、`full-f518d469f526`、`browser-9fdf3021163b`（均含 `lifecycle.json`）

## 下一角色

GPT 复核本报告与证据，判定 M5.2 阶段门禁；若认可，320 像素页头项可结案。未授权 commit/push/合并。
