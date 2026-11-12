# 提交与文档组织调研

核查日期：2026-11-13（北京时间）。按本地 `research` 技能查阅一手来源；范围为提交粒度、中文信息及文档组织，不涉及产品代码或验收结论。

## 开源项目事实

以下归档状态和 Star 来自 GitHub 公开 API；提交来自默认分支 `commits?per_page=1`，日期转换为北京时间。链接保留具体提交，避免把 `pushed_at` 当作实际更新。

| 项目／仓库 API | Star | 已归档 | 最近提交及北京时间 |
| --- | ---: | --- | --- |
| [Angular](https://api.github.com/repos/angular/angular) | 101,483 | 否 | [551c446](https://github.com/angular/angular/commit/551c446d98e2512e793f7254d7eb4c932c2450ef)，2026-11-13 01:25，修复水合错误 |
| [Django](https://api.github.com/repos/django/django) | 91,719 | 否 | [a0f2e29](https://github.com/django/django/commit/a0f2e29e0a98ee14aa808ebe38ec5fb79c8af71f)，2026-11-12 19:01，调整弃用行为 |
| [MADR](https://api.github.com/repos/adr/madr) | 2,633 | 否 | [ba75bb1](https://github.com/adr/madr/commit/ba75bb1b20d42af5746b246ad348c202419ae681)，2026-08-28 15:43，机器人更新依赖 |

MADR 另有 [2026-08-21 人工修复访问问题](https://github.com/adr/madr/commit/d1698d0b8b6b8ef83a0a255d3e3920cbcda159ba)。据此判断它仍在维护，但活跃频率明显低于前两者；Star 和未归档状态均不能单独证明适配或维护质量。

## 提交：外部依据与项目选择

[Conventional Commits 1.0.0](https://www.conventionalcommits.org/zh-hans/v1.0.0/)规定类型、可选范围、描述及正文／脚注结构，保留 `feat`、`fix` 与 `BREAKING CHANGE` 等机器标记；它没有要求描述必须为英语。中文描述、正文和脚注说明属于本项目用户约定，例如 `feat(后端): 建立运行入口`。[Angular](https://github.com/angular/angular/blob/main/contributing-docs/commit-message-guidelines.md)可借鉴类型、动机及前后行为说明，无需照搬其包名范围或正文长度限制。

[Pro Git](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project#_commit_guidelines)建议每次提交构成逻辑独立的变更，便于审查和回退。[Git 补丁指南](https://git-scm.com/docs/SubmittingPatches)明确其规则面向 Git 项目；[Django](https://docs.djangoproject.com/en/dev/internals/contributing/writing-code/submitting-patches/#contribution-checklist)要求贡献按其流程压成单次提交。这些实例支持按目的组织历史，不能推出“只在大阶段结束才提交”。

本项目采用“逻辑独立、可审查、可回退”的提交单元；一次阶段可包含多个提交。验收边界与提交粒度分别管理：按[根协作约定](../../AGENTS.md)，每个小阶段自检后保留未提交代码，设为 `awaiting_glm` 并停止；GLM 实测及 GPT 报告复核通过后才进入下一小阶段。大阶段另有完整验收。提交、推送、合并各按用户授权，验收通过不自动授权操作。

## 文档：适配决策

[Django 文档指南](https://docs.djangoproject.com/en/dev/internals/contributing/writing-documentation/#how-the-documentation-is-organized)区分教程、主题解释、参考和操作指南；[Diátaxis](https://diataxis.fr/)同样按读者需要组织四类内容，并不施加实现约束。[MADR](https://adr.github.io/madr/#applying-madr-to-your-project)建议 `docs/decisions/NNNN-title-with-dashes.md`，同时明确不强制仓库目录结构。所查来源没有给出适用于所有项目的统一 `docs` 目录。

本次保留 `architecture`、`decisions`、`design`、`development`、`collaboration`、`research`；阶段记录归 `development/stages/<小写阶段ID>`，协作规则与模板留 `collaboration`，旧方案和旧视觉归 `archive`。文件名采用小写连字符，`README.md` 保留惯例，正文使用中文。这是对现有协作检索成本的项目取舍，编号 ADR 仅用于决策。迁移成本主要是相对链接和入口同步，应核对链接；历史证据、原始报告与冻结候选保持可追溯。

同一规则保留一个权威入口，其余位置链接引用。调研记录保留出处、时效和局限；采纳后的架构选择写入决策记录，历史调查不自动成为当前规范。暂不引入文档构建工具，避免增加本次整理之外的维护成本。

## 局限与许可

活跃度为核查时快照，提交日期不保证持续维护；未评估全部分支或贡献者分布。本文仅归纳方法，未复制代码或安装工具。[MADR 官网许可](https://adr.github.io/madr/#license)为 MIT 或 CC0；如后续复制模板，应按实际选择核对许可。
