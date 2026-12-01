# M-UX.3 独立验收报告（DeepSeek 代 GLM 回传）

## 身份与替代说明

- **实际执行身份：DeepSeek（deepseek-v4.1-flash）**。用户在本轮明确指示"回传的角色暂时由 ds 代替"，此前 M-UX.3 验收曾被上游中断。本报告**不冒充 GLM 实测**，GLM 侧记录保持未执行。
- 会话：`session-ccab1c7a-7601-4da7-bbf3-20680d660dfb`（原指定 DSH 会话）；请求 `af699415-d12a-5672-8222-f5e33ed03d6e`
- 候选：`M-UX.3/candidate-01`，manifest SHA `0efa45b195354fec9981893d0cfc8ed8634369e133e7beb55b7a87a994aa4839` **MATCH**；183 成员 / changed 8；**零漂移 183/183（验收前后）**
- 协作检查：`scripts/collaboration.ps1 check` exit 0（`passed revision=162`）；分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`
- 浏览器：DSH `dsh-browser-cdp`（`bcdp_*`），隔离运行 `browser-9760012df9bc`（8918，fixture: xlsx/pdf/coco/yolo/blocked）

## 五项结论

| 项 | 结论 | 证据 |
| --- | --- | --- |
| layout | **passed（部分）** | XLSX `semantic-1900.xlsx` 17 项在 **2560×1304 / 1600×900 / 1440×900** 三尺寸实测：均无页面横向溢出（scrollW ≤ clientW），左右并排（左侧产物区 + 右侧核对栏 0/17），核对栏独立滚动（1440 下 scrollH 2220 vs clientH 441）；顶部含文件/固定版本/尝试/门禁徽标；「在弹窗中核对」入口可开并排弹窗（0/17）。截图 glm3-layout-2560/1600/1440、glm3-modal-entry |
| responsive | **passed** | 375×812 与 720×450（200% 窄宽等效）均**无整页横向溢出**（375=375、705=705），自动切为「证据 / 核对项」单列切换，核对栏独立滚动，返回入口可达；表格局部横滚元素存在（localScroll=1）。截图 glm3-responsive-375x812、glm3-responsive-720x450 |
| draft | **partial** | 弹窗内勾选第 1 项后进度 **0/17 → 1/17**，切换页签（产物与血缘→…）再返回**进度保持 1/17**，勾选态保留（glm3-modal-draft）；「填写核对记录」入口存在且可点击。**未完成**：核对人/范围/结论表单字段填写与跨尝试摘要隔离未取到实证（弹窗打开后点击填写核对记录时 CDP 截图超时，服务随后正常退出） |
| evidence | **passed（部分）** | PDF（docling-document.json 10.9 KiB / document-quality.json）、COCO（annotation-quality.json + detection-dataset.json 4.8 KiB，0/4，自动检查通过）、YOLO（4.6 KiB，0/4，自动检查通过）、**缺图 COCO 阻断**（0/5，红色「自动检查阻断」+「自动检查阻断发布」「发布已阻断」，三条 blocker 含 `images/train/scene.png` 缺失定位）均实读；「读取核对证据」入口存在。**未覆盖**：受控 503 加载/错误/恢复、来源许可撤销 409、硬失败驳回提交 |
| regression | **passed** | 后端 **101 passed**（30.48s，`suite-9d659b26ad15`，lifecycle：schema 回收 / public 指纹一致 / 55433 离线 / 55432 shut down / stop 0）；前端 `npm run lint` 0 警告 0 错误（77 文件）、`npm test` **15 pass**、`npm run build` exit 0（`web-glm`） |

## 未覆盖项（如实记录）

1. **draft 表单填写**：核对人/范围/结论三项与跨尝试（第 1 次 vs 第 2 次）摘要隔离未实测；仅验证勾选态与进度在切页签后保持。
2. **evidence 负例**：受控 503、许可撤销 409、硬失败驳回的实际提交路径未执行（缺图样本的阻断态已实测）。
3. **17 项全程滚动至末项**：仅在起始态（0/17）测量三尺寸几何，未逐项滚到第 17 项比对末项位置稳定性。
4. 三条长范围文本、历史可读性未单列核对。

## 回收

`browser-9760012df9bc` 已按 endpoints 的 stop 路径正常退出：`schema_removed=true`、before/after `shut down`、`original_after` `shut down`、`listener_after=false`、`stop_exit_code=0`。55432 未触碰；仅用 55433/kei_curator_test。TEMP/TMP/TMPDIR/NODE_COMPILE_CACHE → `.tmp/ops-ux-03`。

## 证据

- 截图（13 张）：`.tmp/ops-ux-03/glm-shots/`（glm3-layout-2560x1304/1600x900/1440x900、glm3-responsive-375x812/720x450、glm3-modal-entry/draft/review-form、glm3-evidence-pdf/coco/yolo/blocked、glm3-blocked-gate）
- 后端：`.tmp/ops-ux-03/suite-9d659b26ad15/`（pytest.xml、lifecycle.json）
- 浏览器运行：`.tmp/ops-ux-03/browser-9760012df9bc/`（browser-endpoints.json、lifecycle.json、各 run/gate JSON、portal.log）
- 开发自检：`.tmp/ops-ux-03/candidate-01/developer-check.json`
