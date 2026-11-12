# M1 双轴代码审查报告（GLM）

> 依据 [.agents/skills/code-review/SKILL.md](../../../../.agents/skills/code-review/SKILL.md) 与 [报告模板](../../../collaboration/templates/code-review.md)。审查结论不替代运行测试；Standards 与 Spec 两轴分别报告，未合并或重排 findings。本审查为**基线提交与未提交候选快照审查**（无 headSHA，按项目未提交验收规则适配，未声称执行三点 diff）。

## 范围与前置核验

- 审查角色／模型／时间：GLM 审查职责，由用户本次直接调用本会话执行；实际模型 zcode-start-plan/GLM-5.3-Flash（DSH）；2026-11-09 03:08–03:25（北京时间）。两轴由同会话两个并行独立子代理执行（技能规定机制），findings 由主审查逐条对照工作区代码核实。
- 任务／分支／工作目录：M1 本地数据资产闭环；分支 main；`E:\Codex存储\KEICurator`。
- 固定点及来源：baseSHA=`93b0bd10612d554d6ed45c72fd47423d7917a236`（P0.1 首次提交）；headSHA 不存在（M1 为未提交候选，`git rev-parse HEAD` = 93b0bd1，无新提交）。
- 实际 diff 命令与结果：`git diff --no-index -- 'E:\Codex存储\KEICurator-review\M1\baseline' 'E:\Codex存储\KEICurator-review\M1\candidate-01'`，退出码 1（有差异，预期）；29 个文件，+2273/−20（uv.lock 373 行为生成文件，已整体核对锁定版本与 pyproject 声明一致）。diff 全文证据：`E:\Codex存储\KEICurator-review\M1\evidence\review-diff-baseline-to-candidate-01.patch`（208,294 字节）。
- 提交列表：基线单提交 `93b0bd1 feat(后端): 建立运行底座与阶段协作规范`；候选无新提交。
- dirty 状态：`git status --short` 与 candidate-01-metadata.json 的 git_status 记录逐行一致（8 M + 13 新增路径）；测试期间（本报告的测试轮）实现哈希 57/57 零漂移，HEAD 未变。
- 候选完整性：candidate-01 清单 57 文件与工作区逐文件 SHA-256 一致，清单外 Git 可见文件 0。

## 依据与执行

- Spec 来源：[SPEC.md](spec.md)（用户价值、关键契约 10 条、验收矩阵、不在本阶段清单、开源复用约定），辅以 [HANDOFF.md](handoff.md) 与 [backend/README.md](../../../../backend/README.md) 契约细节。
- Standards 来源：[AGENTS.md](../../../../AGENTS.md)、[ROLES_AND_WORKFLOW.md](../../../collaboration/roles-and-workflow.md)（未提交验收与报告真实性）、[KEI_PLATFORM_DESIGN.md](../../../architecture/platform-design.md) §12 目录分层与依赖边界 8 条规则。无 CODING_STANDARDS.md / CONTRIBUTING.md。
- Smell baseline 全文已随技能原文提供给 Standards 子代理；仓库标准优先，smell 均为判断项。
- 工具强制项（Ruff lint/format、mypy strict、pytest 41 项，GLM 测试轮已复跑通过）不重复报告。
- 两个子代理均获得完整 diff 命令、patch 证据路径与来源文件清单，并行独立执行；主审查对每条 finding 逐一读取对应源文件核实行号与内容后收录，未跨轴合并。

## Standards

状态：完成。

