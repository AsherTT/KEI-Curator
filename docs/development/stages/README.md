# 阶段记录

当前状态见[交接入口](../../collaboration/current-state.md)。本目录保存真实阶段记录；报告中的执行身份、版本、旧路径和哈希按当时事实理解，导航迁移不重新宣称验收通过。具体命名和历史边界见[文档约定](../../collaboration/documentation-guide.md)。

## P0.1

维护优化另见[项目架构、文档与协作优化执行包](project-hardening/spec.md)。它不覆盖本页产品阶段及独立验收状态。

- [P0.1：后端运行底座](p0-1/spec.md)
- [P0.1 交接给 GLM](p0-1/handoff.md)
- [P0.1 开发者自检](p0-1/self-check.md)
- [GPT 对 GLM 报告的独立复核](p0-1/codex-report-audit.md)
- [P0.1 双轴代码审查报告（GLM）](p0-1/glm-code-review.md)

## M1

- [M1：本地数据资产闭环](m1/spec.md)
- [M1 验收归档](m1/handoff.md)
- [M1 开发者自检](m1/self-check.md)
- [GPT 对 Deepseek M1 增量报告的独立复核](m1/codex-deepseek-audit.md)
- [M1：GPT 独立复核与修复](m1/codex-report-audit.md)
- [GPT 对 candidate-04 复测报告的复核](m1/codex-retest-04-audit.md)
- [M1 最终技术复核与验收](m1/codex-retest-05-audit.md)
- [M1 修复增量双轴代码审查报告（Deepseek）](m1/deepseek-incremental-code-review.md)
- [M1 修复增量测试报告（Deepseek）](m1/deepseek-incremental-test-report.md)
- [M1 候选 04 复测双轴代码审查报告（Deepseek）](m1/deepseek-retest-04-code-review.md)
- [M1 候选 04 复测报告（Deepseek）](m1/deepseek-retest-04-test-report.md)
- [M1 候选 05 复测双轴代码审查报告（Deepseek）](m1/deepseek-retest-05-code-review.md)
- [M1 候选 05 复测报告（Deepseek）](m1/deepseek-retest-05-test-report.md)
- [M1 双轴代码审查报告（GLM）](m1/glm-code-review.md)
- [M1 GLM 全量测试报告](m1/glm-test-report.md)
- [M1 等待验收期间的规划补充](m1/planning-update.md)

## M2

- [M2：前端工作台与基本访问](m2/spec.md)
- [M2 独立验收交接](m2/handoff.md)
- [M2：GPT 对 Deepseek 验收的技术复核](m2/codex-deepseek-audit.md)
- [M2最终技术复核：candidate-03通过](m2/codex-final-audit.md)
- [M2 candidate-02：GPT增量技术复核与500修复](m2/codex-incremental-02-audit.md)
- [M2 双轴代码审查报告（Deepseek）](m2/deepseek-code-review.md)
- [M2 candidate-03 增量双轴代码审查（Deepseek）](m2/deepseek-incremental-03-code-review.md)
- [M2 candidate-03 局部独立复验报告（Deepseek）](m2/deepseek-incremental-03-test-report.md)
- [M2 candidate-02 增量双轴代码审查（Deepseek）](m2/deepseek-incremental-code-review.md)
- [M2 candidate-02 增量独立测试报告（Deepseek）](m2/deepseek-incremental-test-report.md)
- [M2 独立测试报告（Deepseek）](m2/deepseek-test-report.md)
- [M2 candidate-02 增量验收交接](m2/incremental-handoff-02.md)
- [M2 candidate-03：500响应的局部独立复验](m2/incremental-handoff-03.md)

## M3

当前主分支的修复增量已通过GLM独立复测及[GPT报告复核](m3/codex-incremental-01-audit.md)；用户已接受仅本次ZIP条目的替代验证，[M3正式收口](m3/codex-final-audit.md)，代码未提交；M4范围与原型准备已启动。实验demo分支单独推进。

- [GLM全量实测原报告](m3/glm-full-acceptance-test-report.md)
- [GLM双轴原报告](m3/glm-full-acceptance-code-review.md)
- [GLM修复增量独立复测](m3/glm-incremental-01-test-report.md)
- [GPT对修复增量的报告复核](m3/codex-incremental-01-audit.md)
- [M3最终技术复核与验收](m3/codex-final-audit.md)
- [提交资格与逻辑拆分准备](m3/commit-readiness.md)

- [M3：多模态加工与质量发布](m3/spec.md)

## M3.1

- [加工任务、派生产物与血缘基础](m3-1/spec.md)
- [开发者自检](m3-1/self-check.md)
- [交GLM测试](m3-1/handoff.md)
- [独立测试原报告（沿用GLM署名）](m3-1/glm-test-report.md)
- [GPT最终报告复核](m3-1/codex-final-audit.md)

## M3.2

- [PDF结构提取与按需OCR](m3-2/spec.md)
- [开发者自检](m3-2/self-check.md)
- [独立测试交接](m3-2/handoff.md)
- [GLM 独立测试报告](m3-2/glm-test-report.md)
- [GPT最终报告复核](m3-2/codex-final-audit.md)

## M3.3

- [XLSX单元格语义保全](m3-3/spec.md)
- [开发者自检](m3-3/self-check.md)
- [独立测试交接](m3-3/handoff.md)
- [独立测试原报告（保留GLM署名）](m3-3/glm-test-report.md)
- [GPT最终报告复核](m3-3/codex-final-audit.md)


## M3.4

