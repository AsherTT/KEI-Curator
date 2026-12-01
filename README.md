# KEICurator

面向多行业文本、图片、表格和现成数据集的数据与知识中台。

平台目标是持续获取、加工、检查和保存数据，并由后续 Curator 为人工与其他业务 Agent 提供带来源、版本和质量说明的数据服务。

当前产品候选、实际参与角色、独立验收与下一合法动作统一见[当前状态](docs/collaboration/current-state.md)。协作接手命令及恢复方法见[状态操作说明](docs/collaboration/state-workflow.md)，维护任务不改变产品门禁。

启动和自检见[后端说明](backend/README.md)与[前端说明](frontend/README.md)。每个小阶段自检后保留未提交代码，等待GLM实测及GPT报告复核通过再继续；大阶段仍须独立全量测试和双轴审查，细则见[角色规则](docs/collaboration/roles-and-workflow.md#大阶段与小阶段)。提交、推送分别按用户授权，提交说明遵循[中文约定式提交](docs/collaboration/commit-convention.md)。

开发顺序、各阶段能力和完成条件统一见[七阶段开发路线](docs/development/roadmap.md)。前端从M2开始并随阶段补齐；当前shadcn Portal布局已获批准，模块范围已定，首页第二版也已获批并迁入正式前端。Huashu旧方向与用户选择保留历史，当前实施依据为[最新设计决定](docs/design/frontend-brief.md)。

现行方案 A、模块边界与目标链路见[平台设计](docs/architecture/platform-design.md)，历史替代方案由其归档指针查阅；设计描述不代表所有模块已接入。

2026-11-09 的 [选型复核](docs/decisions/0001-harness-and-platform-boundaries.md) 补充 Deep Agents / LangGraph 的层级、Roboflow 订阅获取及方案 A 的可靠性验证要求。前后端方向保持 React/TypeScript/Vite + FastAPI。

文档总入口为[文档索引](docs/README.md)。跨模型接手先读[协作入口](docs/collaboration/README.md)和[当前状态](docs/collaboration/current-state.md)。技能安装位置为 `.agents/skills/`；当前前端使用官方shadcn skill，输入见[设计简报](docs/design/frontend-brief.md)，[首页及Portal预览说明](design-demos/shadcn-official/README.md)提供本机入口。

GitHub 远端：[AsherTT/KEI-Curator](https://github.com/AsherTT/KEI-Curator)。

此前 V0.2/V0.3 为历史调研，不再作为当前已定选型。实际数据和运行文件规划独立保存于 E:\Codex存储\KEICurator-data，不进入代码仓库。
