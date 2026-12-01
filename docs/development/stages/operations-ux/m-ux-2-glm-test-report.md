# M-UX.2 独立验收报告（GLM）

- 固定请求：`1d765198-06bd-5a23-8ddc-cbe310398fda`；候选 `M-UX.2/candidate-01`（manifest SHA `f2dc3ea2…8dc6a` MATCH，183 项，changed 23）；spec `m-ux-2-spec.md`、handoff `m-ux-2-handoff-01.md` SHA 均 MATCH
- 实际模型：GLM-5.3-Flash；会话 `session-ccab1c7a-7601-4da7-bbf3-20680d660dfb`；协作检查 exit 0（`passed revision=156`）；工作树零漂移 **183/183（测试前后）**
- 浏览器运行：`browser-012ff3c7af15`（guarded-run.py browser，`KEI_M53_BROWSER_HOLD=1`、TTL 1200s），截图存 `.tmp/ops-ux-02/glm-shots/`

## 五项结论

| 项 | 结论 | 证据 |
| --- | --- | --- |
| search | **passed** | 资产库输入 98.76 无名称匹配 → 链接"到正文中搜索「98.76」"（`/portal/knowledge?q=98.76`），关键词框值 98.76（原词已提交），命中 季度收入核对样例 v1 · **第 2 页 · 文本块 8**（"核对值 98.76 kg；首页收入 1,234.50 万元。"，glm2-03）；固定此引用 → 固定版本交付对话框（下载引用清单，交付清单徽标 1，glm2-04）；真实 UI 无匹配分支 `?q=未命中词ZZ239` → "没有匹配的引用" |
| delivery | **passed（数据集组单列）** | 固定引用重开（见 search）；表格第 2 页：第 2 页行 **27–32** 与开发记录一致，固定此页 → "当前清单固定 6 行"，关页后经工作台"已固定的表格页"重开 → 行内容逐行一致（`sameRows=true`）+ 下载 CSV（glm2-05）；撤权 csv_source（PATCH 200）→ `?delivery=1` → "**固定表格已不可用**"且下载 CSV 按钮数 0（glm2-07） |
| todos | **passed** | 工作台待核对样本仅 **1 条**（同版本两运行去重，glm2-01/02）；进入 `?version=321b9dc6…&run=ade8439e…&attempt=2527ad2c…`，核对与发布 tab 选中、当前运行尝试显示 2527ad2c（glm2-08）；返回待办后焦点 `todo-review-2527ad2c`；获取恢复：失败原因"隔离样本首次持久化失败"可见、重试同一获取任务可用（glm2-09）→ 点击后"固定获取已排队。"→ 返回后获取恢复组"没有待处理记录"（已处理退出）；隔离原件进入 `?version=9d2237dc…`，返回焦点 `todo-asset-9d2237dc`；最近交付/上次查看空态与统计趋势入口在位 |
| browser | **passed** | dsh-browser-cdp 实操；桌面 1280（glm2-01/03/04/05/07/08/09）与 390 CSS 像素（glm2-02，780x1688@2x）截图均经 read_image 实际查看；390 下整页无溢出（390=390）、长 sha 版本标识在卡片内换行（容器 352 vs 表 740 时表格容器内滚动） |
| regression | **passed** | 套件 **177 passed** in 82.16s（7 文件，exit 0，lifecycle 干净：schema 回收、public 指纹一致、55433 离线、55432 shut down）；Ruff 0、mypy 52 文件 0、oxlint 77 文件 0、tsc 0、15 单测 pass、构建 exit 0（`--emptyOutDir` 与 M-UX.1 同款记录偏差） |

## 未覆盖项 / 说明

- **图片匹配组（COCO）关页重开与整组摘要一致性**：本轮 GLM 未独立复演（时间窗内优先完成文档与表格链路），开发自检 browser-19627d95cc4d 的 10 项检查含该项；数据集撤权拒绝未独立复演（表格撤权拒绝已独立验证）。
- **索引未建立、服务失败两个分支与待办类别读取失败**：需响应拦截，本轮未执行可选的 check-browser.cjs 全新隔离运行补充回归（开发自检已覆盖；真实 UI 无匹配分支已独立验证）。
- attemptValue 的一次 JS 探针读取了版本选择器（值 321b9dc6），以截图可见的"当前运行尝试 · 2527ad2c…"与 URL attempt 参数为准。

## 收尾

`browser-stop.flag` 正常释放：`schema_removed=true`、before/after `shut down`、`original_after` `shut down`、`listener_after=false`、`stop_exit_code=0`。55432 未触碰，仅用 55433/kei_curator_test 隔离 schema（`m53_546e1afc853a`、`m53_012ff3c7af15`）。TEMP/TMP/TMPDIR/NODE_COMPILE_CACHE → `.tmp/ops-ux-02/glm-evidence`。
