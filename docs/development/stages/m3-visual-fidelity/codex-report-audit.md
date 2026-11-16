# M3视觉还原：GPT对独立测试报告的技术复核

日期：2026-11-14。复核者：GPT Codex及同模型助手。本次为报告、原始证据和具体疑点的定向技术复核，不是GLM／Deepseek独立验收，也未重新执行Standards／Spec双轴审查。

## 当前结论

**candidate-01不能据此宣布阶段通过。** 采纳原报告的实际执行结果及390宽布局差异，修正F-2的根因和F-4的差异方向；F-3已有IDM拦截直接证据，但GPT同对象下载复验不能把独立失败改记通过。修复和开发自检完成后须另行冻结candidate-02，按[增量交接](handoff-02.md)交独立复测，状态为`awaiting_glm`并停下；整个M3的全量测试及双轴审查仍未执行，不进入M4，不自动提交。

F-1/F-2修复及新增首页章节状态修复已完成开发自检。candidate-02的独立验收仍为`not run`；完整对象以外部metadata和清单为准，不把开发通过写成独立通过。

## 报告身份与固定对象

- 原文件为[GLM独立测试报告](glm-test-report.md)，署名GLM；用户说明实际由DS执行。保留原文件、署名及原始执行结论，实际模型的具体版本未核实，不改名冒充已确认身份，也不据模型名称决定技术结论。
- 原被测对象是`E:/Codex存储/KEICurator-audits/M3-visual-fidelity/candidate-01`，确切身份以该目录`metadata.json`、`manifest.json`为准。已读取元数据及[候选完整性核对](../../../../.tmp/m3-visual-fidelity/codex-review/candidate-integrity.json)：原候选1019文件，其清单摘要与元数据一致。它不再自动代表后续修复中的工作区。
- [接收记录](../../../../.tmp/m3-visual-fidelity/codex-review/incoming/verification.json)保留原报告、独立证据清单及复核时工作区漂移；原候选和原报告不回写。candidate-02的文件数、摘要、冻结时间及证据身份以后续实际`metadata.json`和增量交接为准，本记录不预造。

## 执行与覆盖核对

| 范围 | 核对结果及边界 |
|---|---|
| 工程检查 | 原报告记录前端lint、类型检查与构建通过，单元15项通过；原始`frontend-check.log`支持该轮工程结果，不外推修复后的源状态。 |
| 浏览器回归 | 原始`browser-run.log`为**19 passed／1 failed／1 did not run**。失败在XLSX派生ZIP下载等待，后续串行用例未执行；保持原计数，不将不同轮次结果合成“全部通过”。 |
| 首页视觉 | 原独立报告在5视口测得首页header／h1／文档总高一致；仅支持这些测量标记与该轮状态。四个下方章节逐节滚动和交互没有因此得到独立全覆盖。 |
| Portal视觉 | 原报告发现390宽表格下移及1024文档高度差；不能用“几何还原通过”概括全部状态。GPT针对滚动条、文本与区域高度补查，处置见下表。 |
| 整个M3 | 独立全量业务矩阵、Standards审查、Spec审查均为`not run`。本报告复核与GPT定向复验不能补记这些门禁已完成。 |

独立原始证据位于`E:/Codex存储/KEICurator-audits/M3-visual-fidelity/evidence/glm/`，包括前述日志、成对截图及`geometry-comparison.json`。失败trace原位在工作区`.tmp/m3-ui-browser/results/`，已另存入接收记录目录并纳入新候选证据，未误记为原独立manifest成员。计数分别以用例、单元和视口为单位，不相加。

## 逐项判断与处置

