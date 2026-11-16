# M3视觉还原：复核修复与candidate-02交接

2026-11-14；开发与报告复核：GPT Codex及同模型助手。状态`awaiting_glm`，代码未提交。用户说明原独立测试由DS执行，原[GLM署名报告](glm-test-report.md)及其执行结果保持不变；具体模型版本未经核实。逐条裁定见[GPT报告复核](codex-report-audit.md)，当前要求仍按[Spec](spec.md)。

## 固定对象与改动

完整新候选：`E:/Codex存储/KEICurator-audits/M3-visual-fidelity/candidate-02`。接手须先校验`metadata.json`、`manifest.json`、`developer-evidence/manifest.json`，以其中的实际冻结时间、文件数、字节和SHA确定身份。`files/`为完整源树，纳入未跟踪实现；`delta-from-candidate-01.json`固定本轮增量，`git-state.json`固定累计工作区。Git基线仍为`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`、分支`codex/m3-processing`，暂存为空。对象或清单未生成时不能开始验收。

原candidate-01、原独立报告、原证据清单及此前M3.5/工作区候选均不改写。旧开发证据由`inherited-evidence.json`引用，新证据同时保存本轮独立输入副本和失败轮次，原独立的`19 passed / 1 failed / 1 did not run`不能改成通过。

本轮仅修改4个产品源码文件及1个既有浏览器测试：

- HomePage、HomeMarkup：4处“设计原型”改为“功能演示”；“示例数据”“固定合成示例”和不执行真实发布、撤回、下载等披露保留。桌面章节按钮按实际滚动更新选中状态，消除提前选择后闪回；窄屏或减少动效时仍直接选择对应章节。
- OverviewPage、portal.css：移动端标题说明允许收缩、省略，完整文字保留在DOM及`title`中，切换按钮保持原型位置；不删减真实统计口径、不改图高。
- home.spec.ts：真实点击章节按钮前监听`scrollend`，结束后检查选中章节及可见内容，再操作定位按钮；没有固定延时或强制点击。

后端、API、catalog和processing业务源码与candidate-01逐文件一致。保持银墨灰及8898原型，原始HTML SHA仍为`d78cc483c7abe8669aad094980c750758969c447057ea68c7f32db479ed6b36d`。继续沿用已核实的shadcn参考，无新增依赖或设计方向。

## 开发自检与已知差异

- 最终同一源码下：lint通过、单元15项通过、类型检查及构建通过；隔离Chromium串行完整浏览器回归**21 passed（1.1m）**，包含真实XLSX/COCO及原件、来源许可、摘要、503、窄屏、撤回历史。见冻结证据`review/checks/*-final.log`、`review/checks/tested-frontend-sha.json`及实际fixture。它是GPT开发自检，不是独立补测。
- 布局按5视口×正常/减少动效×经典/隐藏滚动条，20组成对检查；最终来源绑定和原始数值见`review/visual/after-final/round-1/measurement.json`。无页面横溢，表格末列均可横滚到达；390宽约54px的下推已消除。原报告的270.4px实际取了整个页签面板，两侧图本体均200px，不能跨层级比较。
- 保留功能例外F-4：经典滚动条环境下390、1024宽实际文档及表容器比原型高10px，来自原生水平滚动条。原型`overflow:hidden`裁切列，正式页保持`overflow:auto`使末列可达。其它布局标记差异为小于0.1px的浮点尾数，不用隐藏滚动条或裁切列强凑高度。
- F-3原始trace和当前Edge响应均标记`Intercepted by the IDM Advanced Integration`；Python与隔离Chromium对同一发布ZIP均200、23,081B、SHA一致，Chromium实际保存成功。API及worker均使用测试CAS，无错位证据。下载校验门禁和系统设置保持原样；具体集成机制、历史所有204的同因关系未证明。
- 本轮首个开发回归因漏设`KEI_E2E_ISOLATED=1`触发保护检查，同时发现首页未等待平滑滚动的测试问题；该轮**7 passed / 4 failed / 10 did not run**完整保留在`review/checks/browser.log`。补齐隔离标记、修正章节状态及测试等待后重新完整执行，最终计数单列，不合并轮次。

## 独立复测步骤

由未参与开发的DS或GLM执行，署名实际角色与版本。GPT同模型助手不代行独立验收。

1. 校验candidate-02完整清单、工作区差异与实际测试版本；先核实现有8898、5173、8012进程，API必须仅连接`kei_curator_test`，保留数据，不清库。当前API入口和worker均明确使用`.tmp/m3-ui-browser/objects`；不能沿用原报告的CAS错位描述。
2. 同浏览器、缩放、graphite、动效和可用宽度，对照8898 Home/Portal及正式页面。重点390宽保留经典滚动条时的标题、页签、图本体、表格上沿；明确原生滚动条10px功能例外，并验证1024/390末列可达。核对首页演示披露、正常章节正反滚动、章节按钮后定位、自然展开、共享偏好和焦点。桌面与窄屏其它受影响状态按原[交接矩阵](handoff.md#下一角色的验收)覆盖；旧独立首页测量不等于下方章节已验收。
3. 对F-3先在明确使用E盘隔离Chromium的环境读取已有同对象，确认200/字节/摘要及浏览器保存；不要关闭系统IDM、改attachment或削弱SHA校验。再实际完成原XLSX用例下载后尚未执行的许可、503恢复、窄屏和撤回断言，并补足原`did not run`的COCO用例，报告新轮结果；重跑完整21项也可。
4. 最终开发自检使用冻结的`execution/visual-fidelity-chromium.config.cjs`。默认项目配置使用本机Edge、已复现IDM拦截，不能混用为同一环境。运行浏览器测试时必须显式设`KEI_E2E_ISOLATED=1`和E盘`PLAYWRIGHT_BROWSERS_PATH`、TEMP、TMP、npm缓存，从`frontend`目录执行；新输出目录单独保存，不覆盖原独立失败证据。当前清单引用的已有发布对象不可提前撤回，避免破坏只读对照。
5. 整个M3的独立全量业务矩阵、指定DSH链路及Standards/Spec双轴审查仍须完成，读[M3.5交接](../m3-5/handoff.md)和[M3 Spec](../m3/spec.md)。本轮未重跑完整后端262项及Docling/OCR/全部parser语义矩阵，旧有效证据按范围继承，不能补记成新候选全量独立通过。

工程、浏览器、几何和语义矩阵分别计量。未执行记`not run`，有直接证据的环境阻塞记`blocked`。复测报告交GPT核对后才决定小阶段验收；不自动提交、不推送、不进入M4。
