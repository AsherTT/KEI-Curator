# M3.5 加工核对与固定交付流程原型

2026-11-13。执行者：GPT（Codex）。状态：**独立交互原型，用户已回复“按这套流程开发”；不是正式前端或业务验收。** 批准记录见[方向与流程决定](../../docs/design/direction-approved.md#m35加工核对与派生交付2026-11-13)。依据 [PRODUCT Open Decisions](../../PRODUCT.md#open-decisions)、[前端简报](../../docs/design/frontend-brief.md)、[M3 范围](../../docs/development/stages/m3/spec.md)及 [M3.5 Spec](../../docs/development/stages/m3-5/spec.md)。

## 打开

直接双击 [index.html](index.html)，无需安装、构建或联网。HTML/CSS/JS 全部内联，没有 CDN、外部字体、接口请求或浏览器持久化。所有文件、编号、摘要、数量、时间、许可和对照内容都是显著标识的合成示例；刷新或“重置全部示例”恢复初始状态。

Portal 沿用已批准的 `new-york-v4 / neutral / Radix` 浅色主题、288px 桌面侧栏、48px 顶栏及七模块位置。原型未修改生产前端、后端、数据库或历史候选。移动端侧栏按需打开。

## 建议确认的步骤

1. **待人工 PDF**：从加工记录打开任务，切换输入配置、尝试、产物血缘；点击问题“定位”，对照示例页 / 块 / 表格。
2. 点击“人工核对”，勾选本次全部必需项，填写实际范围与说明并确认已对照原件。缺范围、缺说明或仅批准部分必需项会阻断；发布依据是**同一最新完整批准决定**，不会拼接多次局部批准。发布前可追加新决定纠正误驳回，历史意见保留。
3. “核对发布清单”显示固定输入、加工版本、全部必要产物和最新人工依据；确认后仅模拟创建发布。发布后核对依据冻结；修订需要新运行。
4. 获取页区分派生包与原件。派生包只含结构化结果、检查 / 定位文件及 `manifest.json`，没有原始图片或输入 ZIP，不称完整训练包。示例 PDF 原件仍隔离，派生发布不会放开原件下载。“模拟获取”只显示反馈，不下载附件。
5. **硬失败标注**：坐标越界与未知类别明确定位；人工“通过”不可用，不能解除硬失败。检查完成不等于质量通过。
6. **旧版可用 · 新版失败**：新输入 v3 / p1 失败且没有产物；进入可交付版本仍为旧 v2 / p2。撤回需填写原因，撤回后停止获取，原清单与原因历史仍可回看；不提供恢复或重发此发布。

## 组件与来源

已读取项目 [shadcn 技能](../../.agents/skills/shadcn/SKILL.md)，复用既有缓存运行 `npx --offline shadcn@latest info --json`、`docs sidebar card table tabs alert dialog alert-dialog badge field checkbox` 及 `search '@shadcn' -q sidebar`，未安装新依赖。官方 [GitHub](https://github.com/shadcn-ui/ui) 为成熟活跃方案；继续沿用已批准布局，不重新选择主题。

已核对官方 Radix 文档：[Sidebar](https://ui.shadcn.com/docs/components/radix/sidebar)、[Card](https://ui.shadcn.com/docs/components/radix/card)、[Table](https://ui.shadcn.com/docs/components/radix/table)、[Tabs](https://ui.shadcn.com/docs/components/radix/tabs)、[Alert](https://ui.shadcn.com/docs/components/radix/alert)、[Dialog](https://ui.shadcn.com/docs/components/radix/dialog)、[AlertDialog](https://ui.shadcn.com/docs/components/radix/alert-dialog)、[Badge](https://ui.shadcn.com/docs/components/radix/badge)、[Field](https://ui.shadcn.com/docs/components/radix/field) 与 [Checkbox](https://ui.shadcn.com/docs/components/radix/checkbox)。

这是为双击即用编写的静态流程模拟，使用原生 HTML 语义及 `dialog` 对应上述组件结构；没有宣称当前文件实际运行 React/Radix 控件。批准后正式集成仍须复用生产中已安装的 shadcn 组件及真实接口。示例 Docling 身份对齐 `docling-pdf@2.150.0 / m3-pdf-1`，文件为 `docling-document.json`、`document.md`、`source-map.json`、`document-quality.json`；示例值不代表真实任务结果。

## 自检边界

已使用既有 Edge `157.0.4341.42` 及 Playwright 完成 **28/28 项原型可用性检查**；通过 `file://` 打开，桌面1440×1000及手机390×844无页面横向溢出，无页面脚本或控制台错误，未发出任何HTTP/API请求。浏览器profile、TEMP/TMP及输出均显式位于本项目E盘目录，没有安装新工具。实际记录见 [verification.json](previews/verification.json)。

已实测：初始记录与问题定位、处理器/规则及4产物名、完整范围与说明必填、部分批准不能拼接、未发布时追加完整新决定纠正驳回、发布只绑定最新批准、清单确认、原件仍隔离、发布后冻结、撤回原因及停止获取、硬失败无法人工通过、坏新版保留旧发布、移动导航、页签键盘方向键、Escape关闭及重置。首次探针直接点击隐藏radio超时，改为点击用户实际可见的label后通过；[原失败记录](previews/verification-failed.json)保留，不将探针错误说成产品失败。

关键截图：[人工核对](previews/01-pdf-review.png)、[硬失败定位](previews/02-hard-failure.png)、[坏新版保留旧交付](previews/03-old-release.png)。补充：[加工记录](previews/00-records.png)、[固定发布清单](previews/04-publish-manifest.png)、[撤回后历史](previews/05-withdrawn.png)、[手机](previews/06-mobile.png)。截图已逐张查看并纠正遗留表单错误提示和跨情境旧提示的干扰。

这些是 GPT 原型自检，不代替用户确认、正式 API 集成或指定独立角色验收。本原型不验证服务端许可、CAS完整性、并发、数据库、真实ZIP生成或生产性能；未执行真实下载或发布，未预填用户批准。
