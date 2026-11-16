# 当前交接状态

更新时间2026-11-16。**M3与M4.1范围内代码已按用户授权拆为4条中文本地提交（`de42b61`后端、`c459bde`前端、`53f4df7`设计、`6395ec5`协作文档），未推送。** 提交前已将M4.2a内容整体剥离并另存，工作区精确回到M4.1终态（1050基线成员除3处状态文档外逐哈希一致），剥离后实测后端324项、前端lint/15单元/构建及OpenAPI重导出全部通过。**M4.2a仍未通过**：代理复核已驳回其"残余风险"定性，`_check_view`观测快照损坏可致读取500与recover无法提交interrupted，修复未做。

**M4.1订阅与检查任务基础已通过GLM独立测试及GPT报告复核并收口，见[最终技术复核](../development/stages/m4-1/codex-final-audit.md)。** 用户“可以的，开发吧”已批准M4原型；持久订阅、检查/尝试/观察/固定待获取任务及CLI恢复已实现，后端324项、前端15项及工程检查通过。真实外部连接器、下载、Dagster与生产订阅页面尚未实现；下一小阶段为M4.2a官方来源接入，本轮未开发。

**[M3最终技术复核与验收](../development/stages/m3/codex-final-audit.md)已通过。** 用户明确接受本次ZIP下载项采用GLM隔离Chromium实际下载及SHA结果，原DSH 204仍作为已知环境问题保留。M4设计批准、原型13组点击与窄屏自检不替代M4.1业务验收；实际能力与未覆盖项见[本步自检](../development/stages/m4-1/self-check.md)，证据边界以[最终技术复核](../development/stages/m4-1/codex-final-audit.md)为准。

**M4.1固定范围（已验收）**：开工基线`E:/Codex存储/KEICurator-audits/M4.1/baseline-01`（1038源成员，manifest `e9395d95f665b981b08b05e09a1315d539c4cbbd3ad69b1d6b774cd10d06bd9b`）；候选`E:/Codex存储/KEICurator-audits/M4.1/candidate-01`与收口`E:/Codex存储/KEICurator-audits/M4.1/acceptance-01`保留不改写，确切摘要以metadata/manifest为准。相对本步基线实现、测试及API契约新增7/修改6/删除0，另更新后端说明与协作文档；既有数据库模型前缀保持不变，当前源码与证据含未跟踪文件。数据库只在55433隔离测试库迁移/清理，55432数据保留；旧API8022/Vite5183未加载M4.1，不作为新接口验收服务。

**分支隔离**：主工作区`E:/Codex存储/KEICurator`保持`codex/m3-processing`；实验工作树`E:/Codex存储/KEICurator-demo`的`codex/frontend-demo-impeccable`由DSH并行修改，本次没有进入、切换、合并、改稿或重启其服务。生产沿用8898 Home/Portal与银墨灰，实验方案B不作为主分支整改前提。

**验收依据**：GLM全量与双轴报告已由GPT逐项裁定，修复增量275项后端、64语义样本+2身份拒绝、3条CLI链路+1重试、单次21项浏览器回归证据有效。前端工程及未变PDF/XLSX按范围继承；19具名日志/旧下载体/历史账本等证据边界继续见[增量复核](../development/stages/m3/codex-incremental-01-audit.md)，没有补造历史记录。替代工具接受只适用于本轮M3的一项，不免除后续GLM门禁。

**固定实现与收口**：`E:/Codex存储/KEICurator-audits/M3/candidate-01`的1028源文件及1456开发证据不变，GLM增量393列名证据清单为`9441073c0996436247008cac6c237057da7e970b59a912b274c836897f6f2c3a`。本轮重新核对实现零漂移；新增M3最终报告/状态和M4原型文档另行归档，不覆盖旧候选。

**提交资格**：独立测试及GPT技术复核条件已满足，建议按完整加工后端、正式前端、设计原型、协作验收文档等逻辑拆分，见[提交准备](../development/stages/m3/commit-readiness.md)。本次用户要求检查提交条件，未明确要求创建新提交；按现行规范保留未提交代码、暂存为空，不推送或合并。该授权边界不阻止M4调研/原型准备。M4新稿不混入M3已验证实现范围。

