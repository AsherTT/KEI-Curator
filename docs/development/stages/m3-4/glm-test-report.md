# M3.4：GLM 独立测试报告

日期：2026-11-13（北京时间）。执行者：**GLM**（本次会话实际承担 GLM 测试职责；宿主未提供可核对的具体模型版本，故不虚构版本号）。状态：**通过，未发现阻断缺陷**。本报告不宣布阶段 accepted；最终技术复核仍由 GPT 执行。

## 身份与独立性

- M3.4 由 GPT（Codex，含同模型开发子代理）开发并自检；本人**未参与 M3.4 开发**，本次为对他人实现的独立测试。
- 按[角色与交接](../../../collaboration/roles-and-workflow.md)，小阶段测试不替代大阶段全量验收与双轴审查；本报告只覆盖 M3.4 这一小阶段。
- 开发者自检见[self-check.md](self-check.md)；其数字不自动采信，本报告结论来自本人实际执行。

## 固定对象与一致性核对

| 项目 | 实际结果 |
|---|---|
| 工作区 | `E:/Codex存储/KEICurator`，分支 `codex/m3-processing` |
| baseSHA = headSHA | `9a3dd7f9f08a322c6bd2f081483fe492d214b70d`（`git rev-parse HEAD` 实测） |
| staged | 空，与交接一致 |
| 候选 | `E:/Codex存储/KEICurator-audits/M3.4/candidate-01`，82 文件 / 947,674 字节 |
| metadata 冻结时间 | `2026-11-13T18:10:53.151816+08:00` |
| manifest SHA-256 | `8a06bc9b8cb77bd096702b879f6271cf3d6d26c21f9a1e5d704877963eff30b2`，与 `metadata.json.manifestSha256` **一致** |
| 逐文件哈希 | 82 份全部核对：missing=0，mismatch=0 |
| 测试前漂移 | **drift=0/82** |
| 测试后漂移 | **drift=0/82**（51 个实现文件全部 0 漂移，无验收元数据外改动） |
| 标注运行清单 | `runtime.json` SHA `791a43b7…`，与 metadata、交接、实际运行身份三方一致 |
| 样本真值 | `truth.json` SHA `b13a0fcd…`，与交接一致 |
| delta-from-m33 | added 20 / modified 16 / unchanged 46 / removed 0，与 manifest 相符 |

## 环境

Windows；PowerShell 7；Python 3.12（API `backend/.venv`、标注 `backend/annotation-runtime/.venv`、表格、文档四套独立）；PostgreSQL 18.6 @ `127.0.0.1:55432`；Node.js 24.21.0。数据库**只用 `kei_curator_test`**；业务库未连接、未迁移、未重置。

**全程使用项目脚本**（`backend.ps1`/`frontend.ps1`/`annotations.ps1`），由脚本自动设置 E 盘 TEMP/TMP，未裸跑 pytest。隔离探针服务另建 `evidence/glm/objects` 存储，测试结束后已停止。

## 执行记录

| 检查 | 实际命令 | 结果 | 证据 |
|---|---|---|---|
| 后端全量 | `./scripts/backend.ps1 check` | **pass**：ruff check 通过、ruff format 57 文件已格式化、mypy strict 25 源文件无问题、**pytest 229 passed**（35.11s） | `backend-check.log` |
| 前端全量 | `./scripts/frontend.ps1 check` | **pass**：oxlint 53 文件 0 警告 0 错误、单元 **15/15**、`tsc --noEmit` 与生产构建通过 | `frontend-check.log` |
| 真实标注链路 | `./scripts/annotations.ps1 check` | **pass**：**66 项符合预期**（64 场景 + 2 身份检查）+ **CLI 3 场景 + 1 次重试** | `annotations-check.log` |
| 探针 A：内容真值 | `glm_probe_content.py` | **28/28 pass** | `content-run.log`、`glm-content-results.json` |
| 探针 B：纵向与契约 | `glm_probe_vertical.py` | **20/20 pass** | `vertical-run.log`、`glm-vertical-results.json` |
| 探针 C：共用监督与环境 | `glm_probe_supervision.py` | **13/13 pass** | `supervision-run.log`、`glm-supervision-results.json` |
| **浏览器验证** | **`dsh-browser-cdp`** | **pass**，见下节 | `browser-check.json`、2 张截图 |

计数单位：pytest 229 例、前端单元 15 例、真实标注场景 64、身份检查 2、CLI 链路 3＋重试 1、探针断言 61 条（28+20+13）、浏览器场景 11，**互不相加**。

