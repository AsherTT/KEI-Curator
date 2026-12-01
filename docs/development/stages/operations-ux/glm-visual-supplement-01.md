# M-UX.1 独立目视补验报告（GLM）

- 固定请求：`7f9e1cd2-dd6d-5fdb-85a7-a33e14698325`；范围：`.tmp/ops-ux-01/visual-supplement-01/scope.md`（SHA `9db927733f4cf5b680d8666dc5fed32c85b1dcb6b0a6e909929bcb46a2954226` MATCH）
- 候选：`M-UX.1/candidate-01`，manifest SHA `2d61631d…a60c4` MATCH，本轮零漂移 **181/181**；产品文件未修改
- 实际模型：GLM-5.3-Flash（宿主已为本会话开启图片输入）；会话 `session-ccab1c7a-7601-4da7-bbf3-20680d660dfb`
- 协作检查：`scripts/collaboration.ps1 check` exit 0（`passed revision=152`）
- 原始验收请求 `fe991da9-dd0f-591d-8eeb-8bc88a602be2` 的目录、订阅、回归与浏览器交互证据继续有效，本报告只补独立目视项

## 1. 读图路由隔离对照

- `read_image(.tmp/ops-ux-01/glm-image-route-diagnosis/probe.png)` 成功返回像素并实际进入模型。**图中最顶部随机码（仅从像素读出）：`DLGQW9CM`**。
- probe.png 内容为 500x997 交付页截图：派生发布 `a9ec4053…`（发布时间 2026-11-29 15:50 · 16.5 KiB · 当前可获取）、Manifest/ZIP SHA、三个操作按钮完整可辨；底部有 DSH 插件浮标"DeepSeek · open XLSX derived release"，与业务画面区分明确。

## 2. 本轮新截图（dsh-browser-cdp + bcdp_script，同会话 Emulation 覆盖→截图→清除，绝对 E 盘路径）

运行：项目已启动的 `browser-868a20d50a6b`（端口 8918，TTL 至 17:29+08），未另启数据库。截图位于 `.tmp/ops-ux-01/visual-supplement-01/`：

| 文件 | 视口 | 几何实测 | 目视观察 |
| --- | --- | --- | --- |
| `glm-overview-1280.png` | 1280x800 | scrollWidth 1265 ≤ 1280，无整页溢出 | 侧栏导航完整可读；四张统计卡（7 资产 / 7 来源 / 7/7 已获准 / 3 隔离）无裁切；导入趋势图与"接下来处理"三项（PDF/XLSX/ZIP，各带"查看"）按钮可达；资产目录表列对齐，来源名称按设计省略号截断（含 title 提示） |
| `glm-overview-390.png` | 390 CSS px（780x1688 @2x） | 整页 scrollWidth 390 = clientWidth 390，无整页溢出 | 单列堆叠：统计卡两列网格、图表与图例完整、无文字截断；资产目录表在容器内横向滚动（见下），首三列（资产名称/类型/最新原件）可见 |
| `glm-citation-1280.png` | 1280x800 | 无溢出 | 引用定位面板：季度收入核对样例 · 第 1 页 · 文本块 1，引用块"季度收入核对 KEI Q3 2026"，固定版本 v1/来源/许可/质量（派生内容经人工核对发布）/发布日期 17:09 全部可读；查看来源版本 + 固定此引用按钮可达 |
| `glm-citation-390.png` | 390 CSS px | 无溢出 | 同一事实面板纵向堆叠，全部内容可读、无遮挡；按钮完整 |

- **窄屏整页与表格自身横向滚动分别观察**：整页无水平溢出；390 下资产表容器 `overflow-x: auto`，容器 clientWidth 352 vs 表格 scrollWidth 740——表格在自身容器内横向滚动查看后续列，与 GPT 前轮目视结论一致，属于受控表格滚动而非页面溢出。
- DSH 插件浮标（橙色光标 + "DeepSeek · 正在加载页面"）出现在各图角落，均为插件覆盖物，不遮拦业务内容。

## 3. 原报告关键状态原图补齐目视

| 原图（位置） | 观察结论 |
| --- | --- |
| `browser-e71e1c4fc4c2/glm-06-review-decision.png`（v1 派生已完成核对） | 红色"原件已隔离"徽标与派生"加工完成"共存；核对与发布页显示"开发自检 Codex 于 2026年11月29日 14:37 完成核对"、获取固定交付包按钮、证据 SHA-256 `021d3105…ab1c5`，文本完整可读 |
| `browser-e71e1c4fc4c2/glm-09-subscription-detail.png`（保存后订阅） | 订阅"GLM 首条订阅演练"（Hugging Face · glm-demo/park-monthly · data/report.csv · main）；计划=仅手动检查、来源许可=已准入、目标资产=园区订阅接收资产；最近可交付版本"暂无已发布原件 / 暂无可获取派生包"——同时从画面证实新建目标资产没有原件版本；立即检查/暂停计划按钮可达 |
| `browser-e71e1c4fc4c2/glm-10-citation-rejected.png`（撤权固定引用拒绝） | 引用定位卡片内红色错误文案"固定引用已不可用 / 此引用的版本、许可或内容当前不可用。"清晰可辨；下方重试按钮存在，但其上半部被 DSH 插件浮标"DeepSeek · reading …"临时遮挡——属插件覆盖物而非产品缺陷；引用内容未展示，受控拒绝状态正确 |
| `browser-69c9ad8d36b7/glm-15-import-form.png`（导入说明） | 模态"导入新版本"（季度收入核对样例）：格式说明完整两行可读——"单文件不超过 10 MiB。此入口接收 UTF-8 文本、CSV、静态 PNG 和 JPEG。PDF、XLSX 和标注 ZIP 的已登记版本可在「加工与质量」中处理。"；选择文件/来源版本标识/来源发布时间与取消/导入并检查按钮完整 |
| `browser-69c9ad8d36b7/glm-16-draft-restored.png`（补来源后草稿） | 新增订阅模态中订阅名称输入框实际保留值"**草稿往返验证**"——补登记来源返回后草稿恢复的画面证据；来源未选时保存订阅按钮为禁用态，状态一致 |

## 4. read_image 调用位置

本轮全部经宿主 `read_image` 在本会话 run_code 内调用：probe.png（1 次）、本轮 4 张新截图（批量 1 次）、原关键截图 5 张（批量 1 次），共 10 次全部成功返回像素；无一次再出现模型声明层拒绝。

## 5. 结论

- **独立目视项：passed**。此前 blocked 的原因（模型无图片输入声明）已由宿主开启图片输入解除，隔离对照码 `DLGQW9CM` 读取正确。
- 目视未发现产品缺陷；唯一遮挡为 DSH 插件浮标临时覆盖（glm-10 重试按钮上缘），非业务问题。
- 与原报告组合：目录/订阅/回归/浏览器交互结论不变，本报告补齐独立目视维度后，M-UX.1/candidate-01 的四项验收在 GLM 侧全部完成。
- 收尾：`browser-868a20d50a6b` 已创建 `browser-stop.flag` 正常释放，lifecycle：`schema_removed=true`、before/after `shut down`、`original_after` `shut down`、`listener_after=false`、`stop_exit_code=0`；139 项后端与 15 项前端证据未重复执行。
