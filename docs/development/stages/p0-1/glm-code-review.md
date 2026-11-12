# P0.1 双轴代码审查报告（GLM）

> 依据 [.agents/skills/code-review/SKILL.md](../../../../.agents/skills/code-review/SKILL.md) 与 [报告模板](../../../collaboration/templates/code-review.md)。审查结论不替代运行测试；Standards 与 Spec 两轴分别报告，未合并或重排 findings。

## 范围与前置核验

- 审查角色／模型／时间：GLM 审查职责，由用户本次直接调用本会话执行；实际模型 zcode-start-plan/GLM-5.3-Flash（DSH，DeepSeek Harness Web GUI http://127.0.0.1:61827）；2026-11-09 01:22–01:40（北京时间）。两轴由同会话两个并行独立子代理执行（技能规定机制），非跨模型冒充。
- 任务／分支／工作目录：P0.1 后端运行底座；分支 main；`E:\Codex存储\KEICurator`。
- 固定点及来源：无 HEAD（`git rev-parse HEAD` 失败：unknown revision；`git log` 失败：branch 'main' does not have any commits yet）。按项目 [未提交代码验收规则](../../../collaboration/roles-and-workflow.md#未提交代码验收) 使用快照 diff 适配，这是项目明确规定的流程，非虚构三点 diff。
- baseSHA／headSHA／merge-base：均不存在。
- 基线／候选快照：`E:\Codex存储\KEICurator-review\P0.1\baseline`（21 文件）、`...\candidate-01`（32 文件）；两份 manifest 自身 SHA-256 与 candidate-01-metadata.json 记录一致（`CB318E41…`、`1E2056DA…`）。
- 实际 diff 命令与结果：`git diff --no-index -- <baseline> <candidate-01>`，退出码 1（有差异，预期）；18 个文件，+933/−15。diff 全文证据：`E:\Codex存储\KEICurator-review\P0.1\evidence\review-diff-baseline-to-candidate-01.patch`（133,922 字节，审查时生成于仓库外）。
- dirty 状态：`git status --short` 全部为未跟踪（`.gitignore`、`AGENTS.md`、`README.md`、`backend/`、`docs/`、`scripts/`），与候选一致；Git 索引为空。
- 候选哈希核对：candidate-01 清单 32 个文件与工作区逐文件 SHA-256 全部一致，无缺失、无多余 Git 可见文件；审查期间未改动任何项目文件（审查仅新增上述仓库外证据文件），被审对象未漂移。
- Standards 快照核对（防误报实测）：`.gitignore` 在基线与候选中 SHA-256 完全一致（本阶段未修改）；HANDOFF 哈希核对示例的 manifest 结构（path/sha256 数组）可用。

## 依据与执行

- Spec 来源：[SPEC.md](spec.md)（P01-01 至 P01-08 及范围/不在本阶段清单），辅以 [HANDOFF.md](handoff.md)。无 commit message issue 引用可用（无提交）。
- Standards 来源：[AGENTS.md](../../../../AGENTS.md)、[ROLES_AND_WORKFLOW.md](../../../collaboration/roles-and-workflow.md)、[KEI_PLATFORM_DESIGN.md](../../../architecture/platform-design.md)（§12 目录分层与依赖边界）。仓库不存在 CODING_STANDARDS.md / CONTRIBUTING.md。
- Smell baseline 全文已随技能原文提供给 Standards 子代理；仓库已记录标准优先，smell 均为判断项。
- 两个子代理已获得完整 diff 命令、证据 patch 路径与上述来源，并行独立执行；findings 由主审查逐条对照工作区文件核实后原样归类，未跨轴合并。
- 工具强制项（Ruff lint/format、mypy strict、pytest，经 `scripts/backend.ps1 check`）不重复报告。
- uv.lock（生成文件）整体核对：锁定版本均在 pyproject 声明区间（fastapi 0.162.2、pydantic 2.14.3、uvicorn 0.54.0、starlette 1.10.0、httpx2 2.16.0、mypy 1.20.2、pytest 9.2.0、ruff 0.17.4），来源均为 pypi.org 带哈希，无与声明不符的依赖。

## Standards

状态：完成。

| 严重性 | 类型（明确违规／判断项） | 文件与行号 | 标准出处或 smell | 发现、影响与证据 |
| --- | --- | --- | --- | --- |
| P2 | 明确违规 | docs/collaboration/records/P0.1/HANDOFF.md:24 | ROLES_AND_WORKFLOW.md「未提交代码验收」第 2 条（交接单记录文件范围）；AGENTS.md 长期要求 2（核实结论） | 「本次实现」将 `.gitignore` 列入本阶段改动，实测基线/候选中该文件 SHA-256 一致——基线已存在、本阶段未修改，skills 排除依赖既有规则。一行可修正：改述为「沿用既有 .gitignore（技能排除规则已就位）」。 |
| P2 | 判断项（possible Duplicated Code） | backend/pyproject.toml:3 与 backend/src/kei/bootstrap.py:11 | smell baseline | 版本 `"0.1.0"` 同时硬编码于 pyproject 与 `FastAPI(version=...)`，升版需两处同步。最小实现下可接受。 |
| P2 | 判断项（possible Duplicated Code） | scripts/backend.ps1:44-47、51 | smell baseline | 公共前缀 `'run','--locked','--no-sync'` 在 check 四条与 serve 一条中重复 5 次，可收敛为公共参数；规模小，非必须。 |
| P2 | 判断项 | docs/collaboration/records/P0.1/SPEC.md:43 | AGENTS.md 长期要求 1（复用前核查成熟/活跃方案） | httpx2 选型仅有官方 TestClient 文档依据与 SELF_CHECK 源码核对，仓库内无 Star/维护状态核查留痕。仅测试依赖，风险低，建议补一行记录。 |

正向确认：backend.ps1 缓存/临时/venv 显式落 E 盘并校验项目根（符合 AGENTS.md 第 3 条与设计 §12.7）；未发现 Speculative Generality（无空目录/超前抽象，符合设计 §12「目录按功能实际出现再创建」）；health.py 以 `Literal` 钉死契约属有意设计，不构成 Primitive Obsession；其余 10 项 baseline smell 未发现。

## Spec

状态：完成。

| 严重性 | 类型（缺失／部分实现／范围蔓延／实现错误／需运行时验证） | Spec 原句与位置 | 文件与行号 | 发现、影响与证据 |
| --- | --- | --- | --- | --- |
| P2 | 需运行时验证 | P01-01「skills 保留本地，Git 候选文件中没有其内容」（SPEC.md:26） | — | 候选 diff 无任何 skills 内容，`.gitignore` 含 `/.agents/skills/` 规则；但验证入口 `git check-ignore` 只能实测确认（本审查已实测命中，见前置核验）。 |
| P2 | 部分实现 | HANDOFF「本次实现」：「`.gitignore`、协作文档及模板」（HANDOFF.md:24） | .gitignore | `.gitignore` 在基线与候选中完全一致，本次未改动，交接描述过宽；与 Standards 轴首条同一事实，两轴各自记录。 |
| P2 | 范围蔓延 | SPEC.md 被本变更追加「当前 Starlette TestClient 推荐 `httpx2`…」段（SPEC.md:43，基线无此段） | docs/collaboration/records/P0.1/SPEC.md:43 | 验收依据在审查对象内部被扩充。追加内容与实现一致且 SELF_CHECK.md 记录了改用动机，但该追加未经独立确认，验收时宜知情。 |
| P2 | 范围蔓延 | SPEC 未要求 | docs/collaboration/templates/*.md、README.md、CURRENT_STATE.md、KEI_PLATFORM_DESIGN.md 状态行 | 模板新增「未提交快照」字段及状态页更新；属 AGENTS.md 快照验收适配与交接纪律的合理延伸，无功能代码，可接受。 |
| P2 | 需运行时验证 | P01-02/P01-03「已有 Python 3.12 可按锁文件安装包」「静态检查、类型检查与接口测试通过」（SPEC.md:27-28） | scripts/backend.ps1:40-47 | 脚本强制 `sync --locked --python 3.12`、`UV_PYTHON_DOWNLOADS=never`，方向忠实；实际解释器 3.12.10 与四项检查真实通过需实测复跑（checks.log 为开发者自检证据，非本轮复跑）。 |
| P2 | 需运行时验证 | P01-04 至 P01-08（真实 HTTP 健康接口、OpenAPI 一致、只监听本机可停启、项目外可导入、验收对象可固定）（SPEC.md:29-33） | backend/src/kei/bootstrap.py、backend/src/kei/api/health.py、scripts/backend.ps1:49-55 | 静态层面实现忠实：uvicorn 真实进程、`--host 127.0.0.1` 硬编码、默认 `/docs` 与 `/openapi.json`、hatchling editable 安装、三份快照清单/元数据存在。状态码、Swagger 资源加载、重启行为、项目外导入与哈希一致性只能实测，本审查未执行。 |

静态确认符合项：src 布局 + hatchling + `create_app()` 应用工厂；`GET /api/v1/health` 契约以 `HealthStatus`（Literal 两字段）精确固化，无多余内容；全锁文件无弃用旧 `httpx`；E 盘缓存/TEMP/venv 约束落实；「不在本阶段」清单核实——diff 未出现前端/数据库/Agent/连接器目录、桩实现或空目录。

## 分轴结论与交接

- **Standards**：4 条 findings（1 条明确违规 + 3 条判断项，均 P2）。最严重：HANDOFF.md 将未变更的 `.gitignore` 误记为本阶段实现，一行可修正。无 P0/P1，不阻断。
- **Spec**：6 条 findings（需运行时验证 3、部分实现 1、范围蔓延 2，均 P2）。无「缺失」「实现错误」；spec 功能性要求在静态层面均有对应实现。无 P0/P1，不阻断。
- 测试证据引用：本审查为静态审查 + 哈希/忽略规则实测；未复跑 sync/check/serve，未做真实 HTTP 与 DSH `dsh-browser-cdp` 浏览器测试（P01-02 至 P01-07 运行时项记 not run），P01-05 浏览器交互部分记 blocked 待现场确认插件。开发者自检（SELF_CHECK.md 及 `E:\Codex存储\KEICurator-review\P0.1\evidence\`）未当作本轮独立复验。
- 需修复项：1 项文档修正（HANDOFF.md:24 `.gitignore` 描述，可随测试报告一并处理，属文档不动实现，不触发新候选）；其余为 P2 建议，由开发者酌情处理。
- 下一角色：测试链路（HANDOFF 步骤 2-3：sync/check/serve、真实 HTTP、DSH 浏览器验证）仍未由本会话执行，阶段保持 `awaiting_glm`，待测试报告（GLM_TEST_REPORT.md）完成后按 HANDOFF 步骤 6 决定 accepted/changes_requested。审查期间被审对象未变化，本报告对 candidate-01 持续有效；实现若修复需生成新候选并按影响复审。
- 未提交、未推送：本轮零提交，遵守用户「审查后不提交」要求。