- [矩形检测标注包与图片检查](m3-4/spec.md)
- [开发者自检](m3-4/self-check.md)
- [独立测试交接](m3-4/handoff.md)
- [独立测试原报告（保留GLM署名）](m3-4/glm-test-report.md)
- [GPT最终报告复核](m3-4/codex-final-audit.md)

## M3.5

开发自检、GLM全量矩阵及增量复测已经执行，GPT已复核报告和证据；M3已按用户单项替代验收决定收口，见上方最终验收入口。代码未提交，M4开始范围与原型准备。

- [人工核对与固定派生交付](m3-5/spec.md)
- [开发者自检](m3-5/self-check.md)
- [M3.5及M3完整闭环独立验收交接](m3-5/handoff.md)

## M3-UI

历史工作区重构已完成其范围的开发自检，但用户随后否决视觉相似度；其冻结候选不改写，也不能证明满足最新[M3视觉还原](m3-visual-fidelity/spec.md)。下面历史M3-UI报告不覆盖后续修订。

- [工作区重构Spec](m3-workspace-ui/spec.md)
- [工作区重构开发自检](m3-workspace-ui/self-check.md)
- [前轮完整候选与独立验收交接](m3-workspace-ui/handoff.md)

- [M3-UI：首页与 Portal 正式迁移](m3-ui/spec.md)
- [M3-UI 独立验收交接](m3-ui/handoff.md)
- [M3-UI 开发者自检](m3-ui/self-check.md)
- [M3-UI candidate-02：GPT最终报告复核](m3-ui/codex-final-audit.md)
- [M3-UI：GPT对Deepseek报告的技术复核](m3-ui/codex-review.md)
- [M3-UI 双轴代码审查（Deepseek）](m3-ui/deepseek-code-review.md)
- [M3-UI candidate-02：增量双轴代码审查](m3-ui/deepseek-incremental-02-code-review.md)
- [M3-UI candidate-02：增量独立测试报告](m3-ui/deepseek-incremental-02-test-report.md)
- [M3-UI 独立测试报告（Deepseek）](m3-ui/deepseek-test-report.md)
- [M3-UI candidate-02：GPT复核修复交接](m3-ui/incremental-handoff-02.md)

## M3视觉还原

最新用户要求：一比一复刻8898 Home/Portal，固定银墨灰`graphite`，生产首页也纳入。candidate-01已由GPT复核并修复为candidate-02；**GLM已对candidate-02完成独立复测，GPT逐项裁定及M3最终验收已完成**，+10px横滚功能例外及DSH单项替代边界见[M3最终报告](m3/codex-final-audit.md)。用户说明DS执行，原GLM署名保留。

- [首页与Portal银墨灰视觉还原Spec](m3-visual-fidelity/spec.md)

- [视觉还原开发自检](m3-visual-fidelity/self-check.md)
- [视觉还原交接与待验对象](m3-visual-fidelity/handoff.md)
- [视觉还原GLM独立测试报告](m3-visual-fidelity/glm-test-report.md)
- [candidate-02增量交接](m3-visual-fidelity/handoff-02.md)
- [GPT对独立报告的技术复核](m3-visual-fidelity/codex-report-audit.md)
- [candidate-02 GLM独立复测报告](m3-visual-fidelity/glm-incremental-02-test-report.md)

## M3大阶段独立验收（2026-11-15）

**GLM已完成整个M3独立全量验收矩阵实测**：candidate-02逐文件1022/1022核对、后端四类检查于第二PG隔离实例（262 pytest通过）、PDF/OCR、XLSX、COCO/YOLO真实语义、四parser发布闭环（7场景/133步）+独立探针（真实8012，9断言）、前端工程（lint/15单元/构建）、隔离Chromium浏览器回归（20/21+1项数据积累限制非产品缺陷）、DSH链路（含F-3的204在非IDM环境复现的新发现）。Standards/Spec双轴审查完成（10+10发现，0硬违规）。**视觉基准变更（方案B）与双轴发现待开发者处置，GPT最终复核后M3门禁另行判定，不启动M4。**

- [M3独立全量测试报告（GLM）](m3/glm-full-acceptance-test-report.md)
- [M3双轴代码审查报告（GLM）](m3/glm-full-acceptance-code-review.md)
- [M3全量报告复核与修复裁定（GPT）](m3/codex-full-acceptance-audit.md)
- [M3全量复核修复交接（GPT，candidate-01）](m3/incremental-handoff-01.md)
- [M3修复增量独立复测报告（GLM，2026-11-15：通过；DSH ZIP仍blocked）](m3/glm-incremental-01-test-report.md)
- 证据：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m3-full/`（底账EXECUTION-LOG.md）与`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m3-incremental/`

## M4

原型已批准。M4.1 与 M4.2a–M4.2c 已验收。周期调度的固定候选与独立验收见本页 M4.3。

- [持续取数与来源订阅Spec](m4/spec.md)
- [订阅/获取交互原型](../../../design-demos/m4-subscriptions/README.md)
- [M4.0原型开发自检](m4/prototype-self-check.md)

## M4.1

- [订阅与检查任务基础Spec](m4-1/spec.md)
- [开发自检与证据边界](m4-1/self-check.md)
- [GLM独立测试交接](m4-1/handoff.md)
- [GLM独立测试报告（2026-11-16：通过）](m4-1/glm-test-report.md)
- [GPT最终技术复核（2026-11-16：通过，保留证据边界）](m4-1/codex-final-audit.md)
- GLM证据：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m41/`

