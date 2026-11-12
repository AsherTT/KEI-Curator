# C：专注审阅

本文件记录第三轮设计候选 C 的 GPT 内部设计自检。未获得本轮用户批准；不是 M3 生产实现，也不是 GLM / Deepseek 独立验收。没有提交或发布代码。

## 结构与依据

Form 来自“看清原件，再对当前处理结果作决定”的顺序：打开即是当前审阅；顶部浮动玻璃工具条负责平台菜单、记录选择与前后切换；中央双证据画布展示原件和结果；底部承接问题、依据输入、新修订与发布。平台导航只在调用时出现，没有常驻双侧栏。

现实参照是 [Label Studio 官方标注指南](https://labelstud.io/guide/labeling) 的证据画布和可折叠上下文，不复制其侧栏骨架。开工核查 [HumanSignal/label-studio](https://github.com/HumanSignal/label-studio) 显示约 28.7k Star、Apache-2.0，官方 [Releases](https://github.com/HumanSignal/label-studio/releases) 仍有维护记录。仅用于布局借鉴，未安装、集成或导入其源码。真实参考截图使用根代理已保存的 `.tmp/layout-refresh/label-studio-app.png`，已实际看图。

平台菜单包含资产库、来源与订阅、加工与质量、任务、知识与数据、Curator、运行总览。已有、部分已有、设计提案和规划分别说明，规划模块只展示职责。资产库与任务的演示入口可打开三条合成记录。

## 合成内容与交互

- 城市观测简报：原件 v3，4 页；第 3 页第 2 段为 `2026年第三季度`，p1 为 `2028年第三季度`。输入正确期间才能生成 p2。
- 地区能耗月表：原件 v5，2 个 Sheet；说明!B2 的原文单位为 `兆瓦时`。p1 的能耗明细!C2:C4 缺单位，p2 为三格补全单位，数值保持不变。
- 城市道路标注集：原件 v2，3 张合成 SVG 图片；图 001 的 p1 框右边界为 645 px，超出原图 600 px。生成 p2 后框为 `[360,180,192,103]`，右边界为 552 px，不能只勾选“已核对”绕过。可切换图片与检测框显示。
- p1 保留，可切回检查。每份旧交付 d1 均在新失败结果存在时继续有效；生成 p2 不会发布，取消发布仍保留 d1，确认演示发布才得到 d2 ← p2；d1、原件、p1 均保留。
- 旧交付链中的旧原件版本、p0、d1 同为合成说明，用于表达血缘；不代表后端已存在这些版本。
- `/` 打开搜索，支持空搜索结果与清空恢复；所有原生按钮、输入、选择器可用键盘操作，原生 dialog 提供 Esc 关闭和焦点回到打开按钮。

## 一轮看图打磨

第一轮图片位于 `polish/dir-c/round-1/`。实际看了桌面、手机首屏与手机长图，发现并修复最伤的三处：

1. 桌面证据区和重复文字偏高，核对与发布被推到首屏下方。删掉重复正文，收紧证据区纵向间距与空状态占位；PDF 全页高度由 1126 px 降至 910 px，主要动作在 900 px 截图中可见。
2. 处理版本选择器高度只有 34 px，手机三个工具按钮宽度 39 px。统一修到至少 44 × 44 px。
3. 图片 p1 的合法框与错误框同色，不利于定位唯一越界框。保留框 01 绿色，框 02 越界时用红色；合法 p2 全部使用绿色。三张合成图的车辆颜色有所区别。

修改后重新截图，并实际查看桌面 PDF、表格、图片和手机上、中、下三屏。最终目录 `polish/dir-c/final/`：

- `desktop.png`：1440 × 900 默认首屏，用于三个方向的比较。
- `desktop-full.png`：默认 PDF 全页。
- `table.png`：表格原件说明页与缺单位结果，全页。
- `image.png`：原图与越界处理框，全页。
- `lineage.png`：p2 发布后的版本血缘弹窗。
- `mobile-top.png`、`mobile-middle.png`、`mobile-bottom.png`：375 × 812 原尺寸逐屏。
- `mobile-full.png`：手机 PDF 全页。
- `mobile-table-full.png`、`mobile-image-full.png`：手机表格与图片全页。
- `mobile-platform.png`：手机平台导航弹窗。

截图使用已有 Edge 与已有 Playwright，无新增依赖。浏览器 profile、临时文件、下载路径、TEMP 和 TMP 均定向到 E 盘。截图禁用入场动画，避免拍到淡入中间帧。

## 实际检查

执行 `.tmp/layout-refresh-c/check.cjs`，结果保存在 `.tmp/layout-refresh-c/test-results.json`。53 个实际断言通过，页面错误和 console error 均为 0。

覆盖：初始错值与正确原件；p1 发布阻断且无绕过按钮；Esc 关闭；`/` 搜索、空态与清空恢复；规划 Curator 说明；弹窗焦点恢复；错误依据不能生成修订；PDF p2 和保留 p1；取消与确认演示发布；旧版和新交付血缘；记录切换；表格说明与三格单位修订；图片切换、框开关、硬错误发布阻断、合法 p2 及保留 p1。桌面 / 手机的 PDF、表格、图片和主要弹窗均测量了整页宽度和控件尺寸：无整页横向溢出，可见操作控件均至少 44 px。

常用测试选择器：

| 交互 | 选择器 |
|---|---|
| 平台目录 / 模块说明 | `#platform-button`、`[data-module="0"]` 至 `[data-module="6"]`、`#module-info` |
| 记录与任务 | `#record-button`、`#open-records`、`#tasks-button`、`#record-search`、`[data-record="0"]` 至 `[data-record="2"]`、`#clear-search` |
| 前后切换 | `#prev-record`、`#next-record` |
| 处理版本 | `#result-version`，可用值 `p1` / 生成后的 `p2` |
| PDF 页码 / 表格 Sheet | `#page-prev`、`#page-next`、`#sheet-detail`、`#sheet-proof` |
| 图片 / 检测框 | `[data-image="1"]` 至 `[data-image="3"]`、`#boxes-toggle` |
| 核对与修订 | `#correct-value`、`#generate-revision`、`#audit-status` |
| 版本与血缘 | `#history-button`、`#history-content` |
| 发布 | `#publish-button`、`#publish-dialog`、`[data-publish-close]`、`#confirm-publish`、`#delivery-copy` |

## 限制与取舍

所有原件、结果和质量规则都是内存中的合成演示；刷新恢复初始状态，没有真实附件、处理器、持久化或业务 API。图片坐标是预设的合法修订，不提供画框编辑器。

手机将原件、结果、核对按顺序排列，全文约 1.7–1.8k px，需要纵向滚动；这是用可读字号换取的空间成本。桌面图片与表格内容比 PDF 稍高，发布动作可能需要少量滚动。相较列表首页，此方案更适合持续集中核对；发现平台其他能力需要先打开平台菜单。此取舍待用户比较三方向后决定。

## 根代理收尾

统一Huashu规则发现原页脚/原型说明对比度不足及孤立数字徽标，根代理已加深文字、删除无必要徽标、将元数据改写为明确字段和句子。随后重新执行check.cjs：53项实际断言通过，错误为空，重新生成final截图；副本在final/checks.json。最终初始桌面/手机原规则无红/黄项，详见本轮polish-log.md。
