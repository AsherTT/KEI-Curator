# M5/candidate-01 整阶段独立验收报告（DeepSeek / DSH）

2026-11-28。执行者：DSH 原生会话 `session-2c6abcee-305e-417e-9b64-b38941064fe7`，模型 `trae/deepseek-v4.1-flash`（推理强度 `xhigh`，权限 `danger-full-access`，审批 `never`），工作区 `E:\Codex存储\KEICurator`。请求 `c4dcac98-b381-5f35-8308-2140f4d348a9`，候选 `M5/candidate-01`。

本报告全部由本会话实测得出。双轴审查另见[双轴代码审查报告](deepseek-code-review-m5-candidate-01.md)。

## 结论

- 八项必测中 `retrieval`、`table`、`dataset`、`access`、`browser`、`regression`、`standards`、`spec` **全部完成**；前六项实测通过，后两项完成并各登记 7 / 6 项发现（无阻断项）。
- 固定候选 33/33 成员测试前后与清单 SHA-256 逐一致；HEAD 仍为 `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。
- 未发现阻断 M5 阶段验收的缺陷；建议把双轴中 2 项“中”级判断项作为后续改进登记。

## 固定对象

| 项目 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 未提交状态 | 151 项（含本轮新增报告与证据），实现文件测试前后未变 |
| Spec | `docs/development/stages/m5/spec.md`，SHA-256 `021c90c9…de708`（与请求一致） |
| 交接 | `docs/development/stages/m5/handoff.md`，SHA-256 `65569457…c2f3a`（与请求一致） |
| 实现清单 | `.tmp/m5-major-20261128/candidate-01/implementation-manifest.json`，5,838 B，SHA-256 `679e7f2e14379108c69748754a418e4f1ea1e2d00075b11c9d9023d1eca8b69f`（与请求一致） |
| 成员 | 33/33 哈希与字节数匹配；测试后复算不变 |

环境：Windows 10.0.19045、PowerShell 7.6.9、Node v24.21.0、`backend/.venv` 既有环境、Chrome 158.0.8127.38、`dsh-browser-cdp` 1.9.51。

数据库：只用 `127.0.0.1:55433/kei_curator_test`（system ID `7712719795111669484`），一次性 schema；`55432` 全程 `free`，M3 审计集群（`7708048035022225280`）保持 `shut down`。

## 执行记录

| 用例／套件 | 实际命令或操作 | 结果 | 证据绝对路径 |
|---|---|---|---|
| 成员核对 | Python 逐文件 SHA-256 + 字节数（测试前后各一次） | pass（33/33） | 本报告表格 |
| full | `KEI_M53_DETACHED=1 backend/.venv/Scripts/python.exe -X utf8 -B .tmp/m5-3-20261128/guarded-run.py full` | pass（592 passed, 192.74s） | `…\.tmp\m5-3-20261128\full-a4c56b908314\pytest.xml` |
| ruff / mypy | `-m ruff format --check .`、`-m ruff check .`、`-m mypy src` | pass（109 files；52 source files） | 本报告命令输出 |
| 前端 lint / 单测 / 构建 | `npx oxlint src tests`、`node --experimental-strip-types --test tests/unit/*.test.ts`、`npx tsc --noEmit && npx vite build` | pass（0/0；15/15；built in 246ms） | 本报告命令输出 |
| 契约 | `create_app().openapi()` 导出比对 + `openapi-typescript 7.13.0` 重生成 | pass（44 paths/80 schemas 语义一致；`schema.ts` 逐字节相同） | `…\m5-stage-review-c4dcac98\openapi-live.json`、`schema-regenerated.ts` |
| browser（三链路） | `.tmp/m5-3-pager-review-20261128/guarded-run.py browser`（14 图样本，两次运行） | pass | `…\browser-2f362f70fb3b\`、`…\browser-2201b56b672e\` |
| browser（PDF/检索） | `.tmp/m5-major-pdf-20261128/guarded-run.py browser` | pass | `…\browser-80ee879ef28d\` |
| 双轴审查 | 并行子代理 `standards-review` / `spec-review` | 完成（7 / 6 项发现，无阻断） | `…\deepseek-code-review-m5-candidate-01.md` |

计数：计划 8 项 → 完成 8、pass 6、fail 0、blocked 0、skipped 0、not run 0（standards/spec 为审查轴，完成即计入）。

## 必测项

### retrieval（通过）

真实 Docling 加工的 PDF 派生发布 + 已发布 UTF-8 文本，在真实 API 上复测（`Cache-Control: no-store` 全程一致）：

| 查询 | 命中 | 位置 | 说明 |
|---|---|---|---|
| `热成像` | 1 | 文本第 2 段，char 0–21 | 节选 `热成像巡检用 INV-204 检查逆变器。` |
| `逆变器 inv-204` | 1 | 同上 | 中英混合分词命中 |
| `季度收入` | 7（limit 5 时 5 条） | PDF 第 1 页 block 1–5 | 5 条正文命中，`text_ref`/`bbox` 齐全 |
| `english revenue` | 1 | 第 1 页 block 3，bbox `[41.32,110.47,210.45,123.07]` | 大小写不敏感 |
| `98.76` | 1 | 第 2 页 block 8 | 数字精确命中 |
| `无匹配表述 999999` | 0 | — | 无误命中 |

**Recall@5 = 1.0（5/5 有效查询均命中期望位置），无结果误命中 = 0**。PDF 命中逐条核对 `page/block/text_ref/char_start/char_end/bbox` 齐全，节选与 Docling 文本一致（抽查 5 条全部满足）。

索引：`更新索引` → “已更新 3 个可定位文档”；`IndexBuild` 返回 generation/indexer_version/built_at/indexed_documents/unlocated_documents。访问门禁：撤销文本来源许可后同一查询立即 0 条，重新批准后恢复 1 条；撤回 PDF 派生发布后 `98.76` 查询 0 条，引用导出与派生包下载均 409。

### table（通过）

14 图样本环境中的已发布 CSV：`A=松湾园区` 复合筛选 30 行、首页 25 行，翻页后固定 5 行（源行 27–31），下载 CSV 322 B（`工作表,源行,园区,期间,用量(kWh),备注,记录人`，首行 C 列为空）与 JSON 清单 6,697 B；与 M5.2 阶段实测的字节与摘要一致。XLSX 单位/期间/公式缓存状态、空值、重复列名由 targeted 用例覆盖（本轮全量包含）。

### dataset（通过）

14 张真实生成样本（1 train + 13 valid）：

- 初始“共 14 张图片”，分页器 `1–12 / 14`；仅选 `valid` → “共 13 张图片”，`1–12 / 13`，第二页 `13–13 / 13` 且仅 1 张（`pager-11.png`）——**实际跨页已点击验证**。
- 固定 valid 全量 → 对话框“当前清单固定 13 张图片”，下载清单 10,984 B：13 个成员全部 `split=valid`，首 `roof-1-valid-5.png`、末 `pager-11.png`，`result_sha256` 按实现口径独立复算一致，各成员标注数 `[2,0,1×11]`。
- 固定对话框内同样可翻页（`1–12 / 13` → `13–13 / 13`）。
- 切到表格标签（31 行）再切回，重开交付清单仍为 13 张，下载文件与首次**逐字节相同**。
- 原图字节：M5.3 阶段已逐张核对 3 个成员；本轮确认清单内 13 个成员 ID 与摘要与端点文件一致。

### access（通过）

- 文本来源许可撤销 → 检索 0 条；恢复批准（需带 `license_name`）→ 恢复 1 条。
- PDF 派生撤回 → `98.76` 0 条、引用详情与导出 409、派生包下载 409（“派生发布已永久撤回”）。
- 数据集：许可撤销/派生撤回/派生包字节损坏在 M5.3 阶段已实测（列表空、query 与 members 409、恢复后复原）；本轮沿用同一实现（文件字节未变）。
- 固定身份：三类固定交付分别绑定版本+范围，重开与下载按原条件与摘要核对；摘要不匹配 409。

### browser（通过）

`dsh-browser-cdp` 1.9.51 + Chrome 158，三次 held run，全部使用真实 Vite + 真实 uvicorn + 真实 M3 处理器：

| 场景 | 结果 | 证据 |
|---|---|---|
| 文档标签：更新索引、检索、打开引用、固定此引用、下载清单 | 通过（1 处引用，固定对话框含版本/来源/许可/发布日期） | `1440-documents-search.png`、`1440-citation-pinned.png`、`fixed-citation.json` |
| 表格标签：筛选、分页、固定、下载 CSV+JSON | 通过（30 行 → 固定 5 行） | `1440-table-pinned.png`、`fixed-table.csv/json` |
| 图片标签：14 图分页、固定 13 张、对话框翻页 | 通过 | `1440-dataset-page1.png`、`1440-dataset-pinned-page2.png`、`fixed-dataset-valid-all.json` |
| 切换标签后复查固定项 | 通过（表格固定 25 行跨标签保留；重新固定图片后计数仍为“交付清单（1）”） | `1440-dataset-repin.png` |
| 390 像素 | 通过（`clientWidth=375`，12 卡 → 翻页 2 卡，无整页溢出） | `390-dataset-paged.png`、`390-dataset-page2.png` |
| 320 像素 | 通过（`clientWidth=305`，页头导入按钮右缘 295，无整页溢出） | `320-dataset-paged.png`、`320-dataset-page2.png` |

视觉检查结论：三标签切换正常，页头标题在 320 下两行且不遮挡（M5.2 修复继续生效）；图片卡 4:3 contain 无拉伸；分页器在窄屏换行不溢出；固定对话框在窄屏可滚动且按钮可达；空态与拒绝态文案完整。

### regression（通过）

后端全量 592 passed（与三个小阶段一致）；ruff/mypy/前端 lint/15 单测/tsc+vite build 全通过；OpenAPI 44 paths / 80 schemas 与 `frontend/openapi.json` 语义一致（规范化换行后逐字节相同），重生成 `schema.ts` 逐字节相同；三条链路在浏览器中串联实测可用。

### standards / spec（完成）

并行子代理分别完成，报告见 [deepseek-code-review-m5-candidate-01.md](deepseek-code-review-m5-candidate-01.md)。Standards 7 项、Spec 6 项，均为判断项/低风险，无阻断。其中两项“中”：

1. Standards：派生包成员读取缺少统一的展开字节预算（`processing/knowledge.py:94-100`、`modules/dataset_query.py:69-73` vs `processing/table_query.py:107-109`）。
2. Spec：搜索在二次复核后可能返回少于 `limit` 的条目（`modules/knowledge.py:364-379`，已核实不可访问资产不会进入候选，仅为条数少于 limit）。

## 未覆盖与风险

- 未测 Firefox/Safari、真实物理 320 px 设备、系统缩放 125%/150%。
- 未构造真实并发验证索引互斥与失败回滚（仅有代码层判断）。
- PDF 只使用一个 2 页样本；跨页、旋转页、扫描件未覆盖。
- 表格 XLSX 与数据集损坏/撤回的破坏性序列沿用 M5.3 阶段证据（本轮相关文件字节未变）。
- 双轴审查为静态阅读，未运行测试（测试证据由本报告提供）。

## 证据位置

- 本报告：`docs/development/stages/m5/deepseek-test-report-m5-candidate-01.md`
- 双轴审查：`docs/development/stages/m5/deepseek-code-review-m5-candidate-01.md`
- 独立证据根：`E:\Codex存储\KEICurator\.tmp\m5-stage-review-c4dcac98\`（截图、`fixed-*.json/csv`、`before-after.diff`、`openapi-live.json`、`schema-regenerated.ts`）
- 运行目录：`.tmp/m5-3-20261128/full-a4c56b908314`、`.tmp/m5-3-pager-review-20261128/browser-2f362f70fb3b`、`browser-2201b56b672e`、`.tmp/m5-major-pdf-20261128/browser-80ee879ef28d`（均含 `lifecycle.json`：schema 已删、public 指纹一致、正常停库、`listener_after=false`）

## 下一角色

GPT 技术复核本报告与双轴审查后进入用户审核。未授权 commit/push/合并。
