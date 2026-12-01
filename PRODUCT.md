# KEI-Curator 产品事实

<!-- impeccable:product-schema 1 -->

2026-11-16更新，依据用户访谈与现行平台规划整理。本文记录产品事实；业务边界与验收分别以[平台设计](docs/architecture/platform-design.md)、[功能地图](docs/development/feature-map.md)及[当前状态](docs/collaboration/current-state.md)为准。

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
- 已交付能力包括来源/许可、固定原件与版本、基础检查、加工/血缘、人工核对与派生交付；来源接入严格限制在各阶段批准的范围内。当前实现与未实现能力见[功能地图](docs/development/feature-map.md)，当前候选和验收事实只在[当前状态](docs/collaboration/current-state.md)维护。
- 解析/获取成功不代表语义已核实或自动发布；人工抽样记录不保证全量正确。公开可下载不证明许可适用。各来源文件大小、协议和网络边界以对应 Spec 为准。
- 原件及旧版本保留，加工可追溯；新批次不合格时隔离，保留上一可用版本。Agent复用平台许可与质量规则。
- 现有 React + TypeScript + Vite 前端、FastAPI 后端及已确定业务规则沿用。用户曾要求舍弃旧页面与原型设计；旧稿保留审计用途，当前以用户批准的shadcn Portal布局为视觉与组件依据。

## Brand Commitments

产品名称为 KEI-Curator。入口为首页 → Portal → 业务模块，沿用 shadcn/ui 控件和已批准8898 Home/Portal银墨灰 `graphite`。旧 A、Three.js 动效提案及早期 Portal 稿保留历史，当前批准边界见[设计决定](docs/design/direction-approved.md#首页与portal一比一还原银墨灰2026-11-14)和[前端简报](docs/design/frontend-brief.md)。设计批准不等于业务模块全部实现或验收。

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
