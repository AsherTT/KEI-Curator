# 阶段记录

当前状态见[交接入口](../../collaboration/current-state.md)。本目录保存真实阶段记录；报告中的执行身份、版本、旧路径和哈希按当时事实理解，导航迁移不重新宣称验收通过。具体命名和历史边界见[文档约定](../../collaboration/documentation-guide.md)。

## P0.1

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

原型已获批准；M4.1已通过独立测试及GPT报告复核，连接器、调度与生产订阅UI未实现。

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

M4.2a 官方来源接入未通过复核，内容已移出仓库并另存，不计入本次提交。

- [代理复核裁定与剥离提交记录](m4-2a/lead-proxy-review-and-strip.md)
- 剥离备份：`E:/Codex存储/KEICurator-audits/M4.2a/lead-precommit-worktree-backup/`