| 严重性 | 类型（明确违规／判断项） | 文件与行号 | 标准出处或 smell | 发现、影响与证据 |
| --- | --- | --- | --- | --- |
| P2 | 判断项（possible Duplicated Code） | backend/src/kei/contracts/catalog.py:33、51 | smell baseline | `approval_requires_license` 校验器在 SourceInput 与 SourceApproval 逐字重复；DB CheckConstraint（database.py:31-35）为第三份，跨层防御可接受。建议抽共享 mixin。 |
| P2 | 判断项（possible Duplicated Code） | backend/src/kei/api/catalog.py:89,98 与 backend/src/kei/modules/catalog.py:167,169 | smell baseline | 上传限额规则两次（API 流式 413 / 模块 413）、幂等键格式规则两次（Header pattern `^[A-Za-z0-9._:-]+$` 与 `re.fullmatch(r"[A-Za-z0-9._:-]{1,128}")`）。跨层复检有防御价值，但格式/文案应收敛为单一常量防漂移。 |
| P2 | 判断项 | backend/src/kei/modules/catalog.py:9-10,37-41 | KEI_PLATFORM_DESIGN §12 依赖边界规则 4（具体 SDK、数据库留适配边界） | 业务模块直接持有 `sessionmaker[Session]` 并内联 `select(...).with_for_update()`。M1 单入口下符合规则 7"优先同仓单一业务实现"，可接受；M2 加入 Agent/Pipeline 消费者前需引入 repository seam，否则规则 1（API/Agent/Pipeline 调用同一份业务服务）会绑定 SQLAlchemy。 |
| P2 | 判断项（possible Repeated Switches，轻度） | backend/src/kei/modules/catalog.py:143-147,247-258,276-278,293-296 | smell baseline | 发布状态推导分散于 `_view`（按 `_last_event.action`）、`latest_published`（action 子查询）、`publish`（withdrawn 门禁）、`withdraw` 四处；集中为单一状态推导可降不一致风险。 |
| P2 | 判断项（possible Data Clumps） | backend/src/kei/modules/catalog.py:56,90,227 等 | smell baseline | `limit/offset` 成对出现于三个 list 方法及 API 端点，可包一个分页类型。 |
| P2 | 判断项（possible Speculative Generality，轻度） | backend/src/kei/adapters/blobs.py:19-23 | smell baseline | `path_for` 中 64 位 hex 正则与 `is_relative_to` 双重防护，后者对内部生成的 digest 冗余；保留无害，注明非需求驱动即可。 |
| P2 | 判断项（possible Primitive Obsession） | backend/src/kei/adapters/database.py:55,85 与 backend/src/kei/modules/catalog.py:160 | smell baseline | kind/quality_status 裸字符串入库（靠 CheckConstraint 兜底），`_view` 中 `cast(VersionStatus, status)` 承认类型非静态保证；AssetKind/VersionStatus 可换共享 Enum type。 |

正向确认（主审查与子代理共同核实）：

- 依赖边界规则 1/2/6/7 符合：API 经 `CatalogDep` 调唯一业务服务；processing/quality.py 只返回 QualityReport 不发布，modules 决定发布/撤回/下载；未创建 pipelines/agents/connectors/retrieval 空层（符合"目录按功能实际出现再创建"）；API 端点纯委托系文档要求分层，不构成 Middle Man。
- E 盘落盘（AGENTS.md 第 3 条）符合：settings.py 强制 storage_root 在 `E:/Codex存储` 内；backend.ps1/postgres.ps1 将 TEMP、uv 缓存重定向至 `E:\Codex存储\工具缓存`（子代理读实际文件确认）；数据库集群/凭据/原件/日志均在 E 盘。
- 凭据不进 Git/报告符合：密码仅落 KEICurator-data/config；仓库内默认连接串无密码；conftest 用 SecretStr 且硬性限定 `kei_curator_test`。
- 报告真实性（ROLES_AND_WORKFLOW）符合：SELF_CHECK/HANDOFF 明确区分已执行与 not run，未冒称跨模型验收。
- Mysterious Name / Message Chains / Refused Bequest / Shotgun Surgery / Divergent Change 未发现实质问题。

## Spec

状态：完成。

