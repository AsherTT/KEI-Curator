# H6 存储恢复演练：独立实测报告（DeepSeek）

2026-11-20，DeepSeek（`workbuddy/deepseek-v4.1-flash`，原生 DSH 会话 `e5ac10a2-b7a1-4108-95c7-37bfb7d1b89a`，本会话 root lead）。对象：[H6 存储恢复演练交接](h6-storage-restore-handoff.md)，候选 `H6/storage-restore-01`，开发自检由 GPT-6.2-Sol 完成，本会话未参与该脚本开发，可占独立实测栏。浏览器验收**不适用**：本轮只验证运维恢复与既有 API 行为，产品代码与 UI 均未变更（`changed_product_files` 为空）。

## 结论

**复跑通过。** 两轮独立演练均 exit 0，固定清单零漂移，H4 冻结源 192/192 未变，`public` 16 张表（含 `alembic_version`）在我自己的前后指纹中完全一致，测试实例已停回离线。

| 项 | 结果 |
|---|---|
| 候选清单核对 | **passed** — `manifest.json` 24/24 成员 SHA-256 匹配，3 项前序引用（H4 源清单、H4 验收、H5 验收）摘要匹配 |
| 冻结源与运行依赖 | **passed** — H4 `candidate-03/source` 192/192 匹配；`workspace-03` 运行副本同为 192/192 匹配 |
| 元数据备份与空 schema 恢复 | **passed** — `pg_dump`/`pg_restore` 均 exit 0，15 张表行数与排序后行内容摘要逐项一致 |
| CAS 备份与还原 | **passed** — 6 对象 / 9,134 B；每个对象的内容 SHA-256 等于其 CAS 路径摘要，字节数等于清单记录 |
| 未引用对象与暂存文件 | **passed** — 两个 fixture 摘要均不在备份清单内；scratch 目录演练后不残留 |
| 四个下载状态 | **passed** — 仅元数据 409、CAS 补齐后 v1 200/4,220 B、损坏 ZIP 409、已撤回 v2 409 |
| 隔离与收尾 | **passed** — 临时 schema 0 残留、advisory 锁 0、public 指纹不变、取得新租约后停回离线 |
| 静态检查 | **passed** — 对冻结脚本独立执行 `ruff check` 与 `ruff format --check` 均 exit 0 |
| 负例守卫 | **passed** — 缺 `KEI_TEST_ENV_FILE`、指向 `candidate-01`、指向目录外三种输入均在写库前 exit 1 |

## 一、固定对象与前置

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 候选清单 | `.tmp/project-hardening-h6/candidate-01/manifest.json`，SHA-256 `8cd88fa8d50768d65d935a860c6e6c620e70f470fc7e69eaffd378879fe527fc` |
| 冻结脚本 | `.tmp/project-hardening-h6/candidate-01/restore-drill.py`，SHA-256 `334fe0ae6f6b1931542a5f92458d8448fc414fe1f363962ed4081ba0db9e2246` |
| 被测实例 | `127.0.0.1:55433/kei_curator_test`，角色 `kei_m3_audit` |
| 实例身份 | 离线 `pg_controldata` 与在线 `pg_control_system()` 双向核实 `7708048035022225280`；数据库注释 `KEICurator disposable test database v1` |
| 配置 | `KEI_TEST_ENV_FILE` 指向 `.tmp/project-hardening-h4/workspace-03/.tmp/test-database.env`（按交接原文） |
| Python | `workspace-03/backend/.venv`，Python 3.12.10 |
| 55432 | 全程未监听、未触碰 |

启动方式：实例离线时先用 `pg_controldata` 只读核实 system identifier 与「已关闭」状态，再用已实测的 `pg_ctl -o "-h 127.0.0.1 -p 55433"` 回环方式启动（首次以 `-Wait` 方式调用会阻塞宿主，改以无等待 + 端口轮询确认就绪，属承载方式差异，不影响被测实现）。连入后只读复核 `current_database/inet_server_port/current_user`、system identifier、数据库注释、`h5_*/h6_*` 残留 schema 与其他会话数，全部符合预期后才写库。

## 二、两轮独立演练

两轮使用互不相同的新运行目录、租约与合成数据，验证同一套断言可重复成立。

| 项 | 第 1 轮 `glm-39e64f824abc4bef8bec7371b598dc97` | 第 2 轮 `glm-5ba4325c815e4e5e88b5d1752c712fb5` | 开发自检 `dev-run-01` |
|---|---|---|---|
| 进程退出码 | 0 | 0 | 0 |
| 临时 schema | `h6_restore_d55aef8222f9` | `h6_restore_c137e84721ce` | `h6_restore_b01917690aba` |
| 合成原 schema | `h6_source_d55aef8222f9` | `h6_source_c137e84721ce` | `h6_source_b01917690aba` |
| dump SHA-256 | `b6d06feb…` | `e0985c1e…` | `956ce4ee…` |
| CAS 对象 / 字节 | 6 / 9,134 | 6 / 9,134 | 6 / 9,134 |
| 资产 ID | `99008c00…`（与开发期不同） | 另一新值 | `cca2fbdc…` |
| 仅元数据下载 | 409 | 409 | 409 |
| CAS 补齐后 v1 | 200 / 4,220 B | 200 / 4,220 B | 200 / 4,220 B |
| 损坏 ZIP 下载 | 409 | 409 | 409 |
| 已撤回 v2 下载 | 409 | 409 | 409 |
| schema / scratch 清理 | 是 / 是 | 是 / 是 | 是 / 是 |
| public 指纹不变 | 是（15 表） | 是（15 表） | 是（15 表） |
| 新租约 | `54e27ac7…` | `271e5532…` | `34c99af8…` |