## M4.2a

M4.2a 官方来源接入：candidate-02 的"残余风险"定性被代理复核驳回后，已修复 `_check_view` 观测快照缺陷并冻结 candidate-03；**candidate-03已于2026-11-17通过GLM独立增量复测**（裁定缺陷场景全部消除：读200/invalid无泄漏、recover提交interrupted、原JSON保留；388后端+31官方用例+契约逐字节一致+三轮零漂移）。M4.2a整体通过与进入M4.2b待GPT/复核方核对GLM报告后判定。**该核对已于2026-11-17完成**：代理复核逐项核验证据（30项清单全一致、388项JUnit、三轮零漂移）并另写独立探针（4种与开发/GLM均不同的损坏形态，修复前4/4失败、修复后4/4通过），结论为**M4.2a 通过，允许进入 M4.2b**，见[最终复核](m4-2a/deepseek-final-audit-03.md)。

- [官方来源固定快照与获取Spec](m4-2a/spec.md)
- [代理复核裁定与剥离提交记录](m4-2a/lead-proxy-review-and-strip.md)
- [观测快照恢复修复的开发自检（candidate-03）](m4-2a/deepseek-incremental-03-self-check.md)
- [GLM candidate-03 独立增量复测报告（2026-11-17：通过）](m4-2a/glm-test-report.md)
- [GLM 报告的最终技术复核（2026-11-17：通过，准予进入 M4.2b）](m4-2a/deepseek-final-audit-03.md)
- [GLM独立增量复测报告（candidate-03：通过）](m4-2a/glm-test-report.md)
- GLM证据：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m42a-03/`（30条证据成员，含清单自身共31文件）
- 候选：`E:/Codex存储/KEICurator-audits/M4.2a/candidate-03`（manifest `cc5463ff…`）

## M4.2b

2026-11-19：candidate-04 的 GLM 独立实测与 GPT 报告复核均已通过。早期 DeepSeek 复测、看门狗修复与各候选的原始记录见下列证据。

- [GPT对DS candidate-03报告的技术复核与门禁裁定](m4-2b/codex-report-audit-03.md)
- [DS candidate-03复测报告（原独立性/覆盖声明见GPT裁定）](m4-2b/deepseek-incremental-03-test-report.md)
- [DS 对GPT复核裁定的逐项核验与自我更正（2026-11-17：3处更正成立）](m4-2b/deepseek-self-correction-03.md)
- [GPT对DS自我更正的补充核验（4项通过，无新增代码缺陷）](m4-2b/codex-supplement-review-03.md)
- [A线只读前置核验交接（不是独立验收；入口摘要见下项更正）](m4-2b/a-line-verification-2026-11-17.md)
- [GPT对A线交接的复核及摘要/执行范围更正](m4-2b/codex-a-line-review-2026-11-17.md)
- [DS 新交接（前置核验，独立验收未执行）](m4-2b/m42b-handoff-to-gpt-2026-11-17.md)
- [DS 新交接核验与既有问题更正声明](m4-2b/m42b-handoff-verification-2026-11-17.md)
- [GPT 新交接复核与 runner 摘要、替代授权说明更正](m4-2b/codex-handoff-review-2026-11-17.md)
- [candidate-03固定验收交接](m4-2b/incremental-handoff-03.md)
- [DS四轮实际执行报告（原独立性与范围声明见下项裁定）](m4-2b/deepseek-four-round-acceptance-2026-11-18.md)
- [M4.2b candidate-04 四轮执行报告（DS，用户授权；看门狗修复验证，481 全通过）](m4-2b/deepseek-candidate-04-acceptance-2026-11-18.md)
- [四轮报告复核、实际模型与看门狗缺陷处理](m4-2b/codex-four-round-review-2026-11-18.md)
- [candidate-04开发自检](m4-2b/self-check-04.md)
- [candidate-04修复增量交接](m4-2b/incremental-handoff-04.md)
- [candidate-04测试报告技术复核（实测采纳，角色与范围限定保留）](m4-2b/codex-candidate-04-review-2026-11-18.md)
- [candidate-04 增量独立执行报告（DS；技术通过，但 DS 为本步原开发者，独立验收栏仍 not run）](m4-2b/deepseek-candidate-04-independent-test-2026-11-18.md)
- [M4.2b交接单核验结论（DS，只读；含不能独立验收的判定依据）](m4-2b/m42b-handoff-verification-2026-11-17.md)
- [M4.2b交接给GPT（核验完成、独立验收待GLM）](m4-2b/m42b-handoff-to-gpt-2026-11-17.md)
- [candidate-03修复开发自检](m4-2b/self-check-03.md)
- [当前Spec](m4-2b/spec.md)
- [candidate-02 GPT接回核验与5项缺陷（历史）](m4-2b/codex-resume-audit.md)
- [DS开发方对自测报告的修复（历史）](m4-2b/deepseek-developer-review-and-fix.md)
- [DS candidate-01同模型自测（历史）](m4-2b/deepseek-self-test-report.md)
- [初轮开发自检（历史）](m4-2b/self-check.md)
- 固定对象：E:/Codex存储/KEICurator-audits/M4.2b/candidate-03（1082源、179实现、源清单4388c54a…）；candidate-01/02保留。
- DS新复测证据：deepseek-test-evidence-03-20261117T100643Z（938成员，清单78d7e22f…）；旧自测证据deepseek-evidence-20261117T073556Z（969成员，清单798d8c4f…）保留。

- [M4.2b candidate-04 GLM 独立测试报告（2026-11-18：HTTP59/全量481/真实3样本/迁移/前端全过，零漂移）](m4-2b/glm-incremental-04-test-report.md)
- [M4.2b candidate-04 GPT 最终复核（accepted）](m4-2b/codex-final-audit-04.md)

## M4.2c

Roboflow 固定版本发现、COCO/YOLO 获取与 M3 桥接已通过 candidate-02 独立验收及 GPT 复核。

- [固定版本获取 Spec](m4-2c/spec.md)
- [开工与真实导出证据](m4-2c/preparation.md)
- [candidate-01 开发自检与 GLM 交接](m4-2c/handoff.md)
- [candidate-01 GLM 实跑原报告](m4-2c/glm-test-report-01.md)
- [candidate-01 GPT 复核与失败裁定](m4-2c/codex-review-01.md)
- [candidate-02 修复与独立复验交接](m4-2c/incremental-handoff-02.md)
- [candidate-02 DeepSeek 独立复验原报告](m4-2c/deepseek-candidate-02-independent-test-2026-11-21.md)
- [candidate-02 DeepSeek 实测技术复核](m4-2c/codex-review-candidate-02-deepseek.md)
- [candidate-02 GLM 复验及 GPT 最终复核](m4-2c/codex-final-audit-02.md)
- [官方方案与当前实现缺口研究](../../research/roboflow-connector-readiness-2026-11-17.md)
- [candidate-01 GLM 独立测试报告（2026-11-20：targeted84/migration/frontend/real3包通过；full 3轮各564/565+同族时序flaky单列）](m4-2c/glm-test-report-01.md)
- [candidate-02 GLM 独立复验（2026-11-22：HF模块72/72含六项新回归、全量571全过、flaky消除；增量仅HF两文件）](m4-2c/glm-recheck-candidate-02-01.md)

## M4.3

- [周期检查、限流与恢复 Spec](m4-3/spec.md)
- [candidate-01 开发自检与 GLM 独立验收交接](m4-3/handoff.md)
- [candidate-01 DeepSeek 实测原报告](m4-3/deepseek-acceptance-2026-11-23.md)
- [candidate-01 GPT 技术复核与独立验收状态](m4-3/codex-review-01.md)
- [candidate-01 DS 对复核的核对与更正（接受全部裁定：撤回 M4.3 替代授权主张、修正过期摘要、确认迁移清空 run ID）](m4-3/deepseek-review-response-2026-11-23.md)
- [candidate-01 更正复核与独立验收执行顺序](m4-3/codex-review-response-verification.md)
- [candidate-01 按规定顺序的复验（迁移/前端/定向 105/全量 579 通过、零漂移；daemon 待 09:00 后；smart 停库超时已定位为执行器时序）](m4-3/deepseek-ordered-recheck-2026-11-24.md)
- [candidate-01 有序复验核对、停库修复与真实 daemon 补证](m4-3/codex-ordered-recheck-2026-11-24.md)
- [candidate-01 DS 五步有序复验（含真实 daemon：两 run 均 SUCCESS、run ID 只读留存、停库 31.3 秒正常；105+579 通过、零漂移）](m4-3/deepseek-ordered-recheck-02-2026-11-24.md)
- [candidate-01 DS 最终独立核验（清单逐成员复算 18/18+171/171、八项必测齐备、GPT 复核 50/50；并纠正停库等待构成：等的是已进行中的定时检查点而非残留连接）](m4-3/deepseek-final-verification-2026-11-24.md)
- [candidate-01 正式验收与 GPT 最终复核](m4-3/codex-final-review-2026-11-24.md)

## M4.4

- [M4 最终复核与人审](m4-4/m4-final-review-2026-11-27.md)
- [M4 大阶段人工审核材料](m4-4/m4-human-review-2026-11-27.md)
- [candidate-03 两项 Roboflow 修复与增量验收](m4-4/codex-candidate-03-2026-11-27.md)
- [来源订阅与获取工作台 Spec](m4-4/spec.md)
- [candidate-02 GLM 独立验收待测报告](m4-4/glm-test-report-candidate-02-2026-11-25.md)
- [candidate-02 DeepSeek 待测计划执行原报告](m4-4/deepseek-execution-of-glm-plan-2026-11-25.md)
- [candidate-02 DeepSeek 第二轮待测计划执行原报告](m4-4/deepseek-execution-02-glm-plan-2026-11-25.md)
- [candidate-02 DeepSeek 第三轮待测计划原报告](m4-4/deepseek-execution-03-glm-plan-2026-11-25.md)
- [candidate-02 DeepSeek 真实 HF 与 Roboflow 实测原报告](m4-4/deepseek-real-upstreams-2026-11-26.md)
- [candidate-02 DeepSeek 全量矩阵原报告](m4-4/deepseek-full-matrix-2026-11-26.md)
- [candidate-02 DeepSeek 官方源真实 Dagster 轮与 Standards 覆盖度更正](m4-4/deepseek-official-daemon-2026-11-26.md)
- [candidate-02 DS 真正深读 27/29 文件并完成测试会话交接（request_id context-handoff-8018316e…，含授权边界与五类错误自我记录）](m4-4/deepseek-final-handoff-2026-11-26.md)
- [交接落地：从「缺工具」到 phase=launched（排除 Codex、摸清 DSH 会话格式、自建接续会话 a15420fb、verify passed）](m4-4/deepseek-handoff-completed-2026-11-26.md)
- [candidate-02 官方源调度复核与隔离入口实测](m4-4/codex-review-official-daemon-2026-11-26.md)
- [candidate-02 全量矩阵复核与交付补测](m4-4/codex-review-full-matrix-2026-11-26.md)
- [candidate-02 真实上游实测复核与新版测试入口](m4-4/codex-review-real-upstreams-2026-11-26.md)
- [candidate-02 第三轮待测计划复核与窄屏回归](m4-4/codex-review-glm-plan-execution-03-2026-11-26.md)
- [candidate-02 第二轮待测计划执行复核与桌面回归](m4-4/codex-review-glm-plan-execution-02-2026-11-25.md)
- [candidate-02 执行复核、契约补验与 DSH 启动入口](m4-4/codex-review-glm-plan-execution-2026-11-25.md)
- [candidate-01 开发自检与独立验收交接](m4-4/handoff.md)
- [candidate-01 DeepSeek 实测原报告](m4-4/deepseek-acceptance-2026-11-24.md)
- [candidate-01 复核、焦点修复与 candidate-02 交接](m4-4/codex-recheck-candidate-02-2026-11-24.md)
- [candidate-02 DeepSeek 窄屏实测及补充流程原报告](m4-4/deepseek-acceptance-candidate-02-2026-11-24.md)
- [candidate-02 DeepSeek 补验原报告](m4-4/deepseek-supplementary-candidate-02-2026-11-24.md)
- [candidate-02 DeepSeek 落盘实测与双轴定位原报告](m4-4/deepseek-supplementary-02-candidate-02-2026-11-25.md)
- [candidate-02 DeepSeek 第三次补验原报告](m4-4/deepseek-supplementary-03-candidate-02-2026-11-25.md)
- [candidate-02 DeepSeek 第四次补验原报告](m4-4/deepseek-supplementary-04-candidate-02-2026-11-25.md)
- [candidate-02 DeepSeek 第五次补验原报告](m4-4/deepseek-supplementary-05-candidate-02-2026-11-25.md)
- [candidate-02 DeepSeek 第六轮分析原报告](m4-4/deepseek-analysis-06-candidate-02-2026-11-25.md)
- [candidate-02 DeepSeek 第七轮补丁回放原报告](m4-4/deepseek-recheck-07-candidate-02-2026-11-25.md)
- [candidate-02 DeepSeek 第八轮退出码复验原报告](m4-4/deepseek-recheck-08-candidate-02-2026-11-25.md)
- [candidate-02 DS 独立执行并验证基线迁移演练（主工作区 state/HEAD/暂存区前后字节未变；迁移只改 head 与 revision，不触碰历史验收）](m4-4/deepseek-recheck-09-candidate-02-2026-11-25.md)
- [candidate-02 第八轮复验复核与 Git 基线迁移演练](m4-4/codex-recheck-08-review-candidate-02-2026-11-25.md)
- [candidate-02 第七轮复验复核与分批提交验证](m4-4/codex-recheck-07-review-candidate-02-2026-11-25.md)
- [candidate-02 第六轮分析复核与提交评估](m4-4/codex-analysis-06-review-candidate-02-2026-11-25.md)
- [candidate-02 第五次补验复核与真实 Roboflow 开发实测](m4-4/codex-supplementary-05-review-candidate-02-2026-11-25.md)
- [candidate-02 第四次补验复核与真实 Hugging Face 开发实测](m4-4/codex-supplementary-04-review-candidate-02-2026-11-25.md)
- [candidate-02 第三次补验复核与待验收项](m4-4/codex-supplementary-03-review-candidate-02-2026-11-25.md)
- [candidate-02 第二次补验复核与独立验收入口](m4-4/codex-supplementary-02-review-candidate-02-2026-11-25.md)
- [candidate-02 补验复核与完整 M4 实现差异](m4-4/codex-supplementary-review-candidate-02-2026-11-25.md)
- [candidate-02 技术复核与旧版交付补验入口](m4-4/codex-review-candidate-02-2026-11-24.md)
- [candidate-01 五步复验技术复核与停库时间线](m4-3/codex-ordered-recheck-02-2026-11-24.md)

## M5

- [整阶段验收 Spec](m5/spec.md)
- [独立全量测试和双轴审查交接](m5/handoff.md)
- [DeepSeek 整阶段独立验收](m5/deepseek-test-report-m5-candidate-01.md)
- [DeepSeek 双轴代码审查](m5/deepseek-code-review-m5-candidate-01.md)
- [候选 01 技术复核](m5/codex-review-candidate-01-2026-11-28.md)
- [候选 02 增量复验交接](m5/incremental-handoff-02.md)
- [候选 02 DeepSeek 增量复验](m5/deepseek-incremental-test-report-m5-candidate-02.md)
- [候选 02 DeepSeek 增量双轴审查](m5/deepseek-incremental-code-review-m5-candidate-02.md)
- [候选 02 技术复核](m5/codex-review-candidate-02-2026-11-29.md)
- [M5 人工审核材料](m5/m5-human-review-2026-11-29.md)

## M5.1

- [文档检索与固定引用](m5-1/spec.md)
- [开发与验收交接](m5-1/handoff.md)
- [DeepSeek 独立测试报告](m5-1/deepseek-test-report-m51-candidate-01.md)
- [候选 01 复核](m5-1/codex-review-candidate-01-2026-11-27.md)
- [候选 02 增量复验交接](m5-1/incremental-handoff-02.md)
- [候选 02 DeepSeek 正式复验](m5-1/deepseek-incremental-test-report-m51-candidate-02.md)
- [候选 02 技术复核](m5-1/codex-review-candidate-02-2026-11-27.md)

## M5.2

- [结构化表格查询 Spec](m5-2/spec.md)
- [开发自检与独立复验交接](m5-2/handoff.md)
- [DeepSeek 独立测试报告](m5-2/deepseek-test-report-m52-candidate-01.md)
- [候选 01 技术复核](m5-2/codex-review-candidate-01-2026-11-28.md)
- [候选 02 增量复验](m5-2/incremental-handoff-02.md)
- [候选 02 DeepSeek 增量复验](m5-2/deepseek-incremental-test-report-m52-candidate-02.md)
- [候选 02 技术复核](m5-2/codex-review-candidate-02-2026-11-28.md)

## M5.3

- [图片与标注集筛选交付 Spec](m5-3/spec.md)
- [开发自检与独立验收交接](m5-3/handoff.md)
- [DeepSeek 独立测试报告](m5-3/deepseek-test-report-m53-candidate-01.md)
- [M5.3 技术复核](m5-3/codex-review-candidate-01-2026-11-28.md)

## M6

M6 正式开发前先完成[运营体验优化](operations-ux/spec.md)。[第一批候选与独立验收入口](operations-ux/handoff-01.md)

[第一批 GLM 独立报告](operations-ux/m-ux-1-glm-test-report.md) · [第一批 GPT 复核及独立目视待项](operations-ux/codex-review-01.md)

[GLM 目视补验](operations-ux/glm-visual-supplement-01.md) · [第一批最终技术复核](operations-ux/codex-visual-review-01.md)

[第二批检索与续办范围](operations-ux/m-ux-2-spec.md) · [第二批候选与独立验收](operations-ux/m-ux-2-handoff-01.md)

[第二批 GLM 独立报告](operations-ux/m-ux-2-glm-test-report.md) · [第二批首次技术复核](operations-ux/m-ux-2-codex-review-01.md)

[第二批补验原文](operations-ux/m-ux-2-glm-supplement-01.md) · [实际执行身份校对](../../../.tmp/ops-ux-02/supplement-01/returned-report-audit.json)

[第二批最终技术复核](operations-ux/m-ux-2-final-review.md)

[第三批并排核对 Spec](operations-ux/m-ux-3-spec.md) · [第三批候选与独立验收](operations-ux/m-ux-3-handoff-01.md)

[第三批 DeepSeek 部分实测原文](operations-ux/m-ux-3-glm-test-report.md) · [第三批首轮技术复核与待补项](operations-ux/m-ux-3-codex-review-01.md)

[第三批 DeepSeek 增量报告](operations-ux/m-ux-3-deepseek-incremental-test-report.md) · [完整矩阵补充原文](operations-ux/m-ux-3-deepseek-incremental-test-report-02.md) · [第三批最终技术复核](operations-ux/m-ux-3-final-review.md)

- [Curator 对话取数、原型与底座验证](m6/spec.md)
- [M6.1 多轮对话与已有数据检索](m6/m6-1-spec.md) · [候选、开发自检与独立验收](m6/m6-1-handoff.md) · [实现清单](m6/m6-1-implementation-01.json)
- [M6.1 DeepSeek 首份独立报告](m6/m6-1-independent-test-report.md) · [首份报告技术复核与补验范围](m6/m6-1-codex-review-01.md)
- [M6.1 DeepSeek 独立补验](m6/m6-1-deepseek-supplement-01.md) · [最终技术复核](m6/m6-1-final-review.md)
- [M6.2 缺口调查、来源准入与受控获取 Spec](m6/m6-2-spec.md)
- [M6.2 candidate-01 交接](m6/m6-2-handoff.md) · [DeepSeek 首轮独立报告](m6/m6-2-independent-test-report.md)
- [M6.2 candidate-02 交接](m6/m6-2-handoff-02.md) · [DeepSeek 二轮增量报告](m6/m6-2-independent-test-report-02.md)
- [M6.2 candidate-03 交接](m6/m6-2-handoff-03.md) · [DeepSeek 三轮竞态复验](m6/m6-2-independent-test-report-03.md)
- [M6.2 candidate-04 交接](m6/m6-2-handoff-04.md) · [DeepSeek 四轮反向时序复验](m6/m6-2-independent-test-report-04.md)
- [M6.2 candidate-05 交接](m6/m6-2-handoff-05.md) · [DeepSeek 五轮 bcdp 插件复验](m6/m6-2-independent-test-report-05.md) · [M6.2 最终技术复核与收口](m6/m6-2-final-review.md)
- [M6 大阶段 candidate-01 交接](m6/m6-major-handoff.md) · [DeepSeek 全量验收报告](m6/m6-major-acceptance-report.md) · [Standards/Spec 双轴代码审查](m6/m6-dual-axis-code-review.md)
- [M6 大阶段 candidate-02 交接（SPX-1/SPX-2/S-1）](m6/m6-major-handoff-02.md) · [DeepSeek 增量复验报告 02](m6/m6-major-acceptance-report-02.md)
- [M6 大阶段 candidate-03 交接（锚点与取消竞态）](m6/m6-major-handoff-03.md) · [DeepSeek 增量复验报告 03](m6/m6-major-acceptance-report-03.md)
- [M6 大阶段 candidate-04 交接（同摘要追问锚点）](m6/m6-major-handoff-04.md) · [DeepSeek 增量复验报告 04](m6/m6-major-acceptance-report-04.md)
- [M6 大阶段人工审查材料（待用户签收与提交授权）](m6/m6-human-review.md)

## 项目维护 H1（2026-11-17）

- [H1 文档事实、入口与导航：开发者自检](project-hardening/h1-self-check.md)
- [H1 固定范围与 GLM 交接（awaiting_glm）](project-hardening/h1-handoff.md)
- [H1 迁移及问题裁定清单](project-hardening/h1-migration-map.md)
- [H1 文件范围与前后哈希](project-hardening/h1-scope.json)
- [H1 前置核验报告裁定与文书修正](project-hardening/h1-codex-review-01.md)

本项不改变产品验收状态，不表示已进入 H2。

## 项目维护 H2（2026-11-17）

H1 已按[本次用户指定替代验收](project-hardening/h1-user-acceptance.md)收口；原前置核验报告、GLM 未执行事实和旧候选保留。H2 实现状态与上下文检查，沿用小阶段独立验收规则。

- [H2 开发者自检](project-hardening/h2-self-check.md)
- [H2 独立验收固定交接](project-hardening/h2-handoff.md)
- [H2 candidate-02 实现清单](project-hardening/h2-implementation-02.json)
- [H2 完整范围与前后摘要](project-hardening/h2-scope.json)
- [H2 交接单前置核验（不是独立验收）](project-hardening/h2-handoff-verification-2026-11-17.md)
- [GPT 核验复核与当前 GLM 补充交接](project-hardening/h2-codex-review-01.md)
- [H2 文档差异与当前范围补充清单](project-hardening/h2-scope-supplement-01.json)
- [H2 DeepSeek 实测报告（原总体通过声明见下项裁定）](project-hardening/h2-glm-test-report.md)
- [GPT 对 DeepSeek 报告的复核与剩余补验事项](project-hardening/h2-codex-review-02.md)
- [H2 独立验收补充报告（原署名 DeepSeek；实际 GLM 及宿主边界见最终复核）](project-hardening/h2-glm-supplement-01.md)
- [H2 最终技术复核：原生记录更正为 GLM，Codex 实机证据与 DSH 边界](project-hardening/h2-codex-review-03.md)
- [状态操作、证据格式与恢复](../../collaboration/state-workflow.md)

## 项目维护 H3（2026-11-18）

PDF/XLSX 运行身份修复在 E 盘隔离副本中实施，保留 M4.2b 冻结候选及独立验收门禁。

- [H3 固定对象与独立验收交接](project-hardening/h3-handoff.md)
- [H3 开发自检、真实样本与回归记录](project-hardening/h3-self-check.md)
- [H3 GLM 独立测试报告（2026-11-18：通过，1项环境skip）](project-hardening/h3-glm-test-report.md)
- [H3 candidate-03 当前实现范围（含隔离 HF 回归修复）](project-hardening/h3-implementation-03.json)
- H3 GLM证据：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/h3/`（19文件含清单）
- [H3 candidate-02 实现范围（历史，缺 HF 回归修复）](project-hardening/h3-implementation-02.json)
- [H3 candidate-01 实现范围（历史，缺旧进程身份拒绝）](project-hardening/h3-implementation-01.json)