| 严重性 | 类型（缺失／部分实现／范围蔓延／实现错误／需注意） | Spec 原句与位置 | 文件与行号 | 发现、影响与证据 |
| --- | --- | --- | --- | --- |
| P2 | 需注意（spec 偏差，偏差方向保守） | SPEC.md:26「图片确为 PNG/JPEG、能完整解码、像素数不超过 2,000 万」 | backend/src/kei/processing/quality.py:116-119 | 额外要求 PNG 字节恰以 IEND 结束块结尾；带尾部附加数据但可完整解码的 PNG 会被隔离。spec 未禁止尾部数据。注：SELF_CHECK.md:22 记录这是修复"只 load() 会接纳缺尾 PNG"实测缺陷后的有意加固，属有据可查的偏差而非疏忽；建议 spec 补记该规则或放宽实现。 |
| P2 | 需注意 | SPEC.md:28「撤回版本不提供下载」及撤回不能再发布语义 | backend/src/kei/modules/catalog.py:275-278 | `publish` 先 `blobs.verify` 后查撤回事件：撤回版本若文件损坏返回 503 而非 409"撤回版本不能再次发布"，错误语义混叠，无功能危害。 |
| P2 | 需注意（解释差异，建议开发者确认预期） | SPEC.md:28「来源取消批准时也停止下载」 | backend/src/kei/modules/catalog.py:244-246 | 来源未批准/被撤销时 `latest_published` 整体 404（"没有当前允许交付的已发布版本。"），而非返回 `download_allowed=false` 的已发布版本；`GET /versions/{id}` 仍可见。GLM 测试轮实测行为与此一致（glm-http-matrix.json g3_latest_after_withdraw）。可辩护；需确认预期并写入契约。 |
| P2 | 需注意 | SPEC.md:26-27「无效文件保存为 quarantined 版本并提供检查原因」 | backend/src/kei/processing/quality.py:96-141 | 超 Pillow 内部上限（约 8900 万像素）的图在 open 阶段即抛 DecompressionBombWarning/Error，被统一归入 `image.decode` 失败，"像素超限"原因丢失；总体仍正确判失败。2,000 万像素以内的超限图有专门的 `image.pixels` 检查项（quality.py:100-110）。 |
| P2 | 范围蔓延（轻微，可接受） | SPEC.md:9-11 未要求 | contracts/catalog.py:26-28、api/catalog.py:28-29,141-143 等 | `usage_notes`/`origin_url` 字段、分页 limit/offset、QualityReport.rule_version/scope、`X-Content-Type-Options: nosniff` 均为登记/交付最小附属；未触碰"不在本阶段"清单任何禁项（无 PDF/OCR/自动清理/RAG/Agent 等）。 |
| P2 | 需注意 | SPEC.md:29「下载前核对哈希，损坏文件不作为成功数据返回」 | backend/src/kei/adapters/blobs.py:26-35 与 api/catalog.py:133-144 | `verify` 与 FileResponse 流式发送间存在理论 TOCTOU 窗口。spec 字面"下载前核对哈希"已满足；本机单用户场景风险低。 |
| P2 | 需注意 | SPEC.md:22「批准使用须显式填写许可」 | backend/src/kei/adapters/database.py:31-35 | DB 约束只要求 `license_name IS NOT NULL`，空串可通过 DB 层；API 层 `str_strip_whitespace`+`min_length=1` 拦截、`_source_allowed` 门禁要求非空白（modules/catalog.py:132-135），应用行为正确，纵深防御略薄。 |

静态确认符合项（子代理逐条对照 spec 原句核实）：

- 许可契约完整：`approved_for_use` 默认 false、批准须显式许可（Pydantic 校验器 + DB 约束双保险）、撤销即停下载（`download_allowed` 与 `latest_published` 双门禁）。
- 幂等三态精确：`request_digest` 覆盖内容哈希+全部元数据（modules/catalog.py:181-183）；同键同请求→同版本、同键异请求→409、新键→新版本；文件按哈希经 `os.link` 原子不覆盖复用（blobs.py:59-65）。GLM 测试轮实测一致。
- 版本序号在资产 `FOR UPDATE` 锁内生成（modules/catalog.py:186-204），有并发测试（test_catalog.py:241）。
- "先文件后数据库"顺序正确：staging+fsync+原子链接先行（blobs.py:43-65），DB 失败仅留未引用文件；发布/下载前均 `blobs.verify`，无半成品发布暴露。测试覆盖 storage_failure_does_not_register_a_version。
- 质检范围与 spec 逐条对应（UTF-8-sig 可解码非空、CSV 表头非空不重复/列数一致/有数据行、PNG/JPEG 完整解码、≤2,000 万像素），报告附逐项 code/detail 与 scope 声明，不声称语义正确。
- 12 个端点与 README 契约一致；下载按 version_id 定位、返回 `X-Content-SHA256`、不接受磁盘路径；文件名校验禁止路径分隔符/控制字符（contracts/catalog.py:73-78，GLM 实测 422）。
- 复用 SQLAlchemy/Alembic/Pillow，未自造 ORM/迁移器；迁移 upgrade/downgrade 与模型一致性有测试（test_migration_roundtrip_matches_models）；PostgreSQL 18.6 EDB 二进制、凭据生成于 E 盘 config 且 icacls 收紧、不进 Git。
- 无"不包含"清单越界实现，无虚假实现或空目录。