每轮产物 schema、dump 摘要与资产 ID 均不同，说明是真正的新一轮演练，而不是复用上一轮备份。三轮的 `cas_count/cas_bytes`、四种下载状态与成员构成完全一致。

## 三、我的独立核验（不依赖脚本自身断言）

1. **dump 真实可还原**：用 `pg_restore --list` 读出 TOC 114 行、15 条 `TABLE DATA` 条目，表名与 15 张 ORM 表逐一对应；再用 `pg_restore --data-only --file` 导出 SQL 24,003 B，在其中直接检出 v1 发布 ID、v2 发布 ID、v1 ZIP 摘要、撤回理由 `H6 合成样本撤回记录` 与资产 ID，证明备份里确有业务行而非空壳。
2. **dump 摘要与清单一致**：`metadata.dump` 实测 SHA-256 等于同轮 `backup/manifest.json` 的 `metadata_sha256`。
3. **CAS 自洽**：6 个对象逐一验证「内容 SHA-256 == 路径摘要」且「字节数 == 清单记录」。这是脚本 `BlobStore.verify` 之外的独立复算，两轮均 6/6 通过。
4. **排除范围正确**：`H6 unreferenced fixture` 与 `H6 staging fixture` 的摘要均不在任一轮备份清单中；两轮 run 目录均无 `scratch-*` 残留。
5. **public 指纹比脚本更严**：脚本比的是 15 张 ORM 表；我用 `pg_tables` 枚举出 16 张（多出 `alembic_version`，当前值 `0006_roboflow_export_state`），在两轮演练全部结束后独立重算，16 张表行数与行内容摘要**零漂移**。
6. **ZIP 可解析**：直接打开 v1 交付 ZIP，成员为 `manifest.json`(3,166 B)、`artifacts/annotation-quality.json`(528 B)、`artifacts/detection-dataset.json`(120 B)，与 `result.json` 记录的成员列表一致。
7. **零痕迹**：两轮结束后 `h5_*/h6_*` schema 为 `(none)`、同库其他会话 0、advisory 锁 0；`git status` 相对 H6 开发基线只多出被复核的交接文档本身；候选 24/24、H4 源 192/192 复核后仍零漂移。

## 四、失败路径

对同一冻结脚本执行三个负例，均在建立数据库连接或创建运行目录之前退出，事后无 schema 与其他残留：

| 负例 | 输出 | 退出码 |
|---|---|---|
| 未设置 `KEI_TEST_ENV_FILE` | `Point KEI_TEST_ENV_FILE at the verified test fixture configuration.` | 1 |
| 运行目录指向 `candidate-01` | `Use a new run directory directly under project-hardening-h6.` | 1 |
| 运行目录落在 `project-hardening-h6` 之外 | 同上 | 1 |

## 五、未覆盖与需要说明的边界

- **`alembic_version` 不在演练范围内**：演练 schema 由 `Base.metadata.create_all` 建立，只含 15 张 ORM 表，迁移版本行位于 `public` 且被有意保持不动。因此「成对恢复」尚未验证「恢复到新库后 alembic 版本行是否一并回填」，这属于真实跨机恢复的前置条件，建议在 M7 目标环境验证时显式纳入。
- **在线写入时的跨系统快照协调未测**：本轮备份前结束写入，未覆盖备份期间仍有写入的并发场景。
- **源权限与角色恢复未测**：`--no-owner --no-privileges` 的取舍未做权限回归。
- **真实 Roboflow 获取快照、异机恢复、规模与时序**均未测；当前是本机演练。
- **`git diff --check` 报 3 处尾随空格**，位于 `backend/src/kei/processing/documents.py`（第 60/61/96 行）。该文件在 H6 开发基线与复核后均为 ` M`（既有未提交改动，非 H6 引入），按「保留他人改动」原则未处理，仅记录。
- **停库前的一次查询口径差异**：我在停库前用未加 `datname` 过滤的语句统计到 8 个会话，而此前按 `datname=current_database()` 过滤均为 0。差异来自过滤范围（全集群 vs 本库），本库在演练前后均为 0 会话；实例随后已按要求停回离线，该集群级计数未能复测。

## 六、角色与门禁

- 开发者为 GPT（`gpt-6.2-sol`，会话 `01a1ef29-1b07-7630-be27-74f61da1aa81`），本会话为 DeepSeek，不属同一模型家族，独立性成立。
- 但当前状态门禁的 `tester_family` 为 `glm`，且 `replacement_authorization` 为空。**本次是用户口头要求「继续测试」下的 DeepSeek 执行，尚未形成书面替代授权**；因此本报告记录实际执行者，不改写 GLM 栏位，也不自行把状态提升为通过。
- 需要 GPT 或用户明确其一：①按替代授权把 `tester_family` 改为 deepseek 并绑定本报告与回执；②本轮只作技术证据，仍由 GLM 实跑占独立验收栏。

证据与回执：`.tmp/project-hardening-h6/deepseek-review-2026-11-20/`。

## 七、收尾状态

测试实例已 `pg_ctl -m fast stop` 停回离线（`pg_controldata` 状态「shut down」、55433 无监听、55432 全程未触碰）。未提交、未推送、未合并；产品实现零变更。