## 项目维护 H4（2026-11-18）

- [H3 GLM报告技术复核与采纳](project-hardening/h3-codex-review-01.md)
- [H4 测试入口保护：开发自检](project-hardening/h4-self-check.md)
- [H4 candidate-01 固定交接（历史，含原验收矩阵）](project-hardening/h4-handoff.md)
- [H4 实现范围与摘要](project-hardening/h4-implementation-01.json)
- [H4 独立验收测试报告（GLM，2026-11-18：矩阵1/2/3/5/6通过；Edge 1失败单列IDM相关性，Chromium诊断21/21）](project-hardening/h4-glm-test-report.md)
- H4 GLM证据：`E:/Codex存储/KEICurator/.tmp/project-hardening-h4/glm-evidence/` 与同目录 `evidence/glm-guard-001`、`evidence/glm-preflight-001`、`evidence/browser-glm-003`、`evidence/browser-glm-005`

- [H4 GLM独立测试原报告](project-hardening/h4-glm-test-report.md)
- [H4 GPT报告复核：采纳有效覆盖，保留补验门禁](project-hardening/h4-codex-review-01.md)
- [H4 正式入口、指定插件与视觉增量补验](project-hardening/h4-incremental-handoff-01.md)
- [H4 增量补验报告（DS：正式入口 497 通过；浏览器下载 204 未解决）](project-hardening/h4-glm-supplement-01.md)
- [H4 candidate-02 复验报告（DS：入口守卫通过；UI tab 缺陷阻塞核对发布）](project-hardening/h4-glm-supplement-02.md)
- [H4 增量补验复核（55432 迁移已提交，Edge 追踪证实 IDM 拦截）](project-hardening/h4-codex-review-02.md)
- [H4 candidate-02 入口修复、自检与独立复验交接](project-hardening/h4-incremental-handoff-02.md)
- [H4 candidate-02 DeepSeek 独立测试报告及 COCO API 补测](project-hardening/h4-candidate-02-independent-test-2026-11-18.md)
- [H4 candidate-02 实现范围与摘要](project-hardening/h4-implementation-02.json)
- [H4 candidate-02 GPT 复核及浏览器待项](project-hardening/h4-codex-review-03.md)
- [H4 candidate-03 开发自检与独立复验交接](project-hardening/h4-incremental-handoff-03.md)
- [H4 candidate-03 实现范围与摘要](project-hardening/h4-implementation-03.json)
- [H4 candidate-03 GLM 独立测试原报告](project-hardening/h4-candidate-03-independent-test-2026-11-19.md)
- [H4 candidate-03 GPT 复核与 COCO 同资产补验](project-hardening/h4-codex-review-04.md)
- [H4 candidate-03 DeepSeek 补验原报告](project-hardening/h4-candidate-03-supplement-2026-11-19.md)
- [H4 candidate-03 补验复核与剩余两项](project-hardening/h4-codex-review-05.md)
- [H4 candidate-03 剩余两项补验报告（GLM，2026-11-19：窄屏检查面板反馈与 bcdp_download 原生下载 v1 均通过）](project-hardening/h4-glm-supplement-recheck-01.md)
- [H4 candidate-03 另一场 GLM 指定补验原报告](project-hardening/h4-c03-glm-supplement-review-05-2026-11-19.md)
- [H4 candidate-03 最终复核（accepted）](project-hardening/h4-codex-review-06.md)

