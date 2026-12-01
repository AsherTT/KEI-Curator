# M4.2a Deepseek 独立测试报告

> 只报告本轮真实执行结果。未运行、受阻和跳过分别列明；不把开发自检重标为独立验收，也不冒称 GLM。

## 测试对象与计划

- 任务／Spec 与验收条件：[M4.2a 官方来源固定快照与获取 Spec](spec.md) 的验收条件矩阵（真实来源、变化策略、网络边界、事务/许可、幂等/恢复、回归六面）；[交接单](handoff.md) 的可复验入口。
- 测试角色／实际运行模型：**Deepseek**（本 DSH 会话实际执行）。用户 2026-11-16 明确要在 GPT 交接后继续做“他最新需要评测的东西”，本步在 current-state 中为 `awaiting_glm`；GLM 未实际执行，本轮由 Deepseek 按[角色与交接](../../../collaboration/roles-and-workflow.md)执行同一验收矩阵并署名 Deepseek。**GLM 本步结果仍为 `not run`，不改写。**
- 是否参与该阶段开发：**否**（开发者为 GPT Codex 及同模型 High 子代理，见[自检](self-check.md)）。
- 分支／baseSHA／headSHA／暂存：`codex/m3-processing`；base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`；暂存为空；`git diff --check` 退出 0。
- 候选与固定对象：`E:/Codex存储/KEICurator-audits/M4.2a/candidate-01`。五份清单摘要与 `metadata.json` 声明**全部一致**（`manifest.json` `5fdf2453…`、`implementation-manifest.json` `85a9268c…`、`delta-from-baseline.json` `4389a05a…`、`change-manifest.json` `b844a51c…`、`developer-evidence/manifest.json` `74646579…`）；开工基线 `baseline-01/manifest.json` `8043a8f4…` 与声明一致。
- 逐文件校验（测试前与全部轮次结束后各一次，结果相同）：源树 **1060/1060** 通过（112,947,652 字节）；开发证据 **936/936** 通过；实现清单 **172/172** 与当前工作区逐字节一致（漂移 0）。证据目录内唯一未列入项是 `manifest.json` 自身，符合 `self_excluded` 设计。
- 复验脚本身份：候选 `developer-evidence/work/` 的 `run_checks.py`、`check_migration.py`、`check_schema.py`、`real_chain.py` 与工作区 `.tmp/m42a-20261116/` 现存副本 **SHA-256 逐一相同**，未修改脚本。
- 测试时间与环境：2026-11-16 14:12～14:27（Asia/Shanghai）；Windows；Python 3.12.10（`backend/.venv`，未安装新依赖）、Node 24.21.0、npm 11.19.0、PostgreSQL 18.6。
- 隔离目标：**127.0.0.1:55433 / `kei_curator_test`**（角色 `kei_m3_audit`，凭据沿用受控 pw 文件，不写入报告）。每轮首步断言 `current_database()='kei_curator_test' AND inet_server_port()=55433`。开工时该库 alembic 为 `0005_official_acquisition`、16 张表。
- 55432 业务库：本轮**只读尝试即失败**（`password authentication failed for user "kei_m3_audit"`，专用测试角色不具业务库权限），因此未读取、未修改；这不构成“业务库历史全程未动”的证明，见“证据边界”。
- 不在本轮范围：新增生产 UI（本步无）、DSH 浏览器流程（不适用）、HF/Roboflow、Dagster 调度、M3 解析语义环境重跑、同 URL 真实历史修订对。

## 执行记录

轮次名全部使用 `deepseek-*` 前缀，均为此前不存在的新目录；每轮 `execution.json` 记录命令、起止时间与退出码，日志已脱敏。

| 轮次 | 实际命令 | 结果 | 证据 |
|---|---|---|---|
| 目标确认（每轮首步） | `run_checks.py` 内置 `SELECT current_database(),inet_server_port()` 断言 | 4/4 轮 pass | `rounds/*/target.log` |
| `deepseek-targeted-001` | 迁移往返 + `pytest tests/test_official_acquisition.py` | **migration exit 0**（head→降 0004→重升，旧 M3/M4.1 表保留）；**31 passed / 0 failed / 0 skipped（25.39s）** | `rounds/deepseek-targeted-001/{migration.log,pytest.xml,pytest.log}` |
| `deepseek-full-001` | Ruff、`format --check`、mypy、ORM↔迁移对照、全量 pytest | 全部 exit 0：Ruff 通过、75 文件格式一致、36 源文件类型检查通过、ORM 列/类型/索引/FK/唯一约束及 M4 具名 CHECK 集合一致；**355 passed / 0 failed / 0 skipped（77.65s）** | `rounds/deepseek-full-001/*` |
| `deepseek-frontend-001` | 重导出 OpenAPI → 重生成 `schema.ts` → `npm run lint/test/build` | 6 步全部 exit 0；lint 通过、**单元 15 passed / 0 failed**、tsc 与 Vite build 完成（240ms）。重生成后的 `openapi.json` `b4641391…` 与 `schema.ts` `f27b4974…` **与候选冻结版本逐字节一致** | `rounds/deepseek-frontend-001/*` |
| `deepseek-real-001` | 2 个真实官方资源的检查/获取链路 | **exit 0，35 个具名 HTTP/CLI 步骤**（27 HTTP + 8 CLI）；`publication_events` 前后不变 | `rounds/deepseek-real-001/{real-ledger.json,responses/*}` |

四轮的 `source-before.json` 与 `source-after.json` **逐一相同**，即测试期间源码零漂移。

### 真实来源轮（`deepseek-real-001`）要点

| 资源 | 请求 URL | 实际字节 | SHA-256 | 头 | 结果 |
|---|---|---|---|---|---|
| `bpe-2025-summary` | `https://www.gov.uk/api/content/…statistical-release` | 93,502 | `6fb3e7bb…af0e6` | `ETag W/"6fb3e7bb…cdeec"`, `Last-Modified` 无 | 版本 `ready`，未发布 |
| `bpe-2025-table` | `https://assets.publishing.service.gov.uk/media/68dbccc9c487360cc70c9f4e/BPE_2025_detailed_tables.xlsx` | 634,622 | `223790df…78d7` | `ETag "68dbccc9-9aefe"`, `Last-Modified Tue, 30 Sep 2025 12:27:53 GMT` | 版本 `quarantined` |

每个资源实际检查两次：首次 `changed`、第二次 `unchanged` 且仍只有 1 个发现任务；HTTP 申请仅排队（`not_requested`→`queued`），生产 CLI `fetch` 后关联固定原件版本；重复申请与重复 CLI 均不新增版本或尝试。冻结副本字节 SHA 与快照 `content_sha256` 一致（已独立复算）。上游字节与 GPT 自检记录的探针 SHA 相同，说明本轮上游未变——这**不构成**历史修订实测。

### 独立探针（不属于开发者用例，均由本轮自行编写）

| 探针 | 覆盖 | 结果 |
|---|---|---|
| `probe-cli-http.json` | 生产路径：真实检查、未申请即 fetch、无 running 时 recover-fetch、HTTP 层 8 路并发 acquire、排队中幂等、成功后重复、未发布下载、未知 id | 13 步全通过。并发 8 请求全部 200、**仅 1 个尝试行**；重复 acquire/fetch 版本数与尝试数不变（1/1）；未申请 fetch 退出 1「请先申请获取固定任务」；`recover-fetch` 退出 1「没有需要恢复的执行中获取」；未知 id 退出 1「检查任务不存在/待获取任务不存在」；未发布下载 409 |
| `probe-retry-date.json` | `Retry-After` 为 **HTTP-date**（开发者用例只覆盖秒数/非法/缺失） | 冷却精确落为 `2030-01-02T03:04:05+00:00`（与头部一致）；期限内 HTTP retry **409**；`checkpoint=0`、`last_checked_at=null`、任务 0 |
| `probe-variation-boundaries.json` | 同 URL 同 ETag 改内容、旧任务重试、unchanged、压缩/206/超量/截断 | 同 ETag 改内容形成**新 revision + 新任务**（两任务 ETag 相同、revision 不同）；旧任务重试拿到**旧字节且 fetch 期间 0 次联网**；内容不变 `unchanged` 不新增任务；四类非法响应均 `failed` / `invalid_response` / 0 观察 / 0 任务 / checkpoint 0 |
| `probe-observation-errors.json` | 观察独立性、GET 只读 | 两次检查各自 `fetched_at`（2 个不同值）、`check_id` 不同而 revision 相同；GET 前后视图完全一致 |
| `probe-boundaries.json` | 受控资源清单、URL 校验拒绝面、CAS/版本一致性 | 仅 2 个受控 key、同 origin、host 精确、上限 10 MiB；8 类非法 URL（http/异 host/query/fragment/userinfo/非 443/反斜杠/空格）全部 `unsafe_redirect`；未知 key 解析为 None；4 条已获取任务全部满足 `revision=="sha256-"+快照摘要`、版本 SHA/字节与快照一致、`source_published_at` 为 null |
| `probe-snapshot-mismatch.json` | 存储快照被篡改（申请阶段） | 6 个场景**全部未导入任何版本**、`publication_events` 不变、无内部堆栈泄漏。归因分两档：形状仍合法的篡改 → **409「固定响应快照缺失或校验失败」**；破坏 pydantic 形状的篡改（路径型 filename、非法 SHA）→ **500 `Internal Server Error`**（受控兜底，无堆栈） |
| `probe-execute-attribution.json` | 存储快照被篡改（执行阶段） | `final_url`/`revision` 被改 → `failed` + `source_not_allowed`；`content_sha256` 语法破坏 → **未捕获 `ValidationError`**，尝试滞留 `running` |
| `probe-recovery-path.json` | 上一条的恢复收口 | 该行状态为 `running` 时 `recover-fetch` 退出 1（未捕获 `ValidationError`）；把快照修复为合法结构后 `recover-fetch` 成功置 `interrupted`、重新申请→`fetch` 成功、最终 1 个版本。**结论：可恢复，但需先修复损坏行** |

## 对 Spec 验收面的覆盖

按本轮实际执行的 JUnit 归类（`coverage-map.json`，脚本统计，未手工补数）：31 项新用例覆盖 14 个测试函数、**0 项未归类**，映射到真实来源 12、网络边界 17、事务/许可 7、幂等/恢复 4、变化策略 2（一个用例可覆盖多面，故分项和在 42 不在 31）。回归面由 `deepseek-full-001` 的 355 项与前端 15 项承担。

| Spec 验收面 | 本轮实际证据 | 判定 |
|---|---|---|
| 真实来源 | `deepseek-real-001` 两资源各两次检查 + 获取；JUnit `real_http_snapshot…` | pass |
| 变化策略 | 探针 `probe-variation-boundaries` + JUnit `same_url_and_etag…`、`failed_old_snapshot_retry…` | pass |
| 网络边界 | 探针压缩/206/超量/截断 + JUnit 11 项失败参数化 + 429 三项 + HTTP-date 探针 | pass |
| 事务/许可 | JUnit 许可撤销/导入期重验/CAS 损坏/坏 XLSX + 探针篡改不导入 | pass |
| 幂等/恢复 | JUnit 并发/真实子进程中断两种 + 探针 HTTP 层并发与重复 | pass |
| 回归 | 后端 355、前端 15、lint/format/mypy/ORM/构建/契约逐字节 | pass |

## 发现与判定

1. **存储快照形状被破坏时的错误归因不统一（新发现，非 Spec 明文要求，建议后续修正）。** `_view()`/`_validate()` 直接 `HttpSnapshot.model_validate(task.snapshot)`，未捕获 `ValidationError`。后果：HTTP 层返回受控 500（无堆栈泄漏，安全属性未被突破），CLI `recover-fetch` 直接退出 1 并打印 pydantic 堆栈。**影响面**：需要有人能写坏 `acquisition_tasks.snapshot`——本轮是通过测试脚本直写数据库模拟的；正常产品路径不会产生这种行（检查阶段总是写入已验证对象）。因此该问题**不在本轮验收失败项内**，记为边界发现，建议后续把该行的 `ValidationError` 归入 `snapshot_unavailable` 并让 `recover` 可收口。
2. **ETag/Last-Modified 未被当作内容哈希（确认实现符合 Spec）。** 同 ETag 改内容仍产生新 revision；`Last-Modified` 只进快照证据与 `upstream_updated_at`，`source_published_at` 四条全部为 null。
3. **XLSX 仍 `quarantined`、JSON `ready` 但均未发布**：`publication_events` 全程 0，未触发自动发布或自动加工。
4. **`connector_status=ready` 只表示静态配置匹配**：探针确认未知资源 key 解析为 None 且不联网（JUnit `uncontrolled_or_mismatched_profiles…` 亦断言 0 次请求）。

## 未覆盖与证据边界

- **GLM 本步仍为 `not run`。** 本报告是 Deepseek 执行，不能替代或改写 GLM 记录；若用户要求 GLM 复测，需另行实际执行。
- 未取得同一官方 URL 的真实历史修订对。变化策略由原创受控服务器 fixture 验证，**不称已发生上游修订**。本轮上游字节与开发自检相同，说明观察期内上游未变。
- 生产上游的限流/超时/5xx 未主动制造；受控服务器覆盖响应，不代表真实 GOV.UK 配额与可用性。
- 系统 DNS 解析不受 45 秒 HTTP watchdog 覆盖（Spec 已声明）；本轮未构造 DNS 卡死场景。
- 55432 业务库本轮未读取（测试角色无权限），不能据此证明“历史全程未动”；仅能证明本轮所有命令显式指向 55433，且源码无切换 55432 的路径（JUnit 目标断言每轮通过）。
- 未运行 DSH 浏览器链路：本步无新增生产页面，交接单已明确不适用。
- 探针中 `probe_snapshot_mismatch` 的 G 场景（`last_modified` 含 NUL）无法落库（PostgreSQL JSONB 拒绝 `\u0000`），已移除；该输入在正常路径下也不会由 `_header()` 产生（控制字符在解析期即被拒）。

## 产物与复现

- 证据目录（仓库外，E 盘）：`E:/Codex存储/KEICurator-audits/M4.2a/deepseek-evidence-20261116T062838Z`。**1237 文件 / 5,667,112 字节**，含四轮完整 `checks`、冻结响应字节、24 个探针脚本与结果；`manifest.json`（排除自身）SHA-256 `448ecffd99f2007d4aebf3c159a7a58e8a3d6418a31bdf5c50e379f2ae73bab6`。首版目录（1239 文件）因包含一份废弃草稿探针与 11 MB 的过程核对明细已整体删除重建，不保留其摘要。
- 秘密扫描：以实际 pw 值及其 URL 编码形式扫描全部 1237 文件，**0 命中**。
- 工作区复现位置：`.tmp/ds-m42a-20261116/`（`verify_candidate.py`、`coverage_map.py`、七个 `probe_*.py`、`real_round_db.py`、`freeze_evidence.py` 及各 JSON 结果）。
- 未提交、未推送、未合并、未部署；未进入 M4.2b。

## 交回

按交接单要求交 GPT 复核。本报告结论为**本步验收矩阵在 Deepseek 实测下通过**，附一条不阻塞的阶段外发现（第 1 条）与明确的证据边界；是否据此判定 M4.2a 通过并进入 M4.2b，由 GPT 按其复核职责裁定。
