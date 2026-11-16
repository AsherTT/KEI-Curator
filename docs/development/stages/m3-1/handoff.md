# M3.1：交GLM测试

日期：2026-11-13。状态：**awaiting_glm**。开发者及自检执行者为GPT（Codex）；实际GLM测试尚未执行，记`not run`。本步不是整个M3加工闭环完成，下一开发步骤M3.2须等待本步GLM实测和GPT报告复核通过。

## 固定对象

- 工作区：`E:/Codex存储/KEICurator`；分支`codex/m3-processing`。
- baseSHA=headSHA=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`；本步实现为未提交的staged/unstaged/untracked范围，当前staged为空。只看Git提交差异会漏掉新文件。
- 候选：`E:/Codex存储/KEICurator-audits/M3.1/candidate-01/files/`，仅为基线后的变更文件覆盖层；完整文件范围、SHA-256清单、冻结时间和manifest摘要见同级`manifest.json`、`metadata.json`。运行使用本工作区，或从固定Git基线恢复后覆盖候选；不把覆盖层冒称完整源码仓。
- 允许测试后新增GLM报告、更新当前状态等验收元数据，须单列；实现变动产生新候选，旧结果不能自动覆盖新版本。
- 证据：`E:/Codex存储/KEICurator-audits/M3.1/evidence/`，同级manifest记录日志及检查摘要。原M3-UI冻结候选与历史报告保持不变。

范围见[Spec](spec.md)，开发者实际结果见[自检记录](self-check.md)；规则见[角色与交接](../../../collaboration/roles-and-workflow.md)、[提交规范](../../../collaboration/commit-convention.md)及[文档约定](../../../collaboration/documentation-guide.md)。

## GLM执行链路

1. 认领实际测试角色/模型版本，核对HEAD、dirty/untracked范围、候选哈希及现存服务用途；同一测试库同时只由一位执行者使用。
2. 按后端README准备E盘缓存与独立`kei_curator_test`，执行`./scripts/backend.ps1 check`。该入口进行真实迁移、完整143项开发者套件、格式与类型检查；实际数量以现场结果为准，不照抄本交接通过数。
3. 按Spec矩阵补充独立API/CLI探针，特别核对：HTTP仅入队；幂等/配置变化；原件与产物摘要/血缘；并发执行排他；真实进程中断后恢复；失败与旧版保留；许可拒绝及没有额外发布事件；读取缺失产物不虚报可用。仅执行已有自动套件不能声称覆盖全部可能输入。
4. 执行`./scripts/frontend.ps1 check`，核对OpenAPI与生成类型一致。没有新增页面，本步无新增DSH操作流程；若发现影响已有页面或运行既有浏览器回归，在DSH使用规定插件并记录真实步骤、截图、数据验证及未覆盖项，不把静态阅读当浏览器测试。
5. 保存命令、退出码、版本、输入/结果摘要和原始证据，写`glm-test-report.md`并登记阶段索引。测试前后确认实现不变；问题按可复现事实记录，不默认采信严重级别或修复建议。
6. 交GPT核对报告。失败项先修复并按影响复测；通过后才可进入M3.2，且本步提交仍按用户授权。完整M3业务闭环结束时另外做大阶段全量测试及双轴代码审查，本步不要求GPT重复运行code-review。

## 重要边界

- `input-manifest`只产出输入清单及完整性报告，语义状态固定`not_evaluated`。输入未发布/隔离时允许内部核验，不等于授予发布或下载许可。
- API没有派生下载/发布入口；正式派生交付在后续步骤由中央业务规则贯通。成功产物后来丢失只标不可用，重建采用新幂等键新运行。
- CLI本身不自动加载仓库外配置文件，直接调用时通过环境提供正确数据库与存储；`backend.ps1 process/recover -RunId`读取日常配置。隔离测试不要让该脚本的日常配置覆盖测试库选择，独立CLI探针应显式设置测试环境。
- 本轮只迁移测试库，没有迁移或重置业务库，没有启动常驻API/前端服务，没有push、合并或部署。已有四条本地提交已按用户授权保存；M3.1新实现保持未提交。
