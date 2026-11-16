# M3.1：GLM 独立测试报告

日期：2026-11-13（北京时间）。执行者：**GLM**（本次会话实际承担 GLM 测试职责；宿主未提供可核对的具体模型版本，故不虚构版本号）。状态：**通过，未发现阻断缺陷**。本报告不宣布阶段 accepted；最终技术复核仍由 GPT 执行。

## 身份与独立性

- 本轮实现由 GPT（Codex）开发并自检；本人**未参与 M3.1 开发**，故本次为对他人实现的独立测试，不是开发者自测。
- 按[角色与交接](../../../collaboration/roles-and-workflow.md)，小阶段测试不替代大阶段全量验收；本报告只覆盖 M3.1 这一小阶段的约定链路。
- 开发者自检见[self-check.md](self-check.md)，其数字不自动采信；本报告所有结论均来自本人实际执行。

## 固定对象与一致性核对

| 项目 | 实际结果 |
|---|---|
| 工作区 | `E:/Codex存储/KEICurator`，分支`codex/m3-processing` |
| baseSHA = headSHA | `9a3dd7f9f08a322c6bd2f081483fe492d214b70d`（`git rev-parse HEAD` 实测一致） |
| staged | 空（`git diff --cached` 无输出），与交接一致 |
| 未提交范围 | `git status --porcelain` 25 条：17 条 `M`、8 条 `??` |
| 候选 | `E:/Codex存储/KEICurator-audits/M3.1/candidate-01`，27 文件 / 243,897 字节 |
| metadata 冻结时间 | `2026-11-13T03:03:08.332773+08:00` |
| manifest SHA-256 | `e5383fb9edce2e622d80a532ad55927af10d7fe611bdcce3852229be4b797a95`，与 `metadata.json.manifestSha256` **一致** |
| 逐文件哈希 | 27 份全部核对：missing=0，mismatch=0 |
| 测试前工作区漂移 | **drift=0/27** |
| 测试后工作区漂移 | **drift=0/27**（后端 check、前端 check 及 5 个独立探针全部执行后复核） |
| 候选性质 | 相对基线的变更覆盖层，非完整源码仓；本报告按此限定，不声称为全仓哈希 |

## 环境

Windows；PowerShell 7；Python 3.12（`backend/.venv`）；PostgreSQL 18.6 @ `127.0.0.1:55432`；Node.js 24.21.0。数据库**只用 `kei_curator_test`**；业务库 `kei_curator` 未连接、未迁移、未重置。本轮未启动常驻前端服务，未使用浏览器/DSH。

隔离方式：独立 uvicorn 进程监听 `127.0.0.1:8012`（`kei.bootstrap:create_app`），`KEI_STORAGE_ROOT` 指向 `evidence/glm/objects`，迁移只对测试库执行到 head 并 TRUNCATE 测试库业务表。

## 执行记录

| 检查 | 实际命令/方式 | 结果 | 证据 |
|---|---|---|---|
| 后端全量 | `./scripts/backend.ps1 check` | **pass**：ruff check 通过、ruff format 31 文件已格式化、mypy strict 21 源文件无问题、**pytest 143 passed**（17.66s） | `backend-check.log` |
| 前端全量 | `./scripts/frontend.ps1 check` | **pass**：oxlint 53 文件 0 警告 0 错误、单元 **15/15**、`tsc --noEmit` 与生产构建通过 | `frontend-check.log` |
| 独立探针 A：纵向链路与幂等 | `glm_probe_m31.py`（真实 HTTP + 真实 worker 子进程） | **33/33 pass** | `probe-run.log`、`glm-probe-results.json` |
| 独立探针 B：进程中断与恢复 | `glm_probe_interrupt.py`（真实持锁进程被 kill） | **11/11 pass** | `interrupt-run.log`、`glm-interrupt-results.json` |
| 独立探针 C：迁移升降级 | `glm_probe_migration.py` | **6/6 pass** | `migration-run.log`、`glm-migration-results.json` |
| 独立探针 D：边界与并发执行 | `glm_probe_edges.py` | **7/7 pass** | `edges-run.log`、`glm-edges-results.json` |
| 独立探针 E：execute 异常路径定向复验 | `glm_probe_targeted.py` | **8/8 pass** | `targeted-run.log`、`glm-targeted-results.json` |

计数单位：pytest 143 例、前端单元 15 例、探针断言 65 条（33+11+6+7+8），**互不相加**。

**计划总数 143+15+65 = 223；pass 223；fail 0；blocked 0；skipped 0；not run 0。**

## 覆盖映射（Spec 矩阵 → 实测）

