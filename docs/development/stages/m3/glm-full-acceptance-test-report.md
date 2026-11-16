# M3大阶段独立全量测试报告

> 只报告真实执行结果。未运行、受阻和跳过分别列明；服务能启动不等于测试通过。

## 测试对象与计划

- 任务／Spec 与验收条件：整个M3大阶段独立全量验收矩阵。按[M3.5/M3交接](../../development/stages/m3-5/handoff.md)、[M3 Spec](../../development/stages/m3/spec.md)、[独立验收准备矩阵](../../../../../KEICurator/.tmp/m3-visual-fidelity/codex-review-02/m3-acceptance-plan.md)（工作区副本）执行：后端四类检查（第二PG实例）、PDF/OCR、XLSX、COCO/YOLO真实语义、四parser完整发布闭环+独立探针、前端工程+隔离Chromium浏览器回归、指定DSH链路、Standards/Spec双轴审查。
- 测试角色（GLM / Deepseek）／实际模型版本：**GLM**（本DSH会话实际承担独立验收；宿主未提供可核对的具体模型版本，不虚构。执行期2026-11-14 23:10 ～ 2026-11-15 00:40）。
- 是否参与该阶段开发；接替时原报告／本次实际执行范围：**未参与M3.1～M3.5及视觉还原开发**（开发者为GPT Codex及同模型助手，见各阶段交接）。本次为全新执行，不基于本人旧报告继承——旧M3.1～M3.4报告保留原署名，本轮全部矩阵实际重跑，仅历史冻结证据（truth/runtime/model SHA清单）按哈希核对复用。
- 分支／baseSHA／headSHA／dirty 改动清单：分支`codex/m3-processing`；base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`（M3.1～M3.5全部未提交）；暂存为空；dirty为累计未提交实现（533条目：45修改/5删除/483未跟踪），验收期间未改任何产品源码。
- 候选快照／清单哈希与测试前后实现一致性：candidate-02 `E:/Codex存储/KEICurator-audits/M3-visual-fidelity/candidate-02`。测试前逐文件校验**1022/1022全通过**（manifest SHA `48f326baf6f1e7d5cef37b1c0b33dea433eea5115c4e77b7fd1997efa24324dc`与metadata一致；总字节112,448,178一致）；developer-evidence **222/222通过**（`4eea0aaa…`）。候选↔工作区漂移5个文档文件（candidate-02冻结后写入的验收记录，含本轮期间其他会话同步的方案B裁决），**产品源码零漂移**；实现文件测试前后零漂移。
- 测试时间与环境：2026-11-14 23:10～2026-11-15 00:40；Windows（本机）、Python 3.12.10（backend/.venv及三个parser独立venv）、Node 24.21.0、PostgreSQL 18.6两实例、Playwright内置Chromium（E盘browsers）、DSH dsh-browser-cdp（Chrome 157）。依赖锁：uv.lock（backend/document/table/annotation-runtime）按既有E盘环境使用，未重新sync。
- 计划范围（现有完整套件、新增场景、回归、浏览器场景）：见下表逐项。
- 覆盖映射（需求 → 用例或套件 → 证据）：见`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m3-full/EXECUTION-LOG.md`底账及manifest.json。
- 不在本轮范围内的能力及理由：持续取数、知识库、Curator、Docker/K8s（M4+，未开发）；方案B视觉重构的正式实施（用户2026-11-15裁决后待开发者实施，本轮不改生产前端）；真实用户人工语义核验（自动化以原创已知真值对照替代，不冒称人工已确认）。

## 执行记录

| 用例／套件 | 实际命令或操作 | 工具及版本 | 结果 | 证据绝对路径 |
| --- | --- | --- | --- | --- |
| candidate-02完整性 | 逐文件SHA-256校验1022文件+两份清单哈希+工作区漂移 | Python hashlib | pass | …\m3-full\manifest.json、EXECUTION-LOG.md |
| 后端ruff check | backend venv `python -m ruff check .`（KEI_TEST_DATABASE_URL→第二实例55433） | ruff | pass（0错误） | …\backend\ruff-check.log |
| 后端ruff format | `python -m ruff format --check .` | ruff | pass（63 files formatted） | …\backend\ruff-format.log |
| 后端mypy | `python -m mypy` | mypy | pass（28 files clean） | …\backend\mypy.log |
| 后端pytest全量 | `python -m pytest -v --basetemp <E盘>`（第二实例，conftest迁移+TRUNCATE仅发生在新实例） | pytest 9.2.0 | **pass（262 passed / 0 failed，41.44s）** | …\backend\pytest.log |
| PDF/OCR样本+链路 | `./scripts/documents.ps1 check` | verify_samples/verify_pipeline | pass（12样本场景+2链路；OCR实际执行） | …\documents-check.log |
| XLSX样本+链路 | `./scripts/tables.ps1 check` | verify_samples/verify_pipeline | pass（29场景+2链路+1重试） | …\tables-check.log |
| COCO/YOLO样本+链路 | `./scripts/annotations.ps1 check` | verify_samples/verify_pipeline | pass（64场景+2身份+3链路+1重试） | …\annotations-check.log |
| 四parser发布闭环 | `.tmp/m35_real_delivery_check.py --output-root <独立目录>` | 独立worker CLI+TestClient | pass（7场景/133 HTTP步） | …\real-delivery.log、real-delivery\run-001\ |
| 独立探针 | `probe_real_http.py`：真实8012 HTTP+真实worker CLI全生命周期+9项新断言 | urllib+worker CLI | pass（25步/9断言） | …\probe-real-http\ |
| 前端lint/单元/构建 | `npm run lint`/`npm test`/`npm run build` | oxlint/vitest/vite | pass（0警告；15 pass；built 235ms） | …\frontend-check.log |
| 隔离Chromium回归轮1 | `npx playwright test --config <独立配置>`（KEI_E2E_ISOLATED=1，E盘环境，保留数据） | Playwright+Chromium | **14 pass/1 fail/6 did not run** | …\browser-regression.log |
| 隔离Chromium轮2 | 同上（复现性确认） | 同上 | 同轮1 | …\browser-regression-round2.log |
| lifecycle补测 | 显式7个用例（含主用例重建前置） | 同上 | **7 passed** | …\browser-round3-skipping-failed.log |
| DSH链路（视觉+业务+窄屏） | dsh-browser-cdp逐项操作（见EXECUTION-LOG #16-18） | Chrome 157 | pass（17项） | …\dsh-*.png、dsh-chain-results.json |
| DSH F-3 ZIP获取 | UI点击×3+fetch/xhr×4+三方对照 | 同上 | **204空体复现（环境）** | …\dsh-f3-204-evidence.json |
| Standards/Spec双轴 | 未提交快照审查：解压base-9a3dd7f.zip vs candidate-02/files，聚焦167实现文件diff，两子代理并行 | code-review技能 | 完成（两轴20发现，0硬违规） | 见双轴审查报告 |

- 计数单位与去重规则：后端262为pytest用例数；parser计数为脚本自报场景数（各自独立计量）；浏览器21为Playwright用例数（轮1的6个did not run经显式补测轮覆盖，不重复计数）；DSH按检查项计。**各门类独立计量，不相加成"总通过数"。**
- 计划总数：按验收矩阵8个验收面全部执行。
- pass：全部验收面均有实际执行记录（见上表）。
- fail：1项——lifecycle:222（环境性，见失败详情）；1项——DSH ZIP 204（环境复现，非产品门禁失败）。
- blocked（未能执行）：无。
- skipped（明确跳过）：无。
- not run（尚未执行）：真实用户人工语义核验（自动化替代，不冒称）；方案B正式实施的视觉验收（待开发者实施后另测）；非Chromium真实浏览器、真实触摸设备。
- 核对：计划总数 = 实际执行 + 上述not run项；无未说明的动态增减。
- 失败／阻塞／跳过详情：
  1. **lifecycle:222"来源创建响应丢失时阻止盲目重复登记"**（fail→判定环境限制）：预期列表过滤后恰1条，实际0条。根因：测试库来源累计107→118条（91历史+本轮验收新增），API `list_sources`按`created_at`升序+`limit=100`（`backend/src/kei/modules/catalog.py:60-68`），新建来源排在第一页之外。复现：轮1、轮2同位置失败。影响：仅测试事后核对步骤（:241）失效；**核心断言全部通过**（仅1次POST、201、阻断提示、按钮禁用），服务端登记实际成功（DB存在本轮记录），前端UI经`allPages`全量分页不受影响。按"不得重置kei_curator_test"约束未清库；验收角色不改产品与测试代码。修复建议交开发者评估（如核对查询改用精确过滤或提高limit）。
  2. **DSH浏览器ZIP获取204**（环境复现，非产品缺陷）：DSH浏览器内对`GET /derived-releases/*/download`（application/zip attachment）全部返回204空体（fetch/XHR四种方式/UI点击×3一致），同页JSON API与octet-stream附件均正常200；curl/Python/Node直连8012与经Vite代理均200/19,115B含完整校验头。**F-3的IDM归因不完整**——204签名在非IDM的DSH环境同样复现，特异于DSH浏览器网络栈对zip attachment的处理（具体拦截层未定位）。前端SHA/长度/头门禁在204下正确拒绝、无部分保存，产品门禁未被削弱。
- 重试记录与最终结果（保留首次失败证据，不重复计数）：浏览器回归轮2确认lifecycle:222持续性；其余无重试。探针脚本4轮调试失败（CAS错位×1、schema字段×2、许可字段×1）均保留在测试库正常追加记录，最终成功轮另计。

## DSH 浏览器测试

- 实际使用的插件：DSH / dsh-browser-cdp（可用，runtime ego-browser，Chrome 157）。
- 实际调用的插件工具全名与调用记录位置：bcdp_navigate/bcdp_snapshot/bcdp_click/bcdp_fill/bcdp_script/bcdp_js/bcdp_screenshot/bcdp_cdp（Emulation/Network/Page.setDownloadBehavior）——全程记录在本报告证据目录及会话工具调用流。
- 浏览器版本／入口 URL／账号权限：Chrome 157（webdriver=true）；8898参照、5173正式前端（Vite代理8012）；无账号系统（本机单用户工作台）。

| 页面与场景 | 前置条件 | 实际步骤 | 预期 | 实际结果 | 截图／日志证据 |
| --- | --- | --- | --- | --- | --- |
| 首页视觉与graphite | 8898参照+5173 | 打开5173首页全页截图 | 银墨灰+玻璃材质渲染 | 一致渲染，披露"功能演示·示例数据"可见 | dsh-home-5173-full.png |
| 首页章节滚动可逆 | 桌面视口 | 滚动至exceptions→materials→顶部读aria-pressed | 选中随章节变化且正反可逆 | 内容结构↔固定版本可逆，无闪回 | EXECUTION-LOG #16 |
| 章节按钮定位 | 桌面视口 | 点击"质量定位"→等待→读状态；点击"内容结构"回读 | 平滑滚动定位+选中态同步 | y=2926选中质量定位；y=2025回到内容结构 | 同上 |
| 减少动效 | 桌面视口 | 点击#motion-toggle→读页高/章节/披露 | 布局收拢、章节保持、披露保留 | 页高7575↔5876，3处披露保留 | dsh-home-motion-reduced.png |
| Portal总览 | 真实API | 打开/portal读统计与图表 | 真实数据（400资产/118来源） | 与DB一致，"接下来处理"定位可见 | 会话快照记录 |
| 资产搜索+详情抽屉 | 探针资产 | 搜索→打开抽屉→内容/质量页签 | 隔离版本+基础检查报告呈现 | m1-basic-4报告（file.nonempty通过/text.utf8未通过）正确展示 | dsh-drawer-quality.png |
| 加工工作台血缘 | 真实加工记录 | 产物/输入/尝试页签+读取核对证据 | SHA校验+nosniff+血缘展示 | 证据JSON指针定位打开正确 | dsh-quality-workbench.png、dsh-issue-locate.png |
| 核对与发布面板 | 已发布记录 | 切换页签读发布状态/核对历史 | 冻结说明+历史记录 | "已发布固定清单，人工核对决定已冻结"+GLM历史记录 | dsh-review-publish.png |
| 派生历史清单 | 同上 | 展开读Manifest/ZIP SHA与输入绑定 | 绑定信息完整 | 全部展示 | 会话快照记录 |
| F-3 ZIP获取 | 可获取发布 | UI点击×3+fetch/xhr | 200+SHA校验保存 | **204空体（DSH环境特异）**；前端正确拒绝无部分保存 | dsh-f3-204-evidence.json |
| 390窄屏首页 | Emulation 390×844 | 同调用内设尺寸→测量→截图 | 自然展开无桌面压缩 | 自然展开 | dsh-home-390-in-call.png |
| 390窄屏表格末列 | 同上 | 读scrollW/clientW/maxScroll→横滚→读末列 | 末列可达 | 740/352/388，末列"登记 / 导入时间"可见 | dsh-portal-390-scroll.png |

- 未测页面／路径／浏览器与理由：完整键盘逐项走查（抽屉焦点与页签切换已走，全量键盘矩阵未单列）；透明度偏好开关（开关存在未逐项截图）；非Chromium真实浏览器与触摸设备（本机无）；SourceManager/ImportDialog全表单矩阵（Playwright轮1-3已覆盖其主链路）。
- 插件不可用时：不适用（插件可用）。

## 结论与交接

- 对验收条件的结论（通过／不通过／证据不足，附依据）：**业务/工程矩阵整体通过**——后端262、parser三套真实语义、发布闭环+独立探针、前端工程、隔离Chromium 20/21、DSH业务链路全部实际执行且通过；两项环境性失败已定因且不属产品缺陷（lifecycle:222数据积累分页假设、DSH zip attachment 204）。**但本轮不宣布整个M3最终验收通过**，因为：(1) 视觉子阶段candidate-02按已废弃的"一比一"基准冻结，2026-11-15方案B裁决后须按新基准重做构图并重新对照（GPT复核栏同时按用户决定暂缓）；(2) 双轴审查的Spec轴发现须开发者处置（见审查报告）；(3) GPT最终复核本报告的门禁未过。本轮交付的是"整个M3独立全量矩阵的实测记录"，最终判定待GPT复核与方案B实施收敛。
- “全量”对应的套件清单与遗漏情况：M3 Spec验收矩阵8验收面全部执行；后端完整262套件单次通过；浏览器21项全覆盖（含补测）；遗漏=真实人工语义核验与真实用户操作（明示替代方式）。
- 剩余风险／修复后需重测范围：lifecycle:222核对查询分页假设（修复后单测该项）；DSH 204需在真实用户环境（非webdriver）复验下载；发布状态读取的N×M评估放大与整包内存读（Standards/Spec审查建议，开发者评估）。
- 报告、日志和截图位置（均为 E:\Codex存储 下路径）：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m3-full/`（底账EXECUTION-LOG.md、manifest.json、backend/、documents/tables/annotations-check.log、real-delivery/、probe-real-http/、browser-*.log、dsh-*.png/json）。工作证据快照：`…\pre-run-snapshots\`（M3.2/3.3/3.4 evidence运行前SHA）。
- 下一角色与任务：GPT最终复核本报告+证据（或用户指定未参与开发者代理）；开发者按方案B实施并处置双轴审查发现；候选变更后视觉与受影响矩阵另测。不自动提交、不进入M4。
