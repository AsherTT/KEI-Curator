# M-UX.2 独立验收缺项补验报告（GLM）

- 补验请求：`14b44870-62ef-56b3-889d-1ceab2681c4a`；原请求 `1d765198-06bd-5a23-8ddc-cbe310398fda`（原报告 `m-ux-2-glm-test-report.md` 不改）
- 范围：`.tmp/ops-ux-02/supplement-01/scope.md`（SHA `ed89f09c08c8fcbabccdb6892cb98097aea26595af912fa68c46600b4adb9185`）
- 候选：`M-UX.2/candidate-01`，manifest SHA `f2dc3ea2…8dc6a` MATCH；零漂移 **183/183**（补验前后）；产品文件未修改
- 实际模型：GLM-5.3-Flash（本补验全程）；协作检查 exit 0（`passed revision=156`）
- 会话：`session-ccab1c7a-7601-4da7-bbf3-20680d660dfb`
- 隔离运行：`browser-6ccac063b1d9`（发起方准备，TTL 至 18:36:02+08），未另启数据库

## 1. COCO 匹配组固定与重开（dsh-browser-cdp，只读）

- 知识服务 → 图片与数据集 → 屋顶巡检 COCO（`fea29e91-0b4e-45ba-96ed-097301207928`），选类别「组件热斑」→ 筛选图片 → 固定筛选结果。
- 固定摘要：**当前清单固定 13 张图片 · 组件热斑 · 全部划分**（`glm2s-01-dataset-pinned.png`）。
- 离开后经工作台「已固定的图片筛选组」重开：摘要与成员完全一致，分页 **1–12 / 13**，逐项显示 roof-1-train-5.jpg(train)、roof-1-valid-5.png(valid)、pager-01…10.png(valid)，各带 64×48 与「下载图片」（`glm2s-02-dataset-reopened.png`）。
- 点「下一页」：分页变为 **13–13 / 13**，仍为 13 张、同类别同划分、下载数据集清单可用（`glm2s-03-dataset-paged.png`）。
- 三张截图均以 1280×900 CDP Emulation + Page.captureScreenshot 显式写入 E 盘路径，并经宿主 `read_image` 实际查看。本段**只读**：未撤权、未改许可、待办保持原状。

## 2. check-browser.cjs 十项独立执行

命令：`node .tmp/ops-ux-02/check-browser.cjs .tmp/ops-ux-02/browser-6ccac063b1d9`（TEMP/TMP/TMPDIR 指向本轮 E 盘证据目录）→ **exit 0**，`browser-check.json`：**checks 10 / errors [] / tableOffset 25 / datasetTotal 13**。

1. long acquisition revision wraps on desktop and mobile
2. review dedup and pinned attempt, return focus
3. same acquisition retry removes resolved item
4. quarantined version deep link and return focus
5. catalog to document original keyword and persisted citation
6. fixed table page and exact rows reopen, revocation blocks
7. whole matching dataset restored across pages, revocation blocks
8. index absent, no matches, error and per-category unavailable
9. 390 CSS pixels without whole-page overflow
10. published version removes old duplicate review attempts

其中第 7 项与 DSH 侧独立观察互证（同 13 张、跨页一致、撤权阻断）；第 6、8 项补足原报告未独立复演的表格撤权与三类受控分支（索引未建立 / 无匹配 / 服务失败 / 待办类别失败）；第 10 项补足"发布后旧重复核对退出"。

## 3. 五项组合结论

| 项 | 组合结论 | 依据 |
| --- | --- | --- |
| search | **passed** | 原报告 DSH 实交互（98.76 原词转正文、第 2 页文本块 8）+ 本轮 check-browser 第 5、8 项（索引未建立/无匹配/服务失败） |
| delivery | **passed** | 原报告 DSH（固定引用、表格第 2 页 27–32、撤权拒绝）+ 本轮 DSH COCO 组固定/重开/分页 + check-browser 第 6、7 项（表格与数据集撤权阻断） |
| todos | **passed** | 原报告 DSH（去重单条、指定尝试、失败原因与重试、返回焦点）+ check-browser 第 2、3、4、8、10 项 |
| browser | **passed** | DSH 实操桌面/390 与三次读图（本轮补验原生日志 1509、1516、1518–1522）+ check-browser 第 9 项 390 无溢出 |
| regression | **passed** | 原 177 套件、Ruff/mypy/oxlint/tsc/15 单测/构建（原报告）+ 本轮 check-browser 十项 |

## 4. 边界说明

- **受控分支与真实交互的边界**：check-browser.cjs 的失败分支（索引未建立、服务失败、类别读取失败）通过 `page.route` 拦截构造，属**受控响应**而非真实服务故障；真实 UI 的无匹配分支（`?q=未命中词ZZ239`）在原报告已独立验证。撤权由脚本对隔离样本执行 PATCH，仅影响该临时 schema。
- **本轮 DSH 段为只读**：COCO 段未撤权、未改许可、未动待办，与脚本的撤权动作分别发生在独立运行内，互不污染。
- 原报告保留，不改写；本报告为其增量。

## 5. 回收

`browser-6ccac063b1d9` 已按 `browser-endpoints.json` 的 stop 路径创建标记并正常退出。lifecycle：`schema_removed=true`、before/after `shut down`、`original_after` `shut down`、`listener_after=false`、`stop_exit_code=0`。55432 未触碰，仅用 55433/kei_curator_test。

## 6. 证据

- 本轮 DSH 截图：`.tmp/ops-ux-02/glm-shots/glm2s-01-dataset-pinned.png`、`glm2s-02-dataset-reopened.png`、`glm2s-03-dataset-paged.png`
- 脚本证据：`.tmp/ops-ux-02/browser-6ccac063b1d9/browser-check.json` 及同目录 `workbench.png`、`workbench-390.png`、`same-term.png`、`fixed-table-reopened.png`、`recovery-390.png`
- 原报告：`docs/development/stages/operations-ux/m-ux-2-glm-test-report.md`