## 项目维护 H5

- [H5 发布历史与发布事务量测及独立复验交接](project-hardening/h5-measurement.md)
- [H5 measurement-02 量测复跑、暂存清理与独立复验](project-hardening/h5-measurement-02.md)
- [H5 measurement-02 GLM 独立复验原报告](project-hardening/h5-measurement-02-glm-recheck-2026-11-20.md)
- [H5 measurement-02 GPT 最终复核与三轮量测](project-hardening/h5-codex-final-review-02.md)

## 项目维护 H6

- [H6 存储恢复演练与独立复验](project-hardening/h6-storage-restore-handoff.md)
- [H6 存储恢复演练 DeepSeek 独立实测报告（2026-11-20：两轮 exit 0、CAS 6/6、四态下载、public 16 表零漂移）](project-hardening/h6-storage-restore-deepseek-test-2026-11-20.md)
- [H6 DeepSeek 报告复核、迁移版本恢复与新候选交接](project-hardening/h6-storage-restore-handoff-02.md)
- [H6 storage-restore-02 GLM 独立复验原报告](project-hardening/h6-storage-restore-02-glm-recheck-2026-11-21.md)
- [H6 GLM 报告复核、命令行修复与新候选交接](project-hardening/h6-storage-restore-handoff-03.md)
- [H6 storage-restore-03 DeepSeek 独立实测报告（2026-11-21：八项入口检查、defect 复现、两轮完整演练、CAS 6/6、public 16 表零漂移）](project-hardening/h6-storage-restore-03-deepseek-test-2026-11-21.md)
- [H6 storage-restore-03 DeepSeek 实测复核与 E 盘复验入口](project-hardening/h6-storage-restore-03-codex-review.md)
- [H6 storage-restore-03 GLM 独立复验原报告](project-hardening/h6-storage-restore-03-glm-recheck-2026-11-22.md)
- [H6 storage-restore-03 验收复核](project-hardening/h6-storage-restore-03-final-review.md)
- [H6 storage-restore-04 Roboflow 原包与成员清单恢复交接](project-hardening/h6-storage-restore-handoff-04.md)
- [H6/storage-restore-04 GLM 独立复验（2026-11-22：成对恢复演练 exit0，16表指纹/缺件负例/幂等/零上游调用全过）](project-hardening/h6-storage-restore-04-glm-report.md)
- [H6 storage-restore-04 GLM 指定复验原报告](project-hardening/h6-storage-restore-04-glm-recheck-2026-11-22.md)
- [H6 storage-restore-04 验收复核与停库证据](project-hardening/h6-storage-restore-04-final-review.md)
- [H6 storage-restore-04 最终复核第三方核验（DeepSeek，2026-11-23：哈希链闭合、52/52 与 161/161 零漂移、110 成员与两引用复算；浏览器验收不适用）](project-hardening/h6-storage-restore-04-deepseek-verify-2026-11-23.md)
- [H6 storage-restore-05 Roboflow 演练隔离启停交接](project-hardening/h6-storage-restore-handoff-05.md)
- [H6 storage-restore-06 Roboflow 演练调用环境隔离交接](project-hardening/h6-storage-restore-handoff-06.md)
- [H6 storage-restore-06 DeepSeek 独立复验（四探针通过：c05 缺陷复现 12/13、c06 零变化；16 表/2 CAS/110 成员；四项异常与收尾符合）](project-hardening/h6-storage-restore-06-independent-test-2026-11-23.md)
- [H6 storage-restore-07 候选 06 复核与区域兼容交接](project-hardening/h6-storage-restore-handoff-07.md)
- [H6 storage-restore-07 DeepSeek 独立复验（中文环境四探针通过：c06 身份误报复现、c07 正确拒绝；15 项含 LC_ALL/LANG 全恢复；16 表/2 CAS/110 成员）](project-hardening/h6-storage-restore-07-independent-test-2026-11-23.md)
- [H6 storage-restore-07 DeepSeek 实测技术复核](project-hardening/h6-storage-restore-07-codex-review.md)
- [H6 storage-restore-07 DS 替代 GLM 正式验收（用户授权；ds-c07-acceptance-01 四探针/16 表/2 CAS/110 成员/四项异常/零漂移全绿；GPT 复核栏保留）](project-hardening/h6-storage-restore-07-ds-acceptance-2026-11-23.md)
- [H6 storage-restore-07 最终验收复核](project-hardening/h6-storage-restore-07-final-review.md)
