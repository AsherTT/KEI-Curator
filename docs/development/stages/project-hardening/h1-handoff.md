# H1 文档事实、入口与导航：固定交接

2026-11-17。状态 `awaiting_glm`。开发与文档自检：GPT（Codex；用户指定的 GPT-6.1 Sol 执行会话）；GLM `not run`，独立报告技术复核 `not run`。本步只做文档验收，不启动产品数据库测试。

## 领取对象

1. 读[执行包 H1](spec.md#h1修正文档事实入口与导航)、[迁移表](h1-migration-map.md)、[开发者自检](h1-self-check.md)、[当前产品状态](../../../collaboration/current-state.md)和[角色规则](../../../collaboration/roles-and-workflow.md)。维护 H1 不覆盖 M4.2b。
2. 主工作区 `E:/Codex存储/KEICurator`；分支 `codex/m3-processing`，base=head=`1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。实际待验文件由[h1-scope.json](h1-scope.json)逐个固定，含未跟踪文档；范围清单自身不自引用哈希，执行前记录其 SHA-256。
3. 精确前像、基线 1096 文件摘要、前后 Git 状态、检查脚本及原始输出均在 `E:/Codex存储/KEICurator/.tmp/project-hardening-h1/`。按清单 before/after 哈希核对，当前源已含大量既有产品改动，不能用整个 HEAD diff 当 H1。
4. 待测文档变化先说明漂移并固定新范围；原评估会话独占 handoff 技能、`.codex/hooks.json`、`scripts/handoff/`、handoff 自动化说明、技能来源、研究索引/交接研究、项目优化 spec 与 execution-dispatch，均不归 H1。

2026-11-17 文书修正：原四轮自检执行次数、复制留存名称及清单变化原因已补记；[GPT 核验裁定](h1-codex-review-01.md)单列采纳与更正。当前清单包含 27 份 Markdown（17 修改、10 新增），另有清单自身；旧 26 份清单保留在 `.tmp/project-hardening-h1/correction-01/before/`。本步仍待 GLM 独立验收，前置核对不改写成独立通过。

## GLM 必做文档矩阵

| 项 | 实际核对与完成条件 |
|---|---|
| 接手导航 | 从 AGENTS 一跳或两跳找到当前候选、角色规则和 H1；不依赖读取全体历史 |
| 产品门禁 | M4.2b `awaiting_glm`；GLM `not run`；DS 原开发者、GPT 修复与技术复核分别表达，DS 真实复测不改作独立验收 |
| 维护隔离 | H1 单独 `awaiting_glm`，H2 未启动；不把维护检查当 M4.2b 或 H1 独立通过 |
| 事实裁定 | 逐项核对迁移表的原句/新入口和来源；当前页面不再写 M3 待验收/M4 未启动，正式订阅 UI 未接入与后端能力分开 |
| 历史保全 | 六份归档按历史说明与相对导航规则比对；三份 M3 报告只改列出的 10 处导航；结论、署名、执行路径和证据哈希保留 |
| 本地导航 | 独立检查修改文档出链、指向修改文档的入链、标题锚点、索引；仓库外冻结元数据和本机技能单列，不能虚称所有环境均可达 |
| 格式与语义 | 标题层级、围栏语言、表格和列表空行；旧“当前”仅留明确历史语境；检查 H1 自检没有冒称产品测试或 GLM 实测 |
| 范围零越界 | 工作区前后哈希/清单与 H1 差异一致；产品文件零新增变更；原会话并行工具变更另列；`git diff --check` 通过 |

可审阅并重跑 `.tmp/project-hardening-h1/verify-correction-01.py --output glm-h1-correction-001` 做当前范围的辅助静态检查；保持原 `verify.py` 和四轮结果，选择新的输出文件或独立执行同等检查。脚本不连接数据库、不执行产品测试。开发者检查不能替代 GLM 自己的判断与执行。

记录实际执行模型/会话、范围清单摘要、命令、退出码、原始日志、文件前后哈希和未覆盖项，报告建议保存为 `h1-glm-test-report.md` 并登记阶段索引。小阶段文档维护不要求重复大阶段双轴技能审查。

## 下一合法动作与恢复

GLM 实际核对后交 GPT 逐项复核报告和必要证据。失败先修 H1 并固定增量重验；通过前不进入 H2。M4.2b 下一步仍是按[产品固定交接](../m4-2b/incremental-handoff-03.md)由未参与开发的 GLM 实测，不能由 H1 文档检查替代。

局部撤回使用清单对应的 `.tmp/project-hardening-h1/before/` 前像与本轮差异，先核对是否存在后续他人修改；新文档按本轮范围处理。保留已存在产品改动与原候选，禁止全工作区 reset/clean。提交、推送和合并分别另行授权，本轮不执行。