| Spec 验收面 | 本人实际覆盖 | 结论 |
|---|---|---|
| 纵向链路 | 固定输入 → HTTP 入队（确认返回 `queued` 且无产物）→ 独立 CLI 进程执行 → 两份 JSON 产物；核对字节、SHA-256、`run_id`/`attempt_id`/`version_id` 血缘、`semantic_status=not_evaluated`、`integrity_status=passed`、`rule_version=m3-integrity-1`、`include_filename` 生效、`elapsed_ms`/`input_bytes` 实测值 | pass |
| 幂等与并发 | 同键同请求返回同一运行；同键不同请求 409；不同配置新键产生新运行且 `config_sha256` 不同；未知配置 422；非法幂等键 422；不存在版本 404；6 线程并发同键只产生 1 个运行；**4 个真实 worker 进程并发执行同一 run 只有 1 个成功**，尝试数仍为 1、产物仍为 2 | pass |
| 失败与恢复 | 原件损坏 → `failed` + `input_integrity_error`，无产物；修复后 retry → 新尝试成功、旧失败保留；存储不可写（把 `staging` 换成普通文件）→ `failed` + `artifact_write_failed`，无产物；**真实持锁 worker 进程被 kill 后**：retry/recover/另一个 execute 全部 409「已有执行者持有该加工运行」，kill 后记录仍为 `running`，`recover` 记 `interrupted` + `worker_interrupted`，再 retry → 新 CLI 执行成功，中断尝试保持不变 | pass |
| 历史保留 | 新坏输入/坏运行不影响旧成功记录；成功运行重复执行不新增尝试、不改产物；成功运行请求 retry 不新增尝试 | pass |
| 输出缺失 | 删除派生产物后 `available=false` + `availability_error`，历史 `succeeded` 与输入快照仍可读；恢复文件后重新 `available=true` | pass |
| 业务门禁 | 独立 SQL 连接直接数 `publication_events`：发布前 0 → 发布后 1 → **加工完成后仍为 1**；许可撤销后原件下载 409，加工历史仍可读；`/processing-runs/{id}/artifacts` 返回 404（无派生下载入口）；未发布/无许可输入可内部核验成功但下载仍 409 | pass |
| 持久化与迁移 | 降级到 `0001_catalog` 后三张加工表消失；升级到 head 后恢复；**ORM 列与迁移实际列完全一致**（三表 0 差异）；3 个唯一约束与 4 个检查约束实际存在 | pass |
| 回归 | 后端 143（含既有 128 回归与 Alembic 升降级）、前端 15 + lint/type/build；`frontend/openapi.json` 路径集合与运行中应用**完全一致**（only_live=[] only_snapshot=[]）；加工相关 4 个操作齐全 | pass |

## 定向复验（读代码后主动加测）

| 疑点 | 实测结论 |
|---|---|
| `execute()` 失败路径 `session.rollback()` 后用同一 session 重开事务，`attempt` 是否仍能正确写回 | 状态、`error_code`、`error_message`、`quality_report`、`resources.elapsed_ms` **全部正确写回同一尝试**，未误写新行（尝试数仍为 1、编号 1） |
| 成功路径 `_run(lock=True)` 在已持锁事务内再次加锁是否自锁/死锁 | 未死锁，成功完成并写入 2 份产物，`elapsed_ms=11` |
| 配置摘要被篡改（DB 层直接改 `config`）后是否被拦 | 拒绝执行，`processor_unavailable`，消息「加工配置摘要不一致。」 |
| 规则版本被篡改后是否被拦 | 拒绝执行，`processor_unavailable` |
| `failed` 尝试能否直接被再次 `execute` | 正确返回 409「任务未排队，请先恢复或请求重试」，必须显式 retry |

## 探针自身缺陷（如实记录，不计为产品缺陷）

执行中出现 2 次失败，经复现确认**均为本人探针缺陷**，非产品缺陷：

1. `glm_probe_edges.py` 首轮把「加工入口数」按 OpenAPI **path** 计数，而 OpenAPI 将同路径的 GET/POST 合并在一个 path item 内，故得 3 而非 4。改为按 HTTP 方法计数后为 4/4。产品侧 4 个操作自始齐全。
2. `glm_probe_targeted.py` 首轮在 `failed` 尝试上直接再执行 worker，得到 rc=1。单独复现确认为产品**正确**行为（409 需先 retry），探针漏了 retry 步骤。补上后通过。

两次失败日志均保留（`edges-run.log` 首轮、`targeted-run.log` 首轮），不删改。

## 未覆盖与限制

- 未执行 PDF/OCR/XLSX/COCO/YOLO 解析验证——本步处理器仅 `input-manifest`，Spec 明确不含语义解析，此项属 M3.2～M3.4。
- 未做性能/容量/吞吐验收；只记录实测 `elapsed_ms`，不据此宣称性能指标。
- 未验证派生发布与下载（本步无此入口，属后续步骤）。
- 未验证并发**建任务**与并发**执行**在同一时刻叠加的极端组合（分别各测一轮）。
- 未验证数据库崩溃/断电场景；只验证了进程被 kill 的恢复路径。
- 未验证多实例部署下 advisory lock 的跨进程行为（本机单机验证）。
- 未做浏览器/DSH 测试：本步无新增前端页面，既有页面未受影响（OpenAPI 与生成类型一致性已核对）。
- 记录级限制：`api-8012.log` 因服务仍在写入，未纳入证据哈希清单。

## 结论与交接

- 对 M3.1 小阶段验收条件的结论：**通过**，223/223 实测通过，0 失败，未发现阻断缺陷。
- 剩余风险：数据库记录提交前崩溃可能留下未被引用的 blob 对象（开发者已在自检中说明，本轮未验证垃圾回收，属已知未实现项）；advisory lock 仅在单机单实例验证。
- 建议（非阻断，供 GPT 裁定）：`execute()` 中成功路径与失败路径都在已持锁事务内再次 `_run(lock=True)`，当前不死锁但语义上重复加锁；若后续改为共享连接池需重新评估。
- 证据：`E:/Codex存储/KEICurator-audits/M3.1/evidence/glm/`，`manifest.json` 登记 19 份文件的字节与 SHA-256。
- 下一角色：GPT 按[角色规则](../../../collaboration/roles-and-workflow.md#gpt-独立复核)核对本报告与证据；通过前不开发 M3.2、不提交本步代码、不推送。本人未提交、未 push、未部署。
