# M5.3/candidate-01 独立验收报告（DeepSeek / DSH）

2026-11-28。执行者：DSH 原生会话 `session-2c6abcee-305e-417e-9b64-b38941064fe7`，模型 `trae/deepseek-v4.1-flash`（推理强度 `xhigh`，权限 `danger-full-access`，审批 `never`），工作区 `E:\Codex存储\KEICurator`。请求 `78c6fd9a-43a4-5f12-8577-3b39b20dab5f`，候选 `M5.3/candidate-01`。

本报告全部由本会话实测得出，未复用开发自检结论（开发证据仅作对照）。

## 结论

- `selection`、`access`、`delivery`、`browser`、`regression` 五项**全部实测通过**。
- 固定候选 12/12 成员测试前后与清单 SHA-256 逐一致；HEAD 仍为 `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。
- 未发现功能缺陷。320 像素下“图片与数据集”页无整页横向溢出，页头完整（M5.2 candidate-02 的修复继续生效）。

## 固定对象

| 项目 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 未提交状态 | 150 项，测试前后一致（新增文件为本轮报告与证据） |
| Spec | `docs/development/stages/m5-3/spec.md`，SHA-256 `9e6a00b5…73b18`（与请求一致） |
| 交接 | `docs/development/stages/m5-3/handoff.md`，SHA-256 `cfa3f6a6…c595`（与请求一致） |
| 实现清单 | `.tmp/m5-3-20261128/candidate-01/implementation-manifest.json`，SHA-256 `152f974f2e36c3794415569bea6487a880c40e491092b1923a4552dae0dfd713`（与请求一致） |
| 成员 | 12/12 哈希与字节数匹配；测试后复算不变 |

与 M5.2/candidate-02 对照：6 个文件修改（`bootstrap.py`、`test_releases.py`、`openapi.json`、`client.ts`、`schema.ts`、`KnowledgePage.tsx`），6 个新增（`api/dataset_query.py`、`contracts/dataset_query.py`、`modules/dataset_query.py`、`tests/test_dataset_query.py`、`KnowledgeDatasets.tsx`、`datasets.css`）。

环境：Windows 10.0.19045、PowerShell 7.6.9、Node v24.21.0、`backend/.venv` 既有环境、Chrome 158.0.8127.38、`dsh-browser-cdp` 1.9.51。

数据库：只用 `127.0.0.1:55433/kei_curator_test`（system ID `7712719795111669484`），一次性 schema `m53_*`；`55432` 全程 `free`，M3 审计集群保持 `shut down`。

## 执行记录

| 用例／套件 | 实际命令或操作 | 结果 | 证据绝对路径 |
|---|---|---|---|
| 成员核对 | Python 逐文件 SHA-256 + 字节数 | pass（12/12） | 本报告表格 |
| targeted | `KEI_M53_DETACHED=1 backend/.venv/Scripts/python.exe -X utf8 -B .tmp/m5-3-20261128/guarded-run.py targeted` | pass（3 passed, 1.74s） | `…\.tmp\m5-3-20261128\targeted-86205b7e3a40\pytest.xml` |
| full | 同上 `full` | pass（592 passed, 180.75s） | `…\full-da56dfa46075\pytest.xml` |
| ruff | `-m ruff format --check .` + `-m ruff check .` | pass（109 files formatted；All checks passed） | 本报告命令输出 |
| mypy | `-m mypy src` | pass（52 source files） | 本报告命令输出 |
| 前端 lint | `npx oxlint src tests` | pass（0 warnings 0 errors，74 files） | 本报告命令输出 |
| 前端单测 | `node --experimental-strip-types --test tests/unit/*.test.ts` | pass（15/15） | 本报告命令输出 |
| 前端构建 | `npx tsc --noEmit && npx vite build` | pass（built in 253ms） | 本报告命令输出 |
| 契约 | `create_app().openapi()` 导出比对 + `openapi-typescript 7.13.0` 重生成 | pass（44 paths/80 schemas 语义一致；重生成 `schema.ts` 逐字节相同） | `…\m5-3-review-78c6fd9a\openapi-live.json`、`schema-regenerated.ts` |
| browser（桌面） | 受控入口 `guarded-run.py browser` + `bcdp_*` | pass | `…\browser-ffc0e889dd2b\`、`…\browser-ff34347ec6c7\` |
| browser（390/320） | 同上 | pass | `390-datasets.png`、`320-datasets.png` |

计数：计划 10 项 → pass 10、fail 0、blocked 0、skipped 0、not run 0。pytest 按用例实例计（targeted 3、full 592）。

## 必测项

### selection（通过）

真实 M3 标注处理器产出、人工核对发布的 COCO 包（`detection-package`），浏览器内实测：

- **划分**：下拉为 `全部划分 / train / valid`。不带条件返回 3 张，顺序为 `train/roof-1-train-5.jpg` → `valid/roof-1-valid-5.png` → `valid/roof-1-valid-6.png`（按发布清单划分名与原图片顺序），与 `limit 1` 逐页取回的 3 页顺序一致，三页 `result_sha256` 恒为 `5d0aea98…8421`。
- **同名类别跨划分**：`组件热斑` 在 train 为 id 7、valid 为 id 9。不带划分返回 2 张（train + valid），带 `split=train` 只返回 train（标注 `[7,17]`），`split=valid` 只返回 valid（`[9,18]`）；`背板裂纹` 只存在于 train，带 `split=valid` 返回 0 张。界面同样显示“共 2 张图片”并列出两张。
- **无标注图片**：`roof-1-valid-6.png` 在未指定类别时可见，标注数为 0，界面显示“无标注”。
- **组合条件**：`组件热斑 + valid` → 1 张（`roof-1-valid-5.png`，image_id 5）。
- **全部原标注保留**：该图片仍带两条原始标注——`{id:1, category_id:9, bbox:[4,6,12,9], source:{path:"annotations/valid.json", pointer:"/annotations/0"}}` 与 `{id:2, category_id:18, bbox:[20,16,12.5,10], pointer:"/annotations/1"}`。即按类别 9 命中后，类别 18 的框也完整返回，且 bbox 与原始位置指针未改写。
- **照片原始位置**：每张成员带 `source.path`（如 `images/valid`）与 `pointer`（`/images/{index}`）。
- **空结果**：`背板裂纹 + valid` → “共 0 张图片 / 没有匹配的图片”，“固定筛选结果”按钮禁用；不存在的类别与不存在的划分同样返回 0 张（200，非错误）。
- **分页**：`limit` 默认 12、上限 24；`limit 1` 三页合计与整页一致，摘要稳定。

证据：`desktop-1440-dataset-filtered.png`、`1440-dataset-crosssplit.png`、`desktop-dataset-empty.png`。

### access（通过）

- **未发布**：`GET /api/v1/knowledge/datasets` 在发布前返回 `[]`（targeted 用例断言）。
- **另一格式**：同资产发布 `format=yolo` 的包不被发现，直接查询返回 409（targeted 用例）。
- **同一资产新发布**：发布 v2 后列表只显示 v2；对旧发布的固定下载仍返回与发布时**逐字节相同**的内容；旧发布成员可继续取回，而用新发布 ID 取同一 member ID 返回 404（targeted 用例）。
- **许可撤销**：`PATCH /api/v1/sources/{id}/approval {approved_for_use:false}` → 200；列表立即变空，`query` 与 `members` 均 409 “此数据集的版本、许可或内容当前不可用。”，界面显示“暂无可用的 COCO 发布”。重新批准（需同时给回许可名，否则 422）后恢复“共 3 张图片”——过程问题见下文。
- **派生撤回**：`POST /api/v1/derived-releases/{id}/withdraw` → 200；列表空、`query`/`members` 均 409，界面同步为空态。
- **派生包字节损坏**：把 `zip_sha256` 对应 blob 首字节改写（长度不变）后，列表变空、`query` 与 `members` 均 409；恢复字节后列表与 `query`/`members` 全部恢复 200。
- **原件/派生缺失与撤回**：targeted 用例覆盖原件 blob 改写、删除与旧原件撤回事件（3 passed）。
- **固定后身份不变**：固定清单绑定 `dataset.id` 与 `manifest_sha256`，变更筛选后重开仍返回原发布与原条件。

### delivery（通过）

- 固定 `组件热斑 + valid` 后，对话框显示“当前清单固定 1 张图片”、发布版本 v1、来源、许可与质量说明；下载清单 `fixed-dataset.json` 2,583 B，`scope={category:"组件热斑", split:"valid"}`，`result_sha256=4dde7a9a…bd793`，按实现口径（`release_id + manifest_sha256 + scope + member ids`，`sort_keys`、紧凑分隔符）**独立复算一致**。
- 改划分为 `train` 后重开交付清单，仍显示原固定 1 张（valid/组件热斑），下载文件与首次**逐字节相同**（SHA-256 `2ec4e1cf…dad5b`）。
- 固定“全部条件”后清单为 3 张，`result_sha256=81c731a7…58cc`，与筛选后的摘要不同；独立复算一致。
- **摘要不匹配**：固定条件改 `split` 后 409 “固定筛选摘要不匹配，请重新核对发布版本和条件。”；缺少 `expected_sha256` 的下载请求 422。
- **图片成员字节**：逐张下载 3 个成员，实际 SHA-256 与 `content_sha256` 全部一致（jpg 955 B / png 269 B / png 270 B），响应 `X-Content-SHA256` 与实体字节一致，`content-type` 分别为 `image/jpeg`、`image/png`；`download=true` 时带 `Content-Disposition: attachment; filename="kei-image-….png"`，非附件请求无该头，两者字节相同。UI 下载落盘文件 SHA-256 `b6dbc855…d6`（269 B）与声明一致。
- 清单下载响应 `X-Content-SHA256` 与实际文件摘要一致。

### browser（通过）

插件 `dsh-browser-cdp` 1.9.51（`bcdp_status` → `available:true`）。实际调用：`bcdp_status`、`bcdp_navigate`、`bcdp_snapshot`、`bcdp_click`、`bcdp_fill`、`bcdp_select`、`bcdp_key`、`bcdp_js`、`bcdp_script`、`bcdp_cdp`、`bcdp_download`、`bcdp_screenshot`。浏览器 UA `Chrome/158.0.0.0`，真实 Vite + 真实 uvicorn + 真实 M3 标注处理器。

| 场景 | 步骤 | 预期 | 实际 | 证据 |
|---|---|---|---|---|
| 初次进入 | 1440×900 打开 `?view=datasets` | 列出 3 张，带预览与标签 | 符合（train/valid、无标注项可见） | `desktop-datasets-initial.png`、`desktop-1440-dataset-filtered.png` |
| 筛选 | 选 `组件热斑` + `valid` → 筛选图片 | 1 张，预览正常 | 符合（预览 64×48 实际加载） | 同上 |
| 原图下载 | 下载图片 | 落盘字节与声明一致 | 符合（269 B，SHA-256 相同） | `downloaded-member.png` |
| 固定与重开 | 固定 → 改划分 → 交付清单 → 下载 | 原固定 1 张 | 符合（逐字节相同） | `desktop-dataset-pinned.png`、`desktop-dataset-reopened.png` |
| 空结果 | `背板裂纹` + `valid` | 无匹配，固定禁用 | 符合 | `desktop-dataset-empty.png` |
| 权限失效 | 撤销许可后刷新 | 列表为空、无结果 | 符合（“暂无可用的 COCO 发布”） | `desktop-dataset-revoked.png` |
| 撤回派生 | 撤回后刷新 | 同上 | 符合 | `desktop-dataset-withdrawn.png` |
| 390 像素 | 390×844 | 单列、无整页溢出 | 符合（3 卡，`scrollWidth=clientWidth`） | `390-datasets.png` |
| 320 像素 | 320×844 | 单列、页头完整、无溢出 | 符合（3 卡，`clientWidth=305`、页头导入按钮右缘 295） | `320-datasets.png` |
| 文档/表格回归 | 切标签、更新索引、搜 INV-201、看 CSV/XLSX | 均可用 | 符合（1 处引用；表格共 31 行） | `desktop-1440-tables-regression.png` |

视觉检查结论：图片卡按 `auto-fill minmax(170px,1fr)` 排布，桌面 2 列工作区（结果 + 版本信息），820 px 以下转单列，440 px 以下筛选条件转单行；预览图保持 4:3 容器内 contain，未见拉伸、遮挡或文字溢出；质量说明完整可读；320 页头标题两行、按钮完整（M5.2 修复继续生效）。

### regression（通过）

后端全量 592 passed（开发自检同数）；ruff、mypy、前端 lint/15 单测/tsc+vite build 全通过；`create_app().openapi()` 44 paths / 80 schemas 与 `frontend/openapi.json` 语义一致（规范化换行后逐字节相同），重生成 `schema.ts` 与冻结文件逐字节相同；文档检索与 XLSX/CSV 表格入口在浏览器中实测可用。

## 过程记录（如实保留）

1. 重新批准来源时首次提交 `{approved_for_use:true}` 得到 422：契约要求批准时显式提供 `license_name`（`SourceApproval.approval_requires_license`）。这是既有规则，非缺陷；带 `license_name` 重试成功。
2. 首次尝试损坏派生包时路径拼写错误（`objects/93/…` 应为 `objects/31/…`），PowerShell 报错后按实际路径重做，未影响结论。

## 未覆盖与风险

- 未测 Firefox/Safari、真实物理 320 px 设备、系统缩放 125%/150%。
- 只覆盖 1 个已发布 COCO 资产（3 张图片、2 个划分、3 个类别名）；超大类目数、>24 张分页的实际翻页按钮未在真实数据上点击（`limit` 上限 24，样本 3 张不触发分页器）。
- YOLO、重新划分、重写标注、训练包重打包与容量承诺按 Spec 明确不在本步范围。
- 浏览器运行使用合成 COCO 样本（真实 PNG/JPEG 字节），未使用外部真实屋顶巡检数据集。

## 证据位置

- 本报告：`docs/development/stages/m5-3/deepseek-test-report-m53-candidate-01.md`
- 独立证据根：`E:\Codex存储\KEICurator\.tmp\m5-3-review-78c6fd9a\`（截图、`fixed-dataset*.json`、`downloaded-member.png`、`openapi-live.json`、`schema-regenerated.ts`）
- 运行目录：`…\.tmp\m5-3-20261128\targeted-86205b7e3a40`、`full-da56dfa46075`、`browser-ffc0e889dd2b`、`browser-ff34347ec6c7`（均含 `lifecycle.json`：schema 已删、public 指纹一致、正常停库、`listener_after=false`）

## 下一角色

GPT 复核本报告与证据后处理 M5.3 门禁；M5 整阶段仍需独立全量测试、双轴审查与用户审核。未授权 commit/push/合并。
