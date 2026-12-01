# M5.2/candidate-01 独立验收报告（DeepSeek / DSH）

2026-11-28。执行者：DSH 原生会话 `session-2c6abcee-305e-417e-9b64-b38941064fe7`，模型 `trae/deepseek-v4.1-flash`（推理强度 `xhigh`，权限 `danger-full-access`，审批 `never`），工作区 `E:\Codex存储\KEICurator`。请求 `37a9d8ea-0124-5885-8a4d-66fffb74ec5b`，候选 `M5.2/candidate-01`。

本报告全部由本会话实测得出，未复用开发自检结论；开发证据仅作对照。

## 结论

- `query`、`access`、`delivery`、`regression` **实测通过**。
- `browser` **交互与功能通过，320 像素视觉项发现 1 项缺陷（既有缺陷，非本候选引入）**：知识与数据服务页在 320 像素宽桌面窗口（经典滚动条占 15 px）时，页头"导入资料"按钮右缘超出内容区 13 px 并被 `.portal-shell{overflow:clip}` 裁切；同宽移动仿真（无经典滚动条）不出现该问题。表格自身独立横向滚动在 390、320 均通过。按角色规则"指定插件的必测浏览器／视觉项未通过，整步不得写为通过"，本轮 `browser` 项整体不记为通过，待 GPT 复核是否按既有缺陷处理或修复后复测。
- 固定候选 14/14 成员在测试前后与清单 SHA-256 逐一致；HEAD 仍为 `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，未提交状态测试前后一致（144 项）。

## 固定对象

| 项目 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 未提交状态 | 144 项（staged/unstaged/untracked），测试前后一致 |
| Spec | `docs/development/stages/m5-2/spec.md`，SHA-256 `ca6f0994e7287636c1ea5700d6dca798a91f2869fcd2dc661e12795e80f91cb9`（与请求一致） |
| 交接 | `docs/development/stages/m5-2/handoff.md`，SHA-256 `94db41eeb0fdfb5d244b1176d908ad072b870135ace923a94c68abc799671586`（与请求一致） |
| 实现清单 | `.tmp/m5-2-20261128/candidate-01/implementation-manifest.json`，2,552 B，SHA-256 `9b8e1f9540c0107bc869b4149be98a289ae84ca8b1a03ae7d6c8d1620b53a150`（与请求一致） |
| 成员核对 | 14/14 文件 SHA-256 与字节数全部匹配；测试结束后重新复算仍为 14/14 匹配、清单哈希不变 |

环境：Windows 10.0.19045、PowerShell 7.6.9、Node v24.21.0、`backend/.venv` 既有环境（未改锁文件）、浏览器 Chrome 158.0.8127.38、插件 `dsh-browser-cdp` 1.9.51。

数据库：只用经核实的 `127.0.0.1:55433/kei_curator_test`（system ID `7712719795111669484`），每次运行一次性 schema（`m52_<runid>`），结束 `DROP SCHEMA`、比对 public 指纹、正常停库；`55432` 全程未启动（运行前后 `55432=free`、`55433=free`）。

## 执行记录

| 用例／套件 | 实际命令或操作 | 工具及版本 | 结果 | 证据绝对路径 |
|---|---|---|---|---|
| targeted | `KEI_M52_DETACHED=1 backend/.venv/Scripts/python.exe -X utf8 -B .tmp/m5-2-20261128/guarded-run.py targeted` | pytest（既有 venv） | pass（3 passed） | `E:\Codex存储\KEICurator\.tmp\m5-2-20261128\targeted-0920d85fd27a\pytest.xml` |
| full | 同上 `full` | pytest | pass（589 passed, 186.07s） | `E:\Codex存储\KEICurator\.tmp\m5-2-20261128\full-d0f99c15e93d\pytest.xml` |
| regression（受影响套件） | 同上 `suite tests/test_knowledge.py tests/test_catalog.py tests/test_releases.py` | pytest | pass（87 passed, 20.67s） | `E:\Codex存储\KEICurator\.tmp\m5-2-20261128\suite-002fbe432ee7\pytest.xml` |
| 静态（ruff） | `backend/.venv/Scripts/python.exe -m ruff format --check .` + `-m ruff check .` | ruff（既有 venv） | pass（105 files already formatted；All checks passed） | 本报告命令输出 |
| 静态（mypy） | `backend/.venv/Scripts/python.exe -m mypy src` | mypy | pass（no issues in 49 source files） | 本报告命令输出 |
| 前端单测 | `node --experimental-strip-types --test tests/unit/*.test.ts` | Node 24.21.0 | pass（15/15） | 本报告命令输出 |
| 前端 lint | `npx oxlint src tests` | oxlint | pass（0 warnings 0 errors，73 files） | 本报告命令输出 |
| 前端构建 | `npx tsc --noEmit && npx vite build` | tsc 5.9.3 / vite 8.3.7 | pass（2379 modules，built） | 本报告命令输出 |
| API 契约 | `create_app().openapi()` 导出后与 `frontend/openapi.json` 比对；再 `openapi-typescript 7.13.0` 重生成比对 | Python 3 / openapi-typescript 7.13.0 | pass（语义完全一致；重生成 `schema.ts` 与冻结文件逐字节相同） | `E:\Codex存储\KEICurator\.tmp\m5-2-review-37a9d8ea\openapi-live.json`、`schema-regenerated.ts` |
| browser（交互/功能） | 7 次 `KEI_M52_DETACHED=1 KEI_M52_BROWSER_HOLD=1 ... guarded-run.py browser` + `bcdp_*` 实机操作 | dsh-browser-cdp 1.9.51 / Chrome 158 | pass（见下表） | `...\browser-5ccd06d2fa65\`、`...\browser-f999bd285be2\` 等 |
| browser（320 视觉） | 同上，`Emulation.setDeviceMetricsOverride` 320×844 | 同上 | **fail（1 项视觉缺陷）** | `...\.tmp\m5-2-review-37a9d8ea\final-320-tables.png`、`header-320.png` |

计数：计划 12 项（含 2 个 browser 子项）→ pass 11、fail 1、blocked 0、skipped 0、not run 0。pytest 计数按用例实例（targeted 3 / full 589 / suite 87，后者与前两者重叠，不累加）。

## 必测项

### query（通过）

在真实 Portal（Vite）+ 真实 uvicorn + 隔离 schema 上，用浏览器实际填写并提交，抓取真实请求/响应。

- CSV 复合筛选 `A=松湾园区 且 B=2026-08`：total 30，第 1 页 25 行（源行 2–26），第 2 页 5 行（源行 27–31）；`Cache-Control: no-store`。
- 混合条件 `A=松湾园区 且 C 缺失`：total 1，命中源行 27（C 为空 → 单元格缺失，界面显示"缺失"）。
- 重复列名：同一 CSV 两个"园区"表头分别作为 `A`/`E` 两列存在，列键与标签独立（frozen 用例 `test_csv_queries_preserve_multiline_coordinates_duplicates_and_delivery` 覆盖同一行为并通过）。
- 多行字段与文本保真：独立 API 探测中 `D` 列取回 `"多行\n备注"`，前导零 `001` 原样保留为字符串。
- 分页边界：`offset` 递增返回下一段源行，第 1/2 页同一行 `cells` 完全一致。
- XLSX：工作表下拉为 `["月度汇总","辅助表"]`，默认表头行 1；`月度汇总` 2 行，`C` 列"无公式缓存"（`missing_cache`）、`E` 列空值显示"缺失"；单位 `kWh`、期间 `2026-08` 来自派生发布声明，线索"用量（C1）"；`辅助表` 返回 `001`（前导零保留）。切工作表后请求体为 `{"offset":0,"limit":25,"sheet":"辅助表"}`。
- 请求错误：非法列 `Z` → 422 "筛选列不属于当前表头。"；非法 operator → 422（Pydantic literal_error）；对 CSV 指定 `sheet` → 422 "CSV 使用第 1 行作为表头，没有工作表选项。"；表头行 99（无保存单元格）→ 422 "所选表头行没有保存的单元格。"，界面显示可重试的错误提示，改回 1 后恢复"共 2 行"。
- 空结果：`A=不存在的园区` → "共 0 行 / 没有匹配的行"，"固定此页"按钮禁用。
- 数值类型与精度：frozen 用例覆盖 `9007199254740993` 大整数按 `raw_value` 原样返回、`4.500` 保留文本形态、`from_cache` 标记（3 passed）。

证据：`desktop-csv-page1.png`、`desktop-csv-page2.png`、`desktop-csv-missing-filter.png`、`desktop-xlsx.png`、`desktop-xlsx-sheet2.png`、`desktop-xlsx-missing.png`、`desktop-xlsx-header-invalid.png`、`desktop-xlsx-recovered.png`、`desktop-empty-result.png`（均在 `E:\Codex存储\KEICurator\.tmp\m5-2-review-37a9d8ea\`）。

### access（通过）

- 来源许可撤销：`PATCH /api/v1/sources/{id}/approval {approved_for_use:false}` → 200；列表随即移除该表；`query`/`download` 均 409 "此表格的版本、许可或内容当前不可用。"，响应 `Cache-Control: no-store`，正文不含被撤回数据。固定对话框切换为"固定表格已不可用"，不再提供下载按钮。
- 原件字节损坏：把已发布 CSV 的 blob 首字节改写（长度不变）后，`query` 409、列表不再包含该表；恢复字节后重新可查（同一 run 内实测）。
- 派生包损坏：把已审核发布 XLSX 的 `zip_sha256` 对应 blob 首字节改写后，`query` 409、列表移除该派生；恢复后 `query` 200（total 2）、列表恢复。
- 派生撤回：`POST /api/v1/derived-releases/{id}/withdraw` → 200；随后 `query`/`download` 均 409，列表只剩 CSV。
- 未发布版本：上传后未 publish 的版本，`query` 409，列表中不出现。
- 旧可用版本保持身份：发布 v2 后，针对 v1 的固定查询仍返回 v1 的 1 行（`111`）且 total 不变；撤回 v1 后对 v1 的固定查询与下载均 409（不替换为新版）；撤回 v2 后列表回到 v1。全程未把失效结果替换成新版交付。

### delivery（通过）

- 固定第 2 页（源行 27–31）后，`固定版本交付` 对话框显示"当前清单固定 5 行"、v1、来源与许可。
- 下载 CSV：322 B，表头 `工作表,源行,园区,期间,用量(kWh),备注,记录人`，工作表列为空（CSV 无工作表）、首行 C 列为空（缺失）；文件 SHA-256 `d924dabf5f725755275ac8d2f0b61be06e8b23365be79b681125aeab8c9c8ca8`。
- 下载 JSON 清单：与页面查询响应逐字段相同；`scope` 为固定条件，`result_sha256` 按实现口径（除 `table`/`result_sha256` 外全字段 + `target` + `input_sha256`，`sort_keys`、紧凑分隔符、UTF-8）独立复算一致。
- 修改筛选条件为"北岸园区"后重开交付清单，仍返回原固定页 5 行，下载清单与首次**逐字节相同**（`fixed.json` 与 `fixed-reopened.json` 比对 IDENTICAL）；重开请求体携带原 `expected_sha256`。
- 摘要不匹配保护：固定条件改 `offset` 后 409 "固定查询摘要不匹配，请重新核对版本和查询条件。"。
- 下载响应头 `X-Content-SHA256` 与响应体实际 SHA-256 一致（CSV 与 JSON 各自核对），`Cache-Control: no-store`，`Content-Disposition` 含固定摘要前缀。

### browser（交互通过；320 视觉不通过）

工具：`dsh-browser-cdp` 1.9.51（`bcdp_status` → `available: true`，`backendKind: none`）。实际调用：`bcdp_status`、`bcdp_navigate`、`bcdp_snapshot`、`bcdp_click`、`bcdp_fill`、`bcdp_select`、`bcdp_key`、`bcdp_js`、`bcdp_script`、`bcdp_cdp`、`bcdp_download`、`bcdp_screenshot`、`bcdp_http`、`bcdp_space`。浏览器 UA `Chrome/158.0.0.0`。视口 1440×900（桌面）、390×844、320×844（`Emulation.setDeviceMetricsOverride`）。

| 页面与场景 | 前置条件 | 实际步骤 | 预期 | 实际结果 | 证据 |
|---|---|---|---|---|---|
| 表格查询 · CSV 复合筛选/分页 | 已发布 CSV（31 行） | 选表 → 选 A=松湾园区、B=2026-08 → 查询 → 下一页 | 30 行，两页源行连续 | 符合（25+5，源行 2–26 / 27–31） | `desktop-csv-page1.png`、`desktop-csv-page2.png` |
| 固定与下载 | 上一状态 | 固定此页 → 下载 CSV → 下载查询清单 | 5 行固定，落盘摘要与响应一致 | 符合（322 B / 6,794 B，摘要一致） | `desktop-pinned-dialog.png`、`fixed.csv`、`fixed.json` |
| 改条件后重开 | 已固定 | 改 A=北岸园区 → 查询 → 交付清单 → 下载清单 | 仍为原固定 5 行 | 符合（逐字节相同） | `desktop-reopened.png`、`fixed-reopened.json` |
| 许可撤销 | 已固定 | 页面上下文撤销来源许可 → 重开交付清单 | 拒绝并提示不可用 | 符合（"固定表格已不可用"，无下载按钮） | `desktop-revoked.png` |
| XLSX 工作表/表头/单位/缺失 | 已审核发布 XLSX | 选表 → 切 `辅助表` → 回 `月度汇总` → C 缺失筛选 | 工作表可切，单位/期间显示，缺失可筛 | 符合（"无公式缓存"、`001` 前导零、`kWh`） | `desktop-xlsx.png`、`desktop-xlsx-sheet2.png`、`desktop-xlsx-missing.png` |
| 错误与恢复 | 同上 | 表头行改 99 → 查询 → 改回 1 | 422 提示后可恢复 | 符合 | `desktop-xlsx-header-invalid.png`、`desktop-xlsx-recovered.png` |
| 空态 | 同上 | A=不存在的园区 | "没有匹配的行"，固定禁用 | 符合 | `desktop-empty-result.png` |
| 390 像素 | 已发布 CSV/XLSX | 切换视口后重测 | 单列布局，表格独立横滚 | 符合（grid 单列 339 px，表 700/289 可滚，无整页横向溢出） | `mobile-390-csv.png`、`mobile-390-xlsx.png` |
| 320 像素 | 同上 | 同上 | 表格独立横滚；页头不裁切 | **表格通过**（700/219，`scrollLeft` 可移动 180）；**页头裁切**：`导入资料` 右缘 318 > 内容宽 305，超出 13 px 被裁 | `final-320-tables.png`、`header-320.png` |
| 文档检索回归 | 同一发布文档 | 更新索引 → 搜 INV-201 → 打开引用 → 固定此引用 | 检索、引用与固定可用 | 符合（1 处引用，固定对话框"下载引用清单"） | `desktop-documents-search.png`、`desktop-citation-pinned.png` |

**320 像素缺陷复现与归因**

- 现象：知识与数据服务页（文档检索/表格查询两个标签均可见）在 320 px 宽桌面窗口、纵向滚动条为经典样式（占 15 px，`clientWidth=305`）时，页头右侧 `导入资料` 按钮右缘到 318 px，超出内容区 13 px，被 `.portal-shell{overflow:clip}` 裁掉，最后一个字显示不全。截图为 `header-320.png`、`final-320-tables.png`。
- 度量：页头 `padding:8px 10px`、`gap:7px`；导航按钮 44 + 标题 105（`white-space:nowrap`，无收缩） + 右侧工具 145 = 328 > 305。其他页面标题 45–75 px（资产库 45、来源与订阅 75、加工与质量 75），同样条件下不溢出（`overflowPx = -10`）。
- 归因：标题文案与页头结构来自 M5.1 已存在的 `KnowledgePage`/`PortalLayout`；本候选 14 个成员文件不含 `portal.css` 与页头标记，`PortalLayout.tsx` 的改动只有移除两处 `planned` 标记。判定为**既有缺陷**，不是本候选引入。
- 影响面：仅 320 px 桌面窗口（经典滚动条）。320 px 移动仿真（`mobile:true`，`clientWidth=320`）时按钮右缘 318 < 320，不裁切；390 px 及以上正常。整页无横向溢出，表格可独立横滚。
- 未覆盖：Firefox/Safari、真实 320 px 物理设备、系统缩放 125%/150%。

### regression（通过）

- 后端全量 589 passed（与开发自检 589 一致）；受影响套件 87 passed（knowledge/catalog/releases）。
- 前端 15 单测、oxlint 0/0、`tsc --noEmit` 与 `vite build` 通过。
- 契约：`create_app().openapi()` 的 40 paths / 69 schemas 与 `frontend/openapi.json` 语义完全一致（无 only_live/only_snapshot，逐 path、逐 schema 无差异）；字节差异仅为本机重定向产生的 CRLF（规范化换行后逐字节相同）。用 `openapi-typescript 7.13.0` 重生成 `schema.ts`，与冻结文件逐字节相同（`8057257e…`）。
- 文档检索与交付入口在浏览器中回归通过（见上表最后一行）。

## 未覆盖与风险

- 未测 Firefox/Safari；未用真实物理 320 px 设备；未测系统缩放与高对比模式。
- XLSX 只覆盖开发自检合成的两张工作表样本，未覆盖超宽表、隐藏工作表边界（隐藏表被排除已由 frozen 用例覆盖）、合并单元格。
- 大文件与容量（Spec 明确"待有容量证据时"）不在本轮。
- 320 px 页头裁切为既有缺陷，需 GPT 判定按既有缺陷登记还是修复后复测。

## 证据位置

- 本报告：`docs/development/stages/m5-2/deepseek-test-report-m52-candidate-01.md`
- 独立证据根：`E:\Codex存储\KEICurator\.tmp\m5-2-review-37a9d8ea\`（截图、`fixed.csv`/`fixed.json`/`fixed-reopened.json`、`openapi-live.json`、`schema-regenerated.ts`、`git-status.txt`）
- 测试运行目录：`E:\Codex存储\KEICurator\.tmp\m5-2-20261128\` 下 `targeted-0920d85fd27a`、`full-d0f99c15e93d`、`suite-002fbe432ee7`、`browser-45a5e7c63045`、`browser-0e17c10c9da8`、`browser-5ccd06d2fa65`、`browser-e76183393746`、`browser-f999bd285be2`、`browser-df6aa4747235`、`browser-e054020383eb`（每个均含 `lifecycle.json`：schema 已删、public 指纹前后一致、正常停库、`listener_after=false`）

## 下一角色

GPT 复核本报告与证据；重点判定 320 px 页头裁切是否按既有缺陷处理（若需修复，修 `portal.css` 页头收缩规则后复测 320），以及是否据此推进 M5.2 阶段账本。未授权 commit/push/合并。