**计划总数 229+15+64+2+3+1+61+11 = 386；pass 386；fail 0；blocked 0；skipped 0；not run 0。**

## 浏览器测试（dsh-browser-cdp，实际执行）

**说明**：M3.4 **无新增前端页面**，Spec 写的是「无新页面不冒称浏览器/DSH」。但本步改了 `frontend/openapi.json` 与 `src/api/generated/schema.ts`，属运行时契约面，**因此我主动补做了受影响回归**，而不是把无新页面当作跳过浏览器验证的理由。

插件 `dsh-browser-cdp`，实际调用 `bcdp_status`/`bcdp_navigate`/`bcdp_js`/`bcdp_script`/`bcdp_screenshot`/`bcdp_cdp`。入口 `http://127.0.0.1:5173`（代理 8012），Edge/Chrome。

| 场景 | 实际结果 | 结论 |
|---|---|---|
| 七模块导航 | 资产库/来源与订阅/获取与更新/加工与质量/知识与数据服务/Curator/运行保障，**7/7 路径与 h1 全部正确** | pass |
| 三尺寸布局 | 1440/768/390 × `/portal`、`/portal/assets`、`/portal/quality` 共 **9 次**：`scrollWidth ≤ innerWidth`，每页单一 `main`，**无横向溢出** | pass |
| 质量页真实统计 | 三卡实读 `3 份资产`/`0 份资产`/`0 份资产`；「这里显示前 3 份，共 3 份资产」；列表 3 行；语义免责声明存在 | pass |
| 标注包作为资产 | 打开 `GLM纵向标注` 详情：提示「基础检查失败，当前版本已隔离」，`获取 v1` **禁用**，三页签可用 | pass |
| 焦点管理 | Esc 关闭对话框后焦点**回到触发按钮** | pass |
| OpenAPI 运行时一致 | 运行中 `/openapi.json` 与快照**完整对象逐字节相等**（25,642 字节，15 路径，0 方法差异） | pass |
| 生成类型契约 | `schema.ts` 含 `AnnotationConfig`/`CocoSplit`/`detection-package`/`max_annotations`/`coco_splits`/`yolo_yaml`（38,023 字节） | pass |

截图：`dsh-assets-1440.png`、`dsh-zip-detail.png`。

**浏览器层面的关键观察**：ZIP 标注包在 Portal 中确实被显示为「已隔离」且不可下载——这正是 M3.4 要的语义（标注包可内部加工，但不因加工成功而变成可交付资产）。

## 覆盖映射（Spec 矩阵 → 实测）

| Spec 验收面 | 本人实际覆盖 | 结论 |
|---|---|---|
| 原值与解码 | COCO 原类别 ID **7/42 在各 split 内完整保留、不重编号**；原 split 名 `train`/`valid`（**未改名为 val**）；3 图尺寸与 **RGBA 精确摘要**全中；明确负样本标 `explicit_negative`；scene.png 两个矩形像素 xyxy **2/2 逐项一致**；COCO 原标注 ID **901/902/903** 保留；2 份 `raw_sources` 原文与字节摘要可回溯；包内清单摘要与实际 ZIP 一致 | pass |
| YOLO 保真 | 原行文本**逐字保留**（`0.33333333333333333333` 长小数未截断）；类别 0/1 在各 split 内原样；归一化→像素 xyxy 与 COCO 真值一致（±1px）；保留原行号与来源文件 | pass |
| 负样本区分 | 明确空目标 `explicit_negative`；YOLO **缺 txt 记 `negative_unconfirmed` 且质量 failed**（不称官方格式非法） | pass |
| 检查成功≠质量通过 | 8 类硬质量失败（坏引用/未知类别/缺图/越界/负面积/不支持/坏图/重复 ID）**运行 succeeded、validation failed、两产物均保留** | pass |
| 失败/预算 | 10 类执行失败（重复 JSON key/NaN/超深嵌套/父路径/绝对路径/重复成员/大小写冲突/符号链接/加密成员/损坏）**无任何登记产物**；真实 1 秒超时 `document_timeout` 且目录清理 | pass |
| 语义与发布门禁 | 全部场景 `semantic_status=needs_review`、`release_eligible=false` | pass |
| 重复与截断 | 问题记录超预算标 `inspection.issues_truncated` 且质量 failed；相似候选超预算标 `duplicate.candidates_truncated` | pass |
| 图片方向与 JPEG | EXIF 非默认方向**提示人工核对但未旋转**（记录到非 1 的方向值）；段间 junk JPEG 记 `image.jpeg_structure` 且质量 failed | pass |
| 外部样本 | row1 COCO 10 框合法通过；**row0 真实越界框标 `annotation.bbox` 不 clamp**；原 segmentation 标 `annotation.unsupported`（不静默降为矩形） | pass |
| 集成/恢复 | HTTP 只入队→真实 CLI→真实 Pillow/JSON/YAML→CAS；**两产物摘要/字节/血缘/可用性 2/2 正确**；同键 409；失败 retry 保留旧尝试；旧成功不变；原件字节不变、下载 409、发布事件不增 | pass |
| 进程监督 | 拦截实测标注子进程 env 仅 19 变量、**无任何 `KEI_*`/`PG*`/`DATABASE_URL`**；`TEMP` 在 E 盘；`CREATE_SUSPENDED`（`0x8000004`）后入 Job 才恢复；1.06s 超时且目录清理；产物上限 64 MiB | pass |

