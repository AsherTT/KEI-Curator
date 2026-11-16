# M3视觉还原交接

2026-11-14；GPT（Codex及同模型助手）开发。范围与批准依据见[Spec](spec.md)，实际开发检查和限制见[自检](self-check.md)。本次是8898首页与Portal实际样式的银墨灰还原，不启动M4。

## 固定对象

- 分支`codex/m3-processing`；Git基线`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`。代码未提交，暂存为空；未推送、合并或部署。
- 新完整待验对象：`E:/Codex存储/KEICurator-audits/M3-visual-fidelity/candidate-01`。以实际`metadata.json`、`manifest.json`及`developer-evidence/manifest.json`核对冻结时间、文件数、字节及SHA；清单包含未跟踪实现，`files/`是完整源树而非覆盖层。对象或清单缺失时不能开始验收。
- `delta-from-workspace.json`固定相对`M3-workspace-ui/candidate-01`的本次差异；`git-state.json`固定累计工作区。原M3.5及上轮工作区候选保持不可变；上轮工程检查通过不等于本次视觉符合。
- 原型`design-demos/apple-glass-refinement-20261114/index.html` SHA-256仍为`d78cc483c7abe8669aad094980c750758969c447057ea68c7f32db479ed6b36d`。独立比较使用`?palette=graphite#home`和`?palette=graphite#portal`，不改原型。

当前工作树可继续只读复核，但提交、其他修改或新报告都不能冒充冻结副本。先逐文件校验待测副本；报告记录实际提交、未提交状态与清单身份。业务基线和整个M3矩阵另见[M3.5交接](../m3-5/handoff.md)。

## 实现与数据边界

首页直接移植参考DOM和叠加样式，采用CSS切片、SVG示例和可逆滚动，移除旧Three/GSAP模块及未使用依赖。首页示例按钮留在示例章节，真实工作台/模块入口进入正式路由；示例不调用或写入业务API。首页和Portal共享减少动效/透明度偏好，颜色固定graphite。

Portal恢复原型的单窗、单工具栏、事实条、短趋势/队列与资产目录。事实、资料和操作来自真实API。图表按当前读取的最多六份资料的导入日归组，第二条线表示这些资料当前是否可获取；既非全量加工/历史发布统计，也不保证所取六条是最新记录。接口登记升序保持，因此使用“资料导入记录／登记记录”，不声称最近登记。原型样本、日期和32等合成数不能复制成生产事实。

总览详情按8898采用真实弹窗；资产库维持此前非模态检查器。加工、人工范围及依据、固定清单、摘要校验、许可与撤回逻辑未改；后端、API、catalog及processing业务源码与上轮候选逐文件核对。

## 下一角色的验收

默认GLM；用户明确指定时由未参与开发的Deepseek接替。同模型助手的检查只是开发自检。先按[角色与交接](../../../collaboration/roles-and-workflow.md)核对对象，再执行：

1. 相同浏览器、缩放、graphite、动效/透明度及视口，对照8898与真实`/`、`/portal`。覆盖1440×1000、1280×900、1024×900、390×844及1920×1080；首屏、四个下方章节、正常滚动正反切换、表格列轴、抽屉、详情和偏好。分别记录真实内容差异和样式偏差，不以白底像素占比代替判断。
2. 验证首页示例隔离、类型/位置/旧版本切换、可逆滚动、减少动态、键盘、跨路由偏好；总览加载、空态、503恢复、偏好关闭焦点、手机同路由关闭及真实搜索/导入入口。
3. 串行执行真实来源/许可、导入、原件版本、预览与获取、坏新版、发布/撤回及原因历史。保留测试库数据，使用唯一fixture及真实搜索分页；不因残留记录擅自清库。
4. 运行真实XLSX/COCO加工、受控证据与位置核对、逐项人工记录、固定ZIP摘要、许可变化、503、窄屏及永久撤回；整个M3仍按既有矩阵执行全量测试和指定DSH浏览器链路，不把本次UI自检替代Docling/OCR和完整解析语义矩阵。
5. 大阶段由独立角色用本地code-review技能执行Standards与Spec审查。GPT之后只核对真实报告和必要证据，不重复派同模型双轴审查。

开发检查入口：`.tmp/m3-visual-fidelity/`；固定副本在候选`developer-evidence/`。浏览器配置以冻结的`execution/visual-fidelity-chromium.config.cjs`为准。运行时应从`frontend`目录执行；隔离API8012仅连接`kei_curator_test`，Vite5173代理该服务；服务身份见冻结`execution/services-identity.json`，接手先核实实际存活进程，不自动重启、重置或改业务库。TEMP、下载、缓存和浏览器均在E盘。

独立视觉测试、整个M3全量测试、DSH测试及Standards/Spec报告均须按实际执行登记；尚未执行为`not run`，已确认环境阻塞才为`blocked`。通过独立实测并经GPT复核后，提交仍按中文规范及用户授权执行。