最新视觉依据：[8898首页](http://127.0.0.1:8898/#home)、[8898 Portal](http://127.0.0.1:8898/#portal)与[Apple玻璃深化v3原始HTML](../../design-demos/apple-glass-refinement-20261114/index.html)，SHA-256 `d78cc483c7abe8669aad094980c750758969c447057ea68c7f32db479ed6b36d`。银墨灰已选定，不再标为配色待选；字体尺寸、间距、层级、材质、控件及滚动须按实际原型还原，并以相同视口/颜色/状态的成对截图及几何测量核实。8899只作历史结构参考，冲突时8898 Home/Portal实际样式优先。真实业务数据与门禁保留，原型合成数据不冒充运行数据，最新决定见[批准记录](../design/direction-approved.md#首页与portal一比一还原银墨灰2026-11-14)。

前次用户批准（历史）：“也还行吧，先这样吧，你重构一下这部分代码，然后后续的模块开发也采用这样的模式先过一下原型，上面的讨论的重点需要记录到相关的md文档中，方便检索”。当时据8899接入工作区结构并建立[原型先行流程](../design/prototype-first-workflow.md)；用户随后否决视觉落地，该实现和自检不能视为符合当前指定。后续模块先开源参考与可操作原型、批准后实施的长期要求继续有效；M4本轮批准另见[记录](../design/direction-approved.md#m4来源订阅与持续取数流程2026-11-15)，不免除独立测试。

本会话用户要求已授权工作直接继续，不重复主动询问确认。2026-11-14工具权限已切换完全访问、无需审批；沿用用户E盘存储约束和阶段验收门禁。M3.5流程批准“按这套流程开发”已取得。

2026-11-14前序探索（历史）：用户要求重新探索首页与Portal共同的Apple精修、玻璃、动态数据与控件系统，从[三方向](../../design-demos/unified-experience-20261114/README.md)选择C，要求去掉紫色、补足首页渐进滚动，并以生产Portal布局承接C材质。[C修订原型](../../design-demos/prism-refinement-20261114/README.md)当时提供冰川蓝/松石青/银墨灰三个备选，未定最终色、未批准覆盖生产。最新要求已固定8898 Home/Portal及graphite并纳入生产首页；历史探索记录不再限制本次授权，旧候选与原型保持原样。

C前一版自检36组渲染及15项操作通过。用户随后反馈仍需更接近Apple/拟态玻璃且Portal排版奇怪，[最新深化](../../design-demos/apple-glass-refinement-20261114/README.md)改为单窗、单工具栏、轻量总览/短趋势和首屏资产，首页同步精修。验证记录保留真实窄屏失败、定位和复验，不把旧通过结论外推新版；具体以新版verification为准。原型仅合成示例，不连接业务API，不改变M3独立验收门禁。

8898原型当时自检：36组合首轮33通过，修复后7个受影响组合及最终抽屉转换复验通过，未变范围明确继承；最终图按实际源重拍，当时151生产文件/旧C原型/冻结清单摘要不变。原始HTML SHA如顶部所列。该轮原型交付时尚未批准覆盖生产或选定配色；最新指令现已批准Home/Portal还原并固定graphite。历史原型自检不证明本轮生产修订已经通过。

用户另要求Codex子代理默认High，已在E盘项目配置设置并验证项目层真实加载；作用域和当前会话显式调度见[子代理设置](codex-subagents.md)，未改C盘全局配置。

2026-11-14右区探索（历史）：用户认可左侧导航，要求先查成熟活跃GitHub产品/组件。[右工作区调研](../research/right-workspace-open-source-20261114.md)核实了Twenty、Supabase、Label Studio、CVAT等实际源码与许可。[独立对照稿](../../design-demos/reference-workspace-20261114/README.md)在同一C/Apple方向中将右侧改为连续资料表、旁侧详情、内容画布与问题定位。用户曾批准本部分正式重构，生产落地随后被否决视觉相似度；8899现只保留历史参考，当前执行顶部8898还原要求。旧原型原始README/spec未改写。

对照稿当时的[自检记录](../../design-demos/reference-workspace-20261114/verification/report.md)为质量17项、壳修复46项及排序2项；不同轮次不合成全量通过数。当时151生产文件未改；此后经最新批准修改真实前端，不能再用该原型preservation证明当前生产未变。旧8898/8899原型及M3.5冻结副本仍未改写。

上轮正式重构[自检](../development/stages/m3-workspace-ui/self-check.md)（历史）：新增5/修改12个前端文件，当时后端和首页源码不变；lint、15单元、type/build通过；21个不同既有浏览器用例分轮通过，真实XLSX/COCO发布/获取/阻断/撤回和四尺寸受控证据布局有证据。未在最后一次源状态单次重跑完整21项，继承与复验范围明确。旧候选`E:/Codex存储/KEICurator-audits/M3-workspace-ui/candidate-01`保存该轮源树及证据，metadata/manifest为确切身份，保持不可变。用户已否决视觉相似度，不能将这些通过记录当作最新一比一视觉验收；当前首页明确允许修改。上轮测试服务记录为Vite5173→隔离API8012/kei_curator_test，进程身份见`.tmp/m3-workspace-ui/services.json`，接手先核实现状；该轮没有清库或修改业务库。

## 既有结果与交接演进（历史记录）

1. 分支`codex/m3-processing`，base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，暂存为空。既有四条中文本地提交保持，M3.1～M3.5代码未提交；本轮未推送、合并或部署。
2. M3.4复核结论和固定对象保持原样，见[最终复核](../development/stages/m3-4/codex-final-audit.md)。用户说明实际DS测试，原GLM署名报告未改写；分项证据和明确的浏览器/失败日志缺口不变。
3. M3.5已实现真实加工工作台、结果/问题中文位置、输入/尝试/产物血缘、人工范围及依据、固定清单发布、按SHA获取、永久撤回及历史；补齐原件撤回原因M3-Q2。来源许可、原件隔离、硬失败/未知/未评估和完整性门禁保留。工作者仍是现有独立CLI，HTTP仅入队，不声称已接自动调度。
4. 开发自检：后端262项通过；前端lint/15项单元/type/build通过；四类真实parser交付7场景、133个HTTP步骤通过；最终隔离Chromium完整浏览器回归21项通过。各计量分别记录，不混成总通过数。具体失败/修复、证据、语义范围和未覆盖项见[自检](../development/stages/m3-5/self-check.md)。
5. 本轮原始下载trace和当前Edge对照均明确返回`Intercepted by the IDM Advanced Integration`，同一ZIP经Python及隔离Chromium为200/23,081B/SHA一致，Chromium实际保存成功；前端正确拒绝204空内容。具体注入模块/设置及历史全部204是否同因未证明。未改系统设置、附件头或摘要校验。原独立失败不能被GPT定向成功覆盖。
6. 视觉candidate-02为本轮M3报告复核的已固定输入；当前修复对象改为[M3增量交接](../development/stages/m3/incremental-handoff-01.md)的完整候选，状态`awaiting_glm`。candidate-01、原报告、旧M3.5与工作区候选不改写；新差异清单相对candidate-01，旧通过不自动覆盖新源。
7. 原独立结果：candidate-01的1019文件校验一致；5视口首页header/h1及总高一致；工程检查通过。原文“几何通过”须受F-2/F-4及未测下方交互范围限制。报告署GLM、用户称DS，记录两者而不改写署名。
8. GPT逐项裁定：F-1已改4处“设计原型”为“功能演示”，保留固定示例披露；F-2真实原因为经典纵向滚动条压缩宽度后较长说明挤落页签，图本体双方均200px、270.4是整个tabpanel，已修复标题适配；F-4复现为正式页高10px而非原报告-10px，来自原生水平滚动条，保留列可达的功能例外。另修复桌面章节提前选中闪回并让测试等待scrollend。
9. 修复后最终开发自检：lint/15项单元/tsc/build通过；一次完整隔离Chromium浏览器回归21项通过（含XLSX/COCO）；最终20对Portal几何无横溢，末列全部可达，手机约54px下推消除。初轮隔离标记遗漏和章节等待失败证据保留。当前修改为4个产品源码文件、1个既有测试及交接文档；后端/API/catalog/processing未改，详情见[新交接](../development/stages/m3-visual-fidelity/handoff-02.md)。
10. **GLM已完成candidate-02独立复测**，见[candidate-02 GLM独立复测报告](../development/stages/m3-visual-fidelity/glm-incremental-02-test-report.md)。核对：1022文件逐文件SHA、候选↔工作区drift=0/1022、163个实现文件测试前后零漂移。实测确认：**F-1** 全页"设计原型"0处／"功能演示"4处，示例数据、固定合成示例、不执行真实发布等披露保留；**F-2** 5视口图表本体差0、表格Y差≤0.08px（原54.08），窄屏说明为ellipsis+title且未删统计口径；**F-3** 隔离Chromium中fetch 200/9,543字节/SHA一致，真实下载事件保存成功且SHA匹配，确认是本机msedge+IDM拦截的环境问题、产品门禁未削弱；**F-4** 确认为+10px功能例外且390/1024末列均可横滚到达（maxScroll 403/51）；首页章节状态随滚动可逆更新无闪回。
11. **GLM本轮更正自己上轮的两处错误**：原"390宽图本体270.4px致偏高"实为整个页签面板高度，两侧图本体均200px；原"1024宽-10px"符号应为+10px。同时更正"8012指向evidence/glm/objects"的误判——实际由`serve_api.py`启动、存储为`.tmp/m3-ui-browser/objects`，与交接要求一致。
12. **GLM本轮独立执行隔离Chromium完整回归：21 passed / 0 failed / 0 did not run（1.2m）**，含上轮失败的XLSX固定ZIP获取（第17项）及上轮未执行的COCO硬失败与原件撤回历史。未发现新缺陷。
13. **2026-11-15更新：GPT已复核GLM全量报告和双轴20项发现，修复两项实证问题，其余逐项裁定。** 下一步GLM按本页顶部新交接完成增量复测及DSH剩余项，不启动M4、不自动提交。
14. **GLM本轮未重跑**前端lint/单元/tsc/构建（依赖candidate-02冻结证据），后端262项pytest与Docling/OCR/XLSX/标注语义矩阵为`not run`（本轮未改后端，属继承范围）。

## M3.5及M3固定对象

以下是历史冻结对象，保持不可变；前轮`M3-workspace-ui/candidate-01`也不覆盖当前视觉修订。本次另行固定对象，独立验收须覆盖最终最新树。

- 已冻结`E:/Codex存储/KEICurator-audits/M3.5/candidate-01`，时间`2026-11-14T01:08:56.023442+08:00`，状态`awaiting_glm`。完整源树**641文件 / 42,267,113字节**，源码清单SHA-256 `b998e2328c0f69d99676497ab2201e3f724156532c29802e65d34842c1efa86f`。
- 累计未提交变更**124文件**，其中95个实际未跟踪源文件已纳入完整候选；无删除。`change-manifest.json` SHA `d10da946b9c0174affe9e55a4b6778352fe07404f9cc3a7c5ada50f869df9f5b`。相对M3.4累计覆盖层：新增42 / 修改18 / 不变64 / 移除0。完整源树不需要覆盖旧候选；差异清单与源码清单用途不同。
- 开发证据**511文件**，证据清单SHA `ed9ba677d6a132fbb6b5dbbe3fac93adc8d3e8fa1092199a2df73e794d4b6ee1`，包含失败轮次、最终日志/trace/截图、实际ZIP、六个已知真值输入与许可、运行身份引用及执行说明。秘密实值及嵌套ZIP扫描通过，不含配置凭据、模型权重、依赖或缓存。
- 确切Git基线`E:/Codex存储/KEICurator-audits/M3.5/base-9a3dd7f.zip`，546文件 / 35,957,333字节，SHA `546bf5fba0a810891dcd9ea8c7cae07617cc35db6faf33fde1be9e49990c0089`，已逐成员核对Git blob。旧候选未改写。
- 冻结即时仅本交接状态追加实际冻结元数据；随后用户另行授权首页/Portal统一设计探索，新增独立原型及设计/调研索引，不纳入旧候选，不改生产前后端。验收按原manifest核对业务对象；不能把新原型当成M3.5已批准实施。实际独立M3.5测试、整个M3测试、Standards与Spec审查均为`not run`，不预填验收模型版本或通过。

## M3.4 固定对象

- `E:/Codex存储/KEICurator-audits/M3.4/candidate-01/`：**82 文件 / 947,674 字节**，manifest SHA-256 `8a06bc9b8cb77bd096702b879f6271cf3d6d26c21f9a1e5d704877963eff30b2`，冻结时间 `2026-11-13T18:10:53.151816+08:00`；`delta-from-m33.json` 为 added 20 / modified 16 / unchanged 46 / removed 0。是累计未提交覆盖层，不是全仓；需先恢复上述确切 Git 基线再覆盖 files。包含已通过但未提交的 M3.1～M3.3，不改旧候选。
- 工作证据 `E:/Codex存储/KEICurator-audits/M3.4/evidence/`，冻结副本 `candidate-01/developer-evidence/manifest.json` 固定样本/日志/产物/身份。
- **GLM 独立测试证据** `E:/Codex存储/KEICurator-audits/M3.4/evidence/glm/`：17 份文件，`manifest.json` SHA-256 `b17eae8bde2876105e2a80bc660ababcff53614414491b3e3774060507ac9eb3`（活动服务日志因在写未纳入）。
- `backend/annotation-runtime/.venv`，Python3.12.10/Pillow13.0.0/PyYAML6.0.3；运行清单 E 盘 `runtimes/annotations/runtime.json` SHA `791a43b7184125e5b66c662160e017aa8b8107cff376a787cafd6b9e27f7281f`（测试前后一致），锁 SHA `15e782f2f325a9dba1d612d7f7db535745716bde5a5a034bf5dc652fe2c3eb73`。
- 样本 E 盘 `KEICurator-data/samples/m3-4`，truth SHA `b13a0fcd51dbdc57da1d56c4550e96f3f942fb67c6fe5ce3fdf2808aa579ccd9`（测试前后一致）；GLM 实测轮次为 **run-007**（开发自检为 run-006）。外部 CDLA 许可/固定 row/预览 JPEG 及显式 bbox-only 派生局限已登记，不冒称上游 COCO/YOLO 双导出。

## M3.3 固定对象

- 候选 `E:/Codex存储/KEICurator-audits/M3.3/candidate-01/`：**62 文件 / 730,654 字节**，manifest SHA-256 `f2596f1b3c371aa82abfc83bd34afc2648d461c2b1ba8846faad203eadb911e7`，冻结时间 `2026-11-13T14:35:33.868369+08:00`；`delta-from-m32.json` 为 added 17 / modified 17 / unchanged 28 / removed 0。包含已通过但未提交的 M3.1/M3.2，不是全仓快照，不改写旧候选。
- 开发证据 `E:/Codex存储/KEICurator-audits/M3.3/evidence/`，不可变副本在候选 `developer-evidence/`，`manifest.json` 固定日志/产物/脚本/输入引用。
- **GLM 独立测试证据** `E:/Codex存储/KEICurator-audits/M3.3/evidence/glm/`：17 份文件，`manifest.json` SHA-256 `90288511333e2198f0ef9c52cb34d69d2b891461281ced1708fca09aad8b010e`（清单实际含API日志，旧note相反，已在最终复核澄清）。
- 独立环境 `backend/table-runtime/.venv`，Python3.12.10/openpyxl3.1.5/defusedxml0.7.1/et-xmlfile2.0.0。运行清单 `E:/Codex存储/KEICurator-data/runtimes/xlsx/runtime.json` SHA `be402f714050d0e0ced89384e3f26c4bf38dbcedc26e9585377cf1be054f6ab8`（测试前后一致），锁 SHA `1856812b6172229d2606daab1b50915b3603613b592717caa55c3e8f9793dad7`。
- 样本 `E:/Codex存储/KEICurator-data/samples/m3-3/`；22 个 XLSX 含 21 原创及 1 官方附件，真值清单 SHA `d5f501639602699273893cbe66436e24b6072b3fb4dbdeeab3d9889eba457afb`（测试前后一致）；BPE 附件的 OGLv3/选定三格真值在清单 external 字段登记，不冒称全表正确。

## M3.2 固定对象

- 路径 `E:/Codex存储/KEICurator-audits/M3.2/candidate-01/`；含 M3.1 未提交实现及 M3.2 增量的累计变更覆盖层，基线仍为上述 HEAD。文件数、字节、冻结时间、manifest 摘要见 `metadata.json`（45 文件、569,932 字节、manifest `35b8085a…`）；相对 M3.1 的新增/修改/不变范围见 `delta-from-m31.json`（18/15/12/0）。
- 当前开发证据 `E:/Codex存储/KEICurator-audits/M3.2/evidence/`；冻结副本在候选 `developer-evidence/`，其清单固定自检日志、实际输出、样本及模型引用。独立复验不得改写冻结副本。
- GLM 独立测试证据 `E:/Codex存储/KEICurator-audits/M3.2/evidence/glm/`，`manifest.json` 登记 19 份文件哈希（清单实际含API日志，旧note相反，已在最终复核澄清）。
- 文档环境 `backend/document-runtime/.venv`；模型包 `E:/Codex存储/KEICurator-data/models/docling/bundle.json`，SHA-256 `5fe8ecba83b8414aafd965cc5480d0dd981e53735fbd84f53b58a19754967e60`（测试前后一致）；原/外部样本 `E:/Codex存储/KEICurator-data/samples/m3-2/`。不把依赖或模型加入Git。

## M3.1 冻结对象

- M3.1 基线为上述 HEAD，候选 `E:/Codex存储/KEICurator-audits/M3.1/candidate-01/`：27 文件变更覆盖层、243,897 字节；manifest SHA-256 `e5383fb9edce2e622d80a532ad55927af10d7fe611bdcce3852229be4b797a95`。不是全仓快照。
- 开发者自检证据 `E:/Codex存储/KEICurator-audits/M3.1/evidence/`；独立测试证据 `evidence/glm/` 的 19 文件清单 SHA-256 `4e29899ab7ac5489afb41fb773eb9beb3d26e51820a765c20de927d84c364586`；GPT 定向核对见 `evidence/codex/report-verification.json`。
- 后续源码变化属于 M3.2，不改写 M3.1 候选；M3.1 实现尚未提交，M3.2 候选已包含其既有未提交覆盖层并明确增量。

## 已完成节点与历史证据

M1、M2 已验收；M2 candidate-03 见[最终复核](../development/stages/m2/codex-final-audit.md)。M3-UI candidate-02 已完成 DS 对 GPT 补丁的复测及 GPT 最终复核，见[最终报告](../development/stages/m3-ui/codex-final-audit.md)；历史 DS 接续开发自测与补丁验收分别记录，不外推独立性。

M3-UI 冻结候选仍为 `E:/Codex存储/KEICurator-audits/M3-UI/candidate-02`，252 文件，manifest SHA-256 `715dc6961b8b9b3e9bc6432ee1344655661ee0688b9eb626842845bfba61485e`。旧会话 ZIP 和历史候选保持原样。文档入口见[索引](../README.md)，管理见[约定](documentation-guide.md)，旧路径见[迁移清单](../archive/path-migrations-2026-11-13.json)。

## 运行与边界

本轮缓存、TEMP、下载及隔离浏览器均在E盘。测试API8012只连接kei_curator_test、Vite5173代理它；本轮保留测试库数据、未清库或修改业务库。**原独立实测及GPT本轮复核沿用8898（原型）、8899、5173、8012**，未重启或重置服务。原报告称API/worker的CAS不同；GPT按监听进程、serve_api.py、worker环境、原fixture及实际对象核实，两者均为`.tmp/m3-ui-browser/objects`，本轮CAS错位解释不采纳。证据见新复核及冻结的下载定向记录。

M3.3历史TEMP例外仍按原记录理解。此前纯视觉轮未重跑完整后端/解析矩阵，不能外推UI自检；2026-11-15本轮实际新增275项后端与66项标注样本自检，GLM此前另有原全量矩阵记录，各轮分开保存，不将开发自检改名为独立验收。

M3.5完整加工发布已完成开发自检，GLM视觉还原实测另有报告；持续取数、知识库、Curator和Docker/K8s尚未开发。新增提交、推送、合并和部署分别按用户授权。

## 历史开发者接替与提交资格核对（2026-11-14）

以下为当时记录，2026-11-15用户已交回GPT。用户当时明确指定：GPT 额度耗尽，由 Deepseek 暂时接替 GPT 承担**开发者**职责。该轮只转移开发，不转移验收。规则已写入 [AGENTS.md](../../AGENTS.md) 与[角色与交接](roles-and-workflow.md)，要点：

1. 本轮开发产物记开发自检，完成必要测试后固定待测范围、设 `awaiting_glm`、保留未提交代码并停下。
2. Deepseek 不得兼任本阶段独立验收；小阶段测试栏留给 GLM 或用户另行指定、未参与该阶段开发的角色。
3. 原 “GPT 最终技术复核” 栏位保留，由 GPT 额度恢复后填写，或由用户明确指定的另一未参与开发者代理。
4. GPT 额度恢复或用户另行指定后本切换结束，历史记录不回写。

**提交资格核对（只读，未执行任何提交）**：按 [AGENTS.md](../../AGENTS.md) 与[提交规范](commit-convention.md)，提交需同时满足“逻辑完整可回退”“小阶段 GLM 测试及 GPT 报告复核通过”“用户提交授权”三项。当前实测状态：

- 授权：尚无任何提交授权记录。用户本次只授予开发者角色，不构成提交授权。
- 门禁：M3.1～M3.4 已有独立测试与 GPT 复核，可支撑按阶段拆分；**M3.5无独立小阶段报告（2026-11-15整个M3大阶段全量矩阵已实测，但视觉基准变更与双轴发现待处置，见"下个会话入口"）**，整个M3最终门禁未判定。
- 工作区：533 个待提交条目（45 修改、5 删除、483 未跟踪，其中 481 在 candidate-02 内）；暂存为空；`git diff --check` 通过；未发现凭据或大文件。
- 可拆分性：M3.1～M3.4 的 `candidate-01/files` 完整可用（27/45/62/82 全命中），但 M3.1 的 15 个新增实现文件中有 9 个已被后续阶段改写，M3.2 有 1 个（`backend/src/kei/processing/documents.py`）。**严格按阶段还原历史时点需要从各候选快照取文件，不能直接用当前工作区。**
- 被 git 忽略而未纳入提交：`.codex/config.toml`（本地子代理配置，按约定不入库）与 `docs/development/stages/m3-visual-fidelity/glm-incremental-02-test-report.md`（candidate-02 冻结后写入的独立复测报告，属验收记录，应随文档提交一并纳入而非混入实现提交）。

结论：**当前不具备提交条件**，原因是缺提交授权与 M3.5/视觉还原阶段门禁未闭合，不是工作区状态问题。

## 下个会话入口

**本轮用户已接受M3仅ZIP项使用GLM Chromium替代验收，GPT已据此[正式收口M3](../development/stages/m3/codex-final-audit.md)。** 原DSH下载异常不改为passed，也不继续阻挡本轮阶段推进。

用户已批准[M4.0原型](../../design-demos/m4-subscriptions/README.md)，原始HTML不变；[调研](../research/m4-continuous-acquisition-2026-11-15.md)和[原型13组自检](../development/stages/m4/prototype-self-check.md)保留。当前停在**M4.1 `awaiting_glm`**：先读[Spec](../development/stages/m4-1/spec.md)、[自检](../development/stages/m4-1/self-check.md)及[GLM交接](../development/stages/m4-1/handoff.md)，核对新候选哈希，实际执行本步链路。GPT本步开发自检不冒充跨模型验收；GLM报告交回并经GPT核对通过后，下一步才是M4.2a真实官方来源接入。

提交方面已达到测试与技术复核条件，但本轮仅核对资格，按[提交准备记录](../development/stages/m3/commit-readiness.md)保留代码，不自动commit/push/合并。主分支和实验demo仍隔离，禁止把M4尚未验收的新稿标成M3已验实现。

API8022/Vite5183是M3验证服务，未重启且没有本步新代码；旧8012/5173也不是M4.1对象。pytest使用第二PG55433，原55432现存数据保留；不得直接运行会覆盖连接到原配置的backend.ps1 check。按本步交接单使用受保护的隔离复验入口，先核实实际服务身份；原原型和实验服务不重启。

复验方法提醒（避免重复踩坑）：
- `Emulation.setDeviceMetricsOverride` 在跨工具调用时会重置，必须**在同一次脚本调用内完成"设尺寸→测量→截图"**，否则会得到与截图不一致的1264×805几何值。
- 项目 `playwright.config.ts` 硬编码 `channel:'msedge'`，该通道已被IDM拦截下载。跑下载相关用例须用内置Chromium（设 `PLAYWRIGHT_BROWSERS_PATH=E:/Codex存储/KEICurator/.cache/playwright-browsers` 并覆盖config去掉channel），且必须显式 `KEI_E2E_ISOLATED=1`、从 `frontend` 目录执行。
- 参照原型需带 `?palette=graphite`；`about:blank` 页面内跨源 fetch 会失败，须先导航到同源URL。

业务矩阵继续读[M3.5/M3交接单](../development/stages/m3-5/handoff.md)、[功能自检](../development/stages/m3-5/self-check.md)及[M3 Spec](../development/stages/m3/spec.md)。[上轮工作区交接](../development/stages/m3-workspace-ui/handoff.md)与[其自检](../development/stages/m3-workspace-ui/self-check.md)仅作已有实现、历史测试及固定候选参考。复用既有M3.1～M3.4有效报告及证据，不改写历史候选或原GLM署名报告。