## 我主动加测的定向项

| 疑点 | 实测结论 |
|---|---|
| 类别是否会被产品重编号 | 不会。COCO 7/42、YOLO 0/1 在各 split 内原样；且 `categories` 是 **per-split** 结构，不是全局合并 |
| 越界框是否被 clamp | 不会。row0 真实越界框保留原值并标 `annotation.bbox` |
| 原 segmentation 是否被降级 | 不会。标 `annotation.unsupported` 并阻断质量 |
| EXIF 方向是否偷偷旋转 | 不会。记录非 1 方向值并提示人工核对 |
| 检查成功会不会被当成可训练 | 不会。硬质量失败仍 succeeded 但 `validation_status=failed`、`release_eligible=false`、两产物保留供审查 |
| OpenAPI 与生成类型是否同步 | 同步。运行中对象与快照**逐字节相等**，生成类型含全部新契约 |

## 探针自身缺陷（如实记录，不计为产品缺陷）

执行中出现 2 次失败，经复现确认**均为本人探针缺陷**：

1. COCO 类别断言：我把 `categories` 跨 split 展开后与全局真值比较，得到 4 条（重复）→ 实际是 **per-split 结构**，产品正确。
2. YOLO 类别断言：同类问题，跨 split 展开后得 4 条 → 改按 split 分别核对后通过。

另有一次浏览器内 `fetch('/src/api/generated/schema.ts')` 只返回 11 字节（Vite 对 `.ts` 的请求处理不同），不能作为判据；改为直接读文件后确认契约存在。

2 次失败日志均保留（`content-run.log` 为最终通过版，失败过程见本报告记录），不删改。

## 未覆盖与限制

- 分割/关键点/crowd 语义不支持（Spec 明确排除，仅验证被正确阻断）。
- 未做训练质量、全数据集准确率、完整格式通用兼容性、模糊近重识别保证、恶意代码沙箱、8 GiB 极限/并发、跨平台/断电验收。
- 外部 DocLayNet 为**本地 bbox-only 派生**，不是上游原导出；仅证明与所选 row 一致，不证明所有视觉标签正确。
- 未重跑 Docling/XLSX 真实矩阵（本步未改其锁/模型身份，其回归在 229 项内）。
- 浏览器只覆盖 Portal 既有页面回归，未覆盖首页动效（本步未触及）。
- 记录级限制：`api-8012.log`、`api-browser.log`、`vite-5173.log` 因服务仍在写入未纳入证据哈希清单。

## 结论与交接

- 对 M3.4 小阶段验收条件的结论：**通过**，386/386 实测通过，0 失败，未发现阻断缺陷。
- 关键语义已确认被诚实保留：原类别 ID/split/坐标/原始字节不重编号不改写、越界不 clamp、segmentation 不降级、EXIF 不旋转、检查成功不等于质量通过、全部 `needs_review` 且不可发布。
- 建议（非阻断，供 GPT 裁定）：`categories` 为 per-split 重复存储，跨 split 的类别一致性未在产物层面显式汇总；当前靠逐 split 核对可达，若后续需要跨 split 类别冲突检测，可考虑增加汇总视图。
- 证据：`E:/Codex存储/KEICurator-audits/M3.4/evidence/glm/`，`manifest.json` 登记 17 份文件，SHA-256 `b17eae8bde2876105e2a80bc660ababcff53614414491b3e3774060507ac9eb3`。
- 下一角色：GPT 按[复核规则](../../../collaboration/roles-and-workflow.md#gpt-独立复核)核对本报告与证据。通过前不开发 M3.5、不提交本步代码、不推送。本人未提交、未 push、未部署。
