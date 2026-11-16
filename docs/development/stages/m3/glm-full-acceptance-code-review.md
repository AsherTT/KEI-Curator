# 双轴代码审查报告（M3大阶段，未提交快照审查）

> 依据 [.agents/skills/code-review/SKILL.md](../../../.agents/skills/code-review/SKILL.md)。审查结论不替代运行测试；两个轴线分别报告，不混排问题。

用户要求先验收未提交代码时，按 [项目未提交验收规则](../roles-and-workflow.md#未提交代码验收) 执行。无 HEAD 时下面 Git 固定点字段写“不存在”，记录基线/候选快照、清单与 `git diff --no-index`；这是明确的项目适配，不声称执行过三点 diff。

## 范围与前置核验

- 审查角色（GLM / Deepseek）／实际模型版本／时间：**GLM**（本DSH会话，模型版本宿主未提供不虚构）；2026-11-15 00:12～00:30 执行，两轴子代理并行。
- 是否参与该阶段开发；接替时原审查／本次实际审查范围：未参与M3.1～M3.5及视觉还原开发；本次为首次双轴审查，无接替。
- 任务／分支／工作目录：M3大阶段（M3.1～M3.5+视觉修订candidate-02）；分支`codex/m3-processing`；工作目录`E:\Codex存储\KEICurator`。
- 固定点及来源（缺失则先询问，不擅自选取）：Git基线`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`，来源为[M3.5交接](../../development/stages/m3-5/handoff.md)固定对象及其确切源归档。
- baseSHA（固定点解析值）／merge-base SHA／headSHA：base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`（全部实现未提交，HEAD即基线；无merge-base差异可取）。
- 基线／候选快照路径、SHA-256 清单及实际 diff 命令（未提交阶段）：基线=`E:/Codex存储/KEICurator-audits/M3.5/base-9a3dd7f.zip`（SHA `546bf5fba0a810891dcd9ea8c7cae07617cc35db6faf33fde1be9e49990c0089`，652成员解压至`M3/independent-runtime/base-9a3dd7f/`）；候选=`E:/Codex存储/KEICurator-audits/M3-visual-fidelity/candidate-02/files`（manifest `48f326ba…`，本轮已1022/1022核对）。实际命令：`git diff --no-index <解压基线> <候选files>`（退出码1=有差异，符合预期）；全量531文件/51,731插入/3,550删除；聚焦实现167文件（docs/design-demos/.tmp除外）生成`impl-diff.patch`（459KB，`M3/independent-runtime/`）。
- 固定点解析命令与结果：`git rev-parse 9a3dd7f…` = `9a3dd7f9f08a322c6bd2f081483fe492d214b70d`（HEAD一致）。
- 捕获的完整 diff 命令：`git diff 9a3dd7f...HEAD` 为空（HEAD==基线，实现全在未提交工作区）——如实记录，改用未提交快照审查适配。
- 提交列表命令及记录：`git log 9a3dd7f..HEAD --oneline` 为空（无新提交）。
- diff 证据路径／是否非空：`E:/Codex存储/KEICurator-audits/M3/independent-runtime/impl-diff.patch`（459,019字节，非空）。
- dirty 文件与未提交改动（默认不属于上述已提交 diff）：即本次审查对象（533条目）；文档类改动（docs/、AGENTS.md、PRODUCT.md、README）不进入impl-diff聚焦，但全量stat已覆盖核对。
- 已提交模式 ref 无效，或选定模式 diff 为空：是——按项目未提交验收规则以快照审查替代，未给出“已提交代码通过”的冒称结论。
- 审查期间 HEAD 是否变化（变化则重新固定范围）：未变化（验收期间工作区产品源码零漂移）。

## 依据与执行

- Spec 来源（依序查提交 issue 引用、指定路径、匹配的 docs/specs；均无则询问）：无提交（无issue引用）；用户指定路径——[M3总Spec](../../development/stages/m3/spec.md)、[M3.1](../m3-1/spec.md)～[M3.5](../m3-5/spec.md)各Spec、[M3视觉还原Spec（方案B修订版）](../m3-visual-fidelity/spec.md)、[方案B批准记录](../../design/direction-approved.md#方案b8898材质语言加重新构图2026-11-15)。
- 用户明确无 Spec 时：不适用。
- Standards 来源（包括存在的 CODING_STANDARDS.md、CONTRIBUTING.md 及相关约定）：不存在CODING_STANDARDS.md/CONTRIBUTING.md；采用[AGENTS.md](../../../AGENTS.md)（最小直接实现、E盘约束、不冒称测试）、[backend/README.md](../../../../backend/README.md)（HTTP只入队、worker隔离、门禁语义、内容寻址、成功历史不可篡改）、[frontend/README.md](../../../../frontend/README.md)（client.ts校验、示例隔离、无CDN、64KiB纯文本证据、下载SHA校验、撤回永久）。
- Standards 子代理：任务标识／完整 diff 与提交列表已提供：是（impl-diff.patch路径+基线/候选路径+变更规模；提交列表为空已说明）。
- 固定 smell baseline 全文已从技能提供给 Standards 子代理（仓库标准优先；smell 是判断项）：是（12项Fowler smell全文随prompt提供）。
- Spec 子代理：任务标识／diff、提交列表、Spec 已提供；或明确跳过理由：已提供全部Spec路径与契约表要点；未跳过。
- 两个轴线是否按技能并行、独立执行；不能满足时记录限制，不冒充已完成：**是**（两个独立subagent并行执行，context不互污染）。

## Standards

状态：**完成**。

| 严重性 | 类型（明确违规／判断项） | 文件与行号 | 标准出处或 smell | 发现、影响与证据 |
| --- | --- | --- | --- | --- |
| 中 | 判断项（Repeated Switches + Shotgun Surgery） | backend/src/kei/modules/processing.py:104-141,375-424,446-476；documents.py:180、tables.py:47,52、releases.py:50,62、CreateRunDialog.tsx | smell baseline：Repeated Switches/Shotgun Surgery | 按处理器名三次平行if/elif分发（create/版本校验/转换分发）；处理器版本字面量"2.150.0"/"3.1.5"散布4+文件，升级一个处理器需多文件同步修改。releases.py的PROFILES注册表模式可复用。 |
| 中 | 判断项（不当亲密） | backend/src/kei/modules/releases.py:266 | smell baseline：Feature Envy变体 | `Catalog._source_allowed(...)` 跨模块调用他人私有方法，Releases耦合Catalog内部实现，应提为共享公开判定。 |
| 低 | 判断项（Duplicated Code） | processing.py:58-61；releases.py:172-183,320-322 | smell baseline：Duplicated Code | 规范化JSON摘要三处实现（无separators/含separators/内联第三份），且第三份与同文件`digest()`重复。 |
| 低 | 判断项（Duplicated Code） | backend/src/kei/processing/tables.py、annotations.py | smell baseline：Duplicated Code | 两Processor结构孪生（初始化/identity()/convert()约85%同形），仅常量不同。 |
| 低 | 判断项（Duplicated Code） | frontend OverviewPage.tsx:5571与AssetTable | smell baseline：Duplicated Code | `typeNames`与`kindNames`完全相同的类型名映射表。 |
| 低 | 判断项（Speculative Generality） | frontend OverviewPage「更新记录」Tab；HomePage调色板选择器 | smell baseline：Speculative Generality | 恒空占位页签；仅一个禁用固定选项的选择器（视觉Spec固定graphite，可能属历史残留）。 |
| 低 | 判断项（Primitive Obsession/魔法数） | frontend HomePage.tsx dataset动作总线；-92偏移×4处 | smell baseline | 根级dataset字符串分发（data-route/homeKind等）；顶栏偏移魔法数未命名。 |
| 低 | 判断项（一致性） | HomePage.tsx:4960 vs :4944 | smell baseline | `jump()`未用`CSS.escape`，同文件hash效果用了。 |
| 低 | 判断项（配置散布） | settings.py、documents.py:17、releases.py:657 | smell baseline：Data Clumps变体 | E盘根路径三处独立硬编码。 |
| 低 | 判断项（Duplicated Code页内） | HomePage.tsx topbar与preferences面板 | smell baseline | 同两个开关在topbar与面板重复渲染。 |

文档化标准核对结果（作为证据列明，未构成违规）：HTTP只入队/读取✅（worker.py CLI隔离）；门禁语义✅（not_evaluated/硬失败/缺字段/截断全阻断，releases.py:307-311,372-389,439-440；成功重试短路processing.py:353-354；撤回永久:834-838）；内容寻址✅（blobs.write无路径暴露）；E盘强制✅（settings.py:19-22+parser双重校验）；前端约定✅（首页零业务API、无CDN、EvidenceCanvas 64KiB纯文本、client.ts controlledBlob校验链超出约定要求、核对者"本机记录非身份认证"文案到位）。

## Spec

状态：**完成**。

| 严重性 | 类型（缺失／部分实现／范围蔓延／实现错误） | Spec 原句与位置 | 文件与行号 | 发现、影响与证据 |
| --- | --- | --- | --- | --- |
| 高 | 部分实现（时点性） | 视觉Spec（2026-11-14版）“一比一复刻8898 Home/Portal实际样式”；2026-11-15方案B裁决“材质照抄、构图重组” | frontend/src/features/home/home.css:1、HomePage.tsx:102-105 | candidate-02按已废弃的一比一基准实现并冻结（内嵌8898完整DOM）；方案B裁决后该基准不再适用。**非代码缺陷，是基准变更**：视觉验收须按方案B（材质层逐项对齐+构图层重组说明）重做，正式实施待开发者按demo树b2原型落地。 |
| 中 | 部分实现 | m3-5 spec“记录操作者填写值、产物及位置、对照依据、决定、说明” | contracts/releases.py:12-15、AttemptReview.tsx:85 | 人工核对`scope.locator`为自由dict、`note`自由文本，服务端无法校验所填位置确属产物内真实定位；必需项全选强制已实现（releases.py:620-633），但“范围/依据”真实性仅凭人工自述。与“填写核对者是本机记录”的定位一致，属已知限制，建议UI显式标注或提供定位校验。 |
| 中 | 部分实现 | m3契约“派生产物…来源页/单元格/图片标签引用…可定位到原件及对应处理版本” | modules/processing.py:519-523 | `ProcessingArtifact.source_locator`仅`{scope, version_id}`；页/单元格/行号定位在产物JSON内部（source-map.json/workbook.json），artifact级不可直接定位，需经“定位结构化证据”二级打开。功能可用（本轮DSH实测通过），粒度弱于契约字面。 |
| 中 | 部分实现 | M3.4 spec“执行时核对冻结身份及实际依赖” | annotation-runtime/convert.py:1040、modules/processing/annotations.py:55 | 标注runtime导入共享`kei.processing.image_structure`，但运行身份仅锁uv.lock与pillow/pyyaml；image_structure.py变更不触发新运行身份，共享代码变更不影响冻结身份声明。 |
| 低 | 部分实现 | M3.2 spec“多语种RapidOCR” | document-runtime/convert.py:120,228 | OCR固定`lang=["ch"]`+静态字符串"multilingual (ch)"，实际单语言配置。英文文本本轮实测可读（数字/英文场景pass），但多语种能力为声明性。 |
| 低 | 范围蔓延 | 视觉Spec“实现不扩展新的配色功能” | home.css:8-44 | blue/jade调色板残留死代码+切换机制（UI已固定graphite且disabled），属上一轮遗留未清理。 |
| 低 | 实现错误（性能） | —（质量属性） | modules/releases.py:542,755-823,683 | list()/state()/download()对每release/attempt重跑_assessment+全量ZIP逐成员SHA-256；`_zip`整包read_bytes（峰值≤66MiB）。功能正确（本轮133步+探针验证），多发布资产上有IO放大风险，建议延迟到需要时校验。 |
| 低 | 语义含混 | m3-5“撤回后…重新加工与核对会生成独立记录” | modules/releases.py publish路径 | publish对已撤回release幂等返回正常Read（download_allowed=false）而非显式“已撤回”错误；前端Badge正确显示“已撤回·永久停用”，实际影响小。 |
| 低 | 部分实现 | m3-5“可读取硬失败的检查报告定位问题” | releases.py review-content | 失败尝试不登记产物，review-content 409；硬失败报告仅经release-state/quality_report JSONB间接可读（本轮pytest/DSH验证可读），直读受限。 |
| 低 | 实现可疑（语义依赖） | —（契约） | contracts/releases.py、前端轮询 | `ProcessingRunRead.status`取最后尝试状态，前端自动刷新依赖该聚合语义；多尝试并行时展示为最新尝试，文档未明示。 |

正面确认（Spec要求且验证实现）：血缘字段完整（输入/尝试/错误/资源/config_sha256）；质量报告CAS与DB强制一致（releases.py:461-483）；撤回CHECK约束+不可复活；发布绑定输入版本/attempt/批准决定/证据SHA且每次获取重验；PDF坐标定位、XLSX公式缓存分离、COCO/YOLO split保全、前端真实API门禁与测试库隔离均对应实现（本轮业务矩阵实测佐证）。

## 分轴结论与交接

- Standards：发现总数 **10**（硬违规0/判断项10）／本轴最严重问题：处理器分发三重平行switch+版本字面量跨4+文件散布（未来Shotgun Surgery引爆点）／限制：静态审查，未运行性能剖析；格式类问题ruff/mypy/oxlint/tsc已强制故未列。
- Spec：发现总数 **10**（缺失/部分5、蔓延1、可疑4）／本轴最严重问题：视觉基准变更（candidate-02按废弃基准冻结，方案B重做待实施）；实现层最严重为人工核对范围/依据仅自由文本不可机验／限制：静态对照，动态行为以本轮业务矩阵实测佐证。
- 测试证据引用：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m3-full/`（262 pytest、三parser、133步闭环+9探针、DSH链路等）；审查发现中标注“实测通过”的项均有对应证据。
- 需修复项／下一角色／复审固定范围：修复项交开发者评估（处理器注册表统一、_source_allowed公开化、lifecycle:222核对查询、视觉方案B实施、发布读取性能、OCR多语种声明或实现对齐）；复审在方案B实施产生新候选后按增量执行。GPT最终复核本报告与测试报告后再定M3门禁。
