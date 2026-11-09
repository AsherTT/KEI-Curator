# KEICurator

面向多行业文本、图片、表格和现成数据集的数据与知识中台。

平台持续获取、加工、检查和保存数据；Curator 为人工与其他业务 Agent 提供带来源、版本和质量说明的数据服务。

当前阶段：M1本地资产闭环已由Deepseek独立测试/审查并经GPT复核通过，运行规则`m1-basic-4`、80项检查通过；已知P3容错/诊断问题留待M3。下一步为Huashu前端方向选择，正式前端在用户选定后实施。当前架构和开发仍由GPT负责。实际周期取数、Agent与部署尚未开始；本地技能不进入Git。详情见[当前状态](docs/collaboration/CURRENT_STATE.md)。

后端启动和自检见 [backend/README.md](backend/README.md)。小阶段自检后继续，大阶段结束才交 GLM 或 Deepseek 独立全量测试和审查，GPT 复核后推进下一大阶段。提交说明遵循 [中文约定式提交](docs/collaboration/COMMIT_CONVENTION.md)。

开发顺序、各阶段能力和完成条件统一见 [七阶段开发路线](docs/development/ROADMAP.md)。M1 已有正式 Spec，M2～M7 在启动前细化；前端从 M2 开始并随阶段补齐，Huashu 三方向由用户选择后实施。

当前设计与三套定版候选见 [完整设计](docs/architecture/KEI_PLATFORM_DESIGN.md)。文档同时说明模块职责、定期更新链路、目录规范及上线验收。

2026-11-09 的 [选型复核](docs/decisions/0001-harness-and-platform-boundaries.md) 补充 Deep Agents / LangGraph 的层级、Roboflow 订阅获取及方案 A 的可靠性验证要求。前后端方向保持 React/TypeScript/Vite + FastAPI。

跨模型接手先读 [协作入口](docs/collaboration/README.md) 和 [当前状态](docs/collaboration/CURRENT_STATE.md)。技能安装位置为 `.agents/skills/`；前端前置设计采用 Huashu Design，输入见 [设计简报](docs/design/FRONTEND_BRIEF.md)。

GitHub 远端：[AsherTT/KEI-Curator](https://github.com/AsherTT/KEI-Curator)。

此前 V0.2/V0.3 为历史调研，不再作为当前已定选型。实际数据和运行文件规划独立保存于 E:\Codex存储\KEICurator-data，不进入代码仓库。