## 分轴结论与交接

- **Standards**：7 条 findings（全部判断项 P2），无硬性违规、无 P0/P1。最严重：modules 层对 SQLAlchemy 的直接依赖（M2 前需 repository seam）与跨层重复的限额/幂等键规则。Standards 轴不构成验收阻塞；采纳时对照"不为消除报告条数而过度封装"原则（AGENTS.md 第 5 条最小实现）。
- **Spec**：7 条 findings（需注意 5、范围蔓延 1、其中 #1 为最具体的 spec 偏差），无缺失/部分实现/实现错误，无 P0/P1。最具体偏差：PNG 尾部 IEND 检查严于 spec（有 SELF_CHECK 记录的实测依据，方向保守）。#3（latest_published 对未批准来源整体 404）建议开发者确认预期并写入契约文档。
- 测试证据引用：本审查与 [GLM_TEST_REPORT.md](glm-test-report.md) 同轮完成；41 项 pytest、5 组 HTTP 矩阵、数据库停启持久化、DSH dsh-browser-cdp 浏览器 10 场景全部 pass（证据 `E:\Codex存储\KEICurator-review\M1\evidence\glm-run\`，清单 `E:\Codex存储\KEICurator-review\M1\glm-run-manifest.json`）。测试前后实现哈希 57/57 零漂移。
- 需修复项：无阻断项。建议开发者（GPT 复核时）决策：① Spec #1/#3 是改实现还是补 spec 契约文字；② Standards #2 幂等键/限额规则收敛为单一常量；③ Standards #3 在 M2 前规划 repository seam。均为 P2，可延后至下阶段处理。
- 下一角色：GPT 独立复核本报告与测试报告（逐条核对证据、按需复现），复核通过后决定 M1 状态与提交授权。审查与测试期间未做任何 commit/push。

## 并发情况补记（审查完成后发现）

本审查收尾时发现另一 GPT（Codex）会话在等待验收期间完成了规划文档补充（见 [PLANNING_UPDATE.md](planning-update.md)），冻结了 `candidate-02`。核实结果：

- **实现零变化**：candidate-01 与 candidate-02 的 backend/迁移/测试/依赖锁/脚本逐文件哈希一致（规划会话 metadata 记录 27 个实现文件未变、`only_markdown_changed: true`）；本轮独立核对 candidate-02 清单 59/59 与工作区一致，清单外仅有 GLM_TEST_REPORT.md 与本报告两份验收记录（符合该会话"报告清单外单独追踪"的约定）。
- **审查对象仍然有效**：本报告与测试报告的被测对象均为 candidate-01（测试轮开始时核对 57/57，测试后复核 57/57 零漂移；candidate-02 冻结于 2026-11-09 03:21:01+08:00，晚于测试结束与本审查 diff 生成）。交接单更新后把审查 diff 命令指向 candidate-02；实现部分两候选相同，本报告结论对两者同时成立。candidate-01→candidate-02 的 10 个 Markdown 文档差异属规划文档变更，由该会话自行记录，GPT 复核时另审查（PLANNING_UPDATE.md 已列明此要求），不影响本报告 Standards/Spec 两轴 findings。
- 本报告引用的 Standards 文件（AGENTS.md、ROLES_AND_WORKFLOW.md 等）在审查子代理读取后被子代理会话追加了路线指针类小节；核心约定（最小实现、E 盘、依赖边界、报告真实性）未变，findings 不受影响。