| 项目 | 判断 | 依据、处理与剩余边界 |
|---|---|---|
| F-1 正式首页“设计原型”字样 | **采纳文案修正，保留示例披露** | 原型与生产有同样文字，不属于几何偏差；正式首页改称“功能演示”，保留固定合成示例及不执行真实操作的披露，避免误导。4处文字已修改，示例与真实业务仍隔离；最终浏览器回归通过。 |
| F-2 390宽资产表下移 | **采纳真实差异，修正根因** | 经典纵向滚动条下`innerWidth=390`而`clientWidth=375`；真实业务的较长caption／说明参与heading分配，页签发生换行，令后续内容约下移54px。定向复现中图表本体两侧均为200px，原报告“图本体270.4px致偏高”的归因不采纳。按可用宽度修复heading和页签适配，完整保留真实说明／范围，不删业务披露来凑几何。最终移动端首个标题块可收缩、说明单行省略且完整DOM/title保留；修复后20对几何确认下推消除。 |
| F-3 ZIP下载超时 | **采纳本轮环境拦截，补强直接证据** | 原始失败trace和当前Edge只读复现均出现`Intercepted by the IDM Advanced Integration`；同一API／代理／发布对象经Python及隔离Chromium均200，字节数与SHA一致，Chromium验证后Blob下载落盘成功。详见[下载定向复核](../../../../.tmp/m3-visual-fidelity/codex-review/download/review.md)。这证明已测传输／保存路径，不等于整条XLSX业务用例重跑通过。 |
| F-3的CAS错位解释 | **驳回此归因** | API测试入口、worker的`KEI_STORAGE_ROOT`、原执行fixture和测试CAS对象一致；原件、产物和发布ZIP摘要匹配，现有同对象交付正常。无证据支持API读生产CAS、worker写测试CAS导致本轮失败。未把结论外推所有历史运行。 |
| F-3具体拦截者与历史外推 | **修正并限制** | 目前可定位到IDM Advanced Integration标记，仍未确认具体扩展、原生模块或设置的介入机制。“所有attachment＋ZIP必被拦”及“更早204必定同根因”未完成因子验证，不采纳为普遍结论。无需修改系统设置、附件头或摘要门禁。 |
| F-4 1024宽高度差 | **修正符号，保留功能例外** | 定向复现为实际页文档总高**比原型高10px**，不同于原报告的-10px。原型表格容器`overflow:hidden`裁切列，正式页`overflow:auto`保持列可达，经典水平滚动条贡献10px。保留可横滚的功能性差异，不能用`overflow:hidden`裁掉真实列来消除高度。仍须在复测中明确验证横滚和末列可达。 |

视觉定向证据：[F-2／F-4复现](../../../../.tmp/m3-visual-fidelity/codex-review/visual/f2-f4-reproduction.json)、[滚动条隔离](../../../../.tmp/m3-visual-fidelity/codex-review/visual/scrollbar-isolation.json)及[修复方案测量](../../../../.tmp/m3-visual-fidelity/codex-review/visual/f2-fix-options.json)。这些属于GPT定向复验；实际浏览器、滚动条、动效与测量状态以各记录为准，不改写原独立记录中的数值。

## 最终修复、自检与交接

实际改动为HomePage、HomeMarkup、OverviewPage、portal.css共4个产品源码文件及home.spec.ts一个既有测试。没有改后端、API、catalog/processing业务或依赖；银墨灰及原型保持原样。本轮沿用已有shadcn研究，续查官方GitHub仓库维护状态（2026-11-13仍有推送），不另装模板。

F-1文案改为“功能演示”，示例披露保留。F-2允许手机标题说明收缩、省略，并在DOM及title中保留原始完整范围。F-4保留原生横滚。首次开发回归还发现首页桌面章节按钮提前setStep、滚动中又退回的短暂闪回：现按原型由实际滚动驱动桌面选中状态，自然展开时才直接选择；测试监听scrollend后再定位，不靠固定延时或强制点击。

最终开发自检：lint通过、15项单元通过、tsc与构建通过；同一最终源码的一次完整隔离Chromium浏览器回归**21 passed（1.1m）**。初轮遗漏隔离标记及章节等待问题的**7 passed / 4 failed / 10 did not run**保留为失败轮次，不合并计数，也不覆盖原独立结果。具体日志、84个前端源/测试/配置文件的实际SHA绑定见`candidate-02/developer-evidence/review/checks/`。

最终布局复测为5视口×正常/减少动效×经典/隐藏滚动条共20对，无JS错误、无API写入、无页面横溢，末列均可横滚到达。390宽约54px下推消除；F-4保留经典390/1024的10px滚动条功能差异。最终测量与40张视口截图见[最终布局证据](../../../../.tmp/m3-visual-fidelity/codex-review/visual/after-final/round-1/measurement.json)，旧after证据属于随后章节状态修复前，不能冒充最终源码截图。首页正常章节操作另由最终21项浏览器回归覆盖。

完整固定对象为`E:/Codex存储/KEICurator-audits/M3-visual-fidelity/candidate-02`，冻结时间、文件数、字节、SHA以该目录实际metadata.json、manifest.json及developer-evidence/manifest.json为准；这些元数据和来源摘要避免在源树内循环回填。原candidate-01和独立原报告不改。状态`awaiting_glm`，具体继承范围、环境和独立补测步骤见[增量交接](handoff-02.md)。

独立复测须覆盖F-1／F-2修订与受影响状态、F-4横向滚动可达，并在明确可正常下载的隔离环境实际补足原XLSX下载后的许可／503恢复／窄屏／撤回断言及原`did not run`用例。GPT的同对象只读下载成功不替代这部分。原独立执行仍保留failed／did not run；新轮结果单列署名实际执行者，GPT之后再核对报告和证据。
