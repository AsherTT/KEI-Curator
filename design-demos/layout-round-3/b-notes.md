# B：按需工作台

2026-11-11。布局候选，未获本轮用户批准。与生产实现隔离，不连接 API。

## Form 与版式

Form 来自“找到一条记录，在原位置核对证据”的顺序：平台分组导航留在左侧；横向记录占据完整工作区；只有点击的记录向下展开，其他记录收拢。没有常驻记录侧栏或右侧检查器。原件、处理结果、问题与发布操作在同一条记录内，血缘按需展开。

现实参照为共同方向卡指定的 shadcn 官方 Sidebar Blocks，仅借鉴侧栏从属于宽内容区的关系；未安装该项目或抄入其代码。白色、淡蓝用于证据与内容，玻璃感只留在侧栏。自绘 K 字标是原型识别符，不是已有品牌资产。

共同内容见 [spec](spec.md)，实现见 [dir-b.html](dir-b.html)。首页默认收拢三条记录；点击整行或用键盘 Enter/Space 展开。

## 一轮看图与修改

使用项目现有 Node Playwright 与现有 Edge，无新依赖。桌面 1440×900、手机 375×812。

第一轮截图位于 `polish/dir-b/round-1/`。看过桌面收拢/展开及手机收拢/展开后，修改三处：

1. 桌面顶部及记录行过高，问题区域过晚出现：减少标题区与行高，删除两侧证据中的重复演示句子，把主角留给期间差异。
2. 手机副标题末尾孤立“题。”：改为“在原位置看证据，核对每个问题。”；主标题和简介保持自然分行。
3. 列标题与本次结果略错位、说明文字偏浅：校正末列宽度，将次级文字统一加深；核对与发布说明恢复正文尺寸。

最终截图在 `polish/dir-b/final/`，含桌面／手机的 `*-home.png`、`*-expanded.png`、整页和逐视口分段。已逐张查看桌面前后两屏、手机前后三屏；展开后需要纵向滚动是本方向的取舍，并未通过缩小字号把所有内容挤进一屏。

## 已完成的原型自检

证据：`polish/dir-b/final/checks.json`、`extra-checks.json`。

- 两尺寸无整页横向溢出，已检查的可见按钮均至少 44×44px，控制台与页面错误为空。
- 仅访问本地单文件，无字体、CDN、外部图像或其他网络请求。
- 三类型筛选、搜索无结果及重置、行展开/收拢、输入/处理/交付版本可查。
- PDF 期间修订为 2026 年第三季度；生成 p2 后保留 p1；发布前禁用，发布确认可取消或确认。
- XLSX 原件单位为“兆瓦时”，修订结果补齐单位，数值不换算。
- 图001标注可开关；原越界框右边界668，新框右边界637，未修订时禁发。
- 原生键盘 Enter 展开；对话框 Escape 关闭；手机版平台菜单与规划入口说明可用。

首次执行发现 SVG 符号与搜索输入使用相同 id，导致初始渲染失败，已改用 `search-icon` 并重新执行整套检查。失败不计为通过。

这些是 GPT 对设计原型的自检，不是 GLM/Deepseek 阶段独立验收。未运行 Python Playwright 版 Huashu 截图/CLI lint，也未因此安装依赖；由根代理汇总设计规则检查。未测试真实 PDF、XLSX、下载、解析器、Agent 或服务端质量规则。

## 建议复验选择器

- 记录：`[data-toggle="doc"]`、`[data-toggle="table"]`、`[data-toggle="image"]`
- 筛选：`[data-filter="all|doc|table|image"]`；搜索 `#search`；空态重置 `#reset`
- 修订：`[data-review="doc|table|image"]` 与 `[data-revise="doc|table|image"]`
- 发布：`[data-publish="doc|table|image"]`、`#publish-cancel`、`#publish-confirm`
- 血缘：`.version-details summary`、`.version-list`
- 图片：`#labels`；第二个框 `.compare section:nth-child(2) rect.bbox` 的最后一个
- 导航：`[data-nav="sources|curator|..."]`、`#info-dialog`、`#info-close`
- 手机：`#menu-toggle`、`#sidebar.nav-open`

选择器中的 `|` 表示替换成某一个值，不是 CSS 字面值。

## 根代理收尾

统一Huashu检查发现两段长说明仍为12px及禁用发布文字对比度4.32，已提高到桌面14/手机16并加深禁用文字。重新截取最终收拢/展开图、分段和表格/图片/键盘补充检查；最终四状态原规则无红/黄项。仅CSS调整，没有改变原型状态逻辑。
