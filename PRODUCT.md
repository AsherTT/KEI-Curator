# KEI-Curator 产品事实

<!-- impeccable:product-schema 1 -->

2026-11-15更新，依据用户访谈与现行平台规划整理。本文记录产品事实；业务边界与验收分别以[平台设计](docs/architecture/platform-design.md)、[功能地图](docs/development/feature-map.md)及[当前状态](docs/collaboration/current-state.md)为准。

## Platform

web

## Users

当前主要使用者为用户本人，同时负责平台维护与数据获取。其它业务 Agent 后续通过数据 API 或 Curator 获取数据与可追踪任务。

## Product Purpose

持续获取、加工、维护与交付文本、表格、图片及标注数据，并逐步建设知识与数据服务。数据的来源、版本、许可、新鲜度与质量依据应可核查。

## Operating Context

- 用户明确要求最终入口层次为：**首页 → Portal → 多个业务模块**。首页介绍平台用途与能力，提供进入Portal的入口；Portal承载业务模块的工作入口。
- 当前本机使用；后续按 Docker 打包、Kubernetes 部署的顺序演进。
- 行业逐步补充，首批行业未定；按通用数据中台建设，不将界面绑定到某个行业。
- 质量优先于尽快上线。开发者完成必要自检，大阶段按既有角色规则由独立验收者测试与审查，再经 GPT 复核。

## Capabilities and Constraints

- 平台职责包括来源订阅、持续获取、加工与质量发布、资产版本与权限、知识与数据服务、Curator、运行保障。Portal 是跨模块的统一入口。
- M1～M7 是开发阶段，与业务模块不一一对应；界面模块应按业务职责命名。
- M1、M2已验收：来源与许可、文本/CSV/静态图片导入、原件与固定版本、基础检查、隔离、发布/撤回及受控下载等已有业务基线。
- [M3最终验收](docs/development/stages/m3/codex-final-audit.md)已通过：加工任务/尝试/血缘、PDF/OCR、XLSX语义保全、COCO/YOLO检查及人工核对、固定派生交付已有独立测试和GPT报告复核。解析/获取成功不代表语义已核实或自动发布；人工范围记录不是全量正确保证。用户仅接受本次ZIP下载项的Chromium替代验收，DSH异常保留。M4原型已批准，[M4.1](docs/development/stages/m4-1/spec.md)持久订阅、检查/尝试/观察及固定待获取任务完成开发自检，等待GLM独立测试；默认连接器未接通，生产订阅UI、真实持续取数、知识服务、Curator与部署尚未实现。设计示例继续与真实可用功能区分。
- 官方来源、Hugging Face、Roboflow等是规划的数据来源；来源公开与下载成功均不能直接证明许可适用或语义质量合格。
- 原件及旧版本保留，加工可追溯；新批次不合格时隔离，保留上一可用版本。Agent复用平台许可与质量规则。
- 现有 React + TypeScript + Vite 前端、FastAPI 后端及已确定业务规则沿用。用户曾要求舍弃旧页面与原型设计；旧稿保留审计用途，当前以用户批准的shadcn Portal布局为视觉与组件依据。

## Brand Commitments

产品名称为 KEI-Curator。2026-11-12用户批准当前shadcn Portal视觉布局，可据此继续开发；既定模块职责与入口沿用，不重开模块选择。首页第二轮动效提案也已获正式开发批准，并与Portal完成M3-UI迁移；当前实际交付见[开发进度](docs/development/progress.md)。用户原话与批准边界记在[前端简报](docs/design/frontend-brief.md#最新决定2026-11-12)。视觉批准不等于M3业务验收或全部模块已实现。

## Evidence on Hand

- [平台设计](docs/architecture/platform-design.md)、[功能地图](docs/development/feature-map.md)与[开发路线](docs/development/roadmap.md)提供当前产品边界。
- [M2最终复核](docs/development/stages/m2/codex-final-audit.md)与现有前后端实现提供业务基线；不据此宣称新界面已经实现或验收。
- [参考图册](design-demos/tool-showcase-20261111/index.html)展示第三方真实页面与组件；其演示业务、统计和客户信息不是本项目事实。

## Product Principles

1. 数据获取、质量维护与交付共同构成平台能力。
2. 结果附带可核查的来源、版本和使用依据。
3. 失败可见、可恢复，旧可用版本保留。
4. 设计覆盖完整平台，功能按已验收阶段逐步交付。

## Open Decisions

- 后续新增关键业务页面和流程继续由用户参与确认；现有首页与Portal批准已完成，不重新选择整套视觉。

首页与Portal正式开发已获授权，覆盖此前代码预览及图片优先的历史待答项；具体交付与入口见前端简报。模块实现与业务验收继续按既定阶段范围执行。
