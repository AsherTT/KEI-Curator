# 当前交接状态

更新时间：2026-11-09（北京时间）。GPT 已完成原 GLM 报告独立复核，并修复两项遗漏；下一角色为真实 GLM，对修复候选增量复测，再交 GPT 复核。

## 当前规则与阶段

用户已明确调整为：小阶段由开发者自检后继续，不要求独立 GLM 报告；大阶段结束才冻结、停止并交真实 GLM 全量测试与双轴审查，随后由 GPT 独立复核。

P0.1 后端运行底座已完成开发者自检，按新规则归档。其 GLM 静态审查和 GPT 复核保留，不把尚未执行的 GLM 运行测试改写为通过。

M1 保持 `awaiting_glm`，子状态为修复增量待复测。原 GLM 测试/审查对应 candidate-01；GPT 核对原始证据后发现多帧 PNG 漏检、合法长 CSV 字段误拒，已修复。新规则为 `m1-basic-2`，原报告不能直接覆盖新实现。用户已授权本地提交修复供审查；GLM 增量复测及 GPT 复核完成前不进入 M2。

七个大阶段的统一规划已写入 [开发路线](../development/ROADMAP.md)。M2～M7 需在各自启动前细化 Spec；M2 为前端工作台，先用 Huashu 展示三方向，由用户选择并确认关键页面/流程后再正式实现。

## 当前已有能力

- FastAPI、健康/OpenAPI、真实 PostgreSQL 18.6 与 Alembic 迁移、E 盘独立原件存储。
- 来源许可和批准、资产登记、UTF-8 文本/CSV/单帧静态 PNG/JPEG 导入、固定版本、基础质检/隔离、发布/撤回及下载；APNG 隔离，合法长 CSV 字段可正常交付。
- 修复版 Ruff、格式和类型检查通过，50 项测试通过，包含真实数据库集成、并发/幂等、迁移、失败路径及新发现问题的回归。
- 实际 HTTP 9 组检查通过；实际数据库停机时 health=200、数据接口=503；重启后中文元数据、四个版本状态及原件哈希的 5 组检查通过。
- 本地 skills 完整并由 Git 忽略。Huashu 为 3.2.0，文件安装正常；可选渲染/导出环境按实际任务准备。

原 GLM 报告的有效运行证据已核对：原版本 41 项测试、HTTP 主要矩阵和数据库停启记录有日志支持，33 项证据文件哈希一致；实际清单是 `E:\Codex存储\KEICurator-review\M1\evidence\glm-run-manifest.json`。原报告的数量、部分截图说明和插件调用取证存在限制，逐项判断见 [GPT 独立复核](records/M1/CODEX_REPORT_AUDIT.md)，不再沿用“证据全部齐备”的概括。

修复后 GPT 使用独立新进程完成 6 组 HTTP 检查，并检查当时三个可交付旧图片版本均为单帧；旧质量报告未改写。以上是开发者复验，不是真实 GLM 对修复版的验收。本机数据库地址为 `127.0.0.1:55432`；原 8877 进程不能视为已加载修复。GLM 按交接说明另启修复版 8878 并实际记录进程和版本。凭据不得放进报告。

原 candidate-01、规划文档 candidate-02 和原 GLM 报告保留。本轮实现修复与复核文档另存为 candidate-03，具体变更见 [交接单](records/M1/HANDOFF.md)。本轮用户授权保存中文本地提交，不包含 push 或合并。

## 入口

- [角色规则](ROLES_AND_WORKFLOW.md)、[中文提交规范](COMMIT_CONVENTION.md)
- [当前架构](../architecture/KEI_PLATFORM_DESIGN.md)
- [七阶段开发路线](../development/ROADMAP.md)、[前端设计与用户选择](../design/FRONTEND_BRIEF.md)
- [M1 交接单](records/M1/HANDOFF.md)、[M1 Spec](records/M1/SPEC.md)、[M1 开发者自检](records/M1/SELF_CHECK.md)
- [M1 GLM 测试报告](records/M1/GLM_TEST_REPORT.md)、[M1 GLM 双轴审查](records/M1/GLM_CODE_REVIEW.md)、[规划补充记录](records/M1/PLANNING_UPDATE.md)
- [GPT 最终技术复核与修复](records/M1/CODEX_REPORT_AUDIT.md)
- [后端运行说明](../../backend/README.md)
- [P0.1 历史自检](records/P0.1/SELF_CHECK.md)、[GLM 静态审查](records/P0.1/GLM_CODE_REVIEW.md)、[GPT 复核](records/P0.1/CODEX_REPORT_AUDIT.md)
- [技能记录](SKILLS.md)、[Huashu 核对](HUASHU_INSTALL_CHECK.md)

## 限制与证据

当前仅可信本机 API，无身份认证或自建前端。基础质检不代表事实、标注语义或行业适用性通过。真实数据来源采集、定时更新、Roboflow/Hugging Face 接入、知识检索和 Agent 均未实现，也未部署或验证整个中台可靠性。

初始基线为 `93b0bd10612d554d6ed45c72fd47423d7917a236`。用户本轮授权核对、修复并提交 M1；包含本复核记录的中文 M1 提交与 candidate-03 对应，具体提交号以 Git 为准。没有授权 push 或合并。Git 远端为 AsherTT/KEI-Curator。

M1 通过后，M2 的下一步先做 Huashu 三方向原型，让用户选择并确认关键页面/流程；选定前不编写正式前端，不代填 direction-approved.md。
