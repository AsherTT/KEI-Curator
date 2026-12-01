# M4.2b candidate-03 独立复测报告

> 本轮开发者是 **GPT**（candidate-03 修复），执行复测的是 **DeepSeek**。按[角色与交接](../../../collaboration/roles-and-workflow.md)，开发方未参与本步测试，故本报告可作为**独立复测**，署实际执行模型 DeepSeek。GLM 本步仍 `not run`，不改写。

## 测试对象

- 依据：[Spec](spec.md)、[修复交接单](incremental-handoff-03.md)、[修复前 5 项复现](codex-resume-audit.md)、[本轮开发自检](self-check-03.md)。
- 候选：`E:/Codex存储/KEICurator-audits/M4.2b/candidate-03`，冻结 `2026-11-17T09:38:29Z`。
  - 五份清单摘要与 `metadata.json` 声明**全部一致**：`manifest.json` `4388c54a…`、`implementation-manifest.json` `0709e99e…`、`delta-from-candidate-02.json` `5a45500f…`、`change-manifest.json` `46490bd2…`、`developer-evidence/manifest.json` `0f9bdfe3…`。
  - 源树 **1082/1082** 通过（113,154,465 字节，无漏列）；开发证据 **183/183**（`unlisted=1` 为其自身清单，符合 `self_excluded`）。
  - **实现 179/179 与工作区零漂移**；**完整源树 1082/1082 与工作区零漂移**（测试前、全部轮次后各核一次，结果相同）。
  - 历史对象未被回写：`candidate-02` 1076/1076 且 manifest 等于 metadata 声明的 `8aea3283…`；GPT 接回复核证据 manifest 等于 `6f8dba1b…`。
- 仓库：`codex/m3-processing`，base=head=**`1fb98dba2812771faf459e42c50c5f1fb55cf6c4`**，暂存为空；测试前后 HEAD 未变。
- 执行入口：候选 `developer-evidence/work/run_checks.py`。核对与工作区 `.tmp/m42b-fix-20261117/run_checks.py` **逐字节相同**（SHA `fb41fde6…`）。每轮 `environment.json` 记录 `role=DeepSeek independent tester`、runner 与 real_chain 哈希、HEAD、库名端口；`real-ledger.json` 的 `role` 同样记录我的身份，**未沿用 GPT 署名**。
- 环境：Windows；Python 3.12.10（`backend/.venv`，无新增依赖）；Node 24；PostgreSQL 18.6。隔离库 **127.0.0.1:55433 / `kei_curator_test`**，每轮首步断言库名与端口。真实 HF 经显式回环代理 `127.0.0.1:7897`（`KEI_HF_PROXY`，不读环境代理变量）。55432、demo、原型、旧服务均未触碰。

## 执行结果

全部命令、时间、退出码见各轮 `execution.json`。

| 轮次 | 内容 | 结果 |
|---|---|---|
| `ds-migration-001` | 迁移往返 | target 0；migration **0**（head→0004→head，既有 M3/M4.1 表保留） |
| `ds-full-001` | Ruff/format/mypy/ORM/全量 pytest | 6 条命令全部 **exit 0**；Ruff 通过、**82 文件已格式化**、**37 源文件类型检查通过**、ORM 全列/类型/索引/FK/唯一约束与迁移一致；**478 passed / 0 failed / 0 errors / 0 skipped（163.49s）** |
| `ds-frontend-001` | 重导出 OpenAPI→重生成类型→lint/单测/构建 | 6 条全部 **exit 0**；**15 passed**；重生成的 `openapi.json` 与 `schema.ts` **与 candidate-03 冻结版逐字节一致** |
| `ds-real-003` | 真实 HF 网络+真实 PG+真实 CLI | **exit 0**：3 个样本、24 步 |

三轮 `source-before.json` 与 `source-after.json` 逐一相同，测试期间源码零漂移。

478 项分组明细（JUnit 实测，不可与其他分组叠加）：

| 测试文件 | 项数 | | 测试文件 | 项数 |
|---|---|---|---|---|
| test_huggingface_http | 56 | | test_catalog | 48 |
| test_subscriptions | 49 | | test_quality | 41 |
| test_local_access | 37 | | test_releases | 33 |
| test_official_acquisition | 31 | | test_acquisition_snapshot_recovery | 25 |
| test_huggingface_acquisition | 21 | | test_annotation_processing | 20 |
| test_table_processing | 19 | | test_annotation_worker | 19 |
| test_document_worker | 15 | | test_processing | 15 |
| test_document_processing | 13 | | test_observation_snapshot_recovery | 8 |
| test_huggingface_transport | 7 | | test_table_worker | 7 |
| test_image_structure | 6 | | test_hf_connector_status | 5 |
| test_health | 2 | | test_publication_history | 1 |

### 真实 HF 链路（`ds-real-003`）

| 样本 | 目标 | 结果 |
|---|---|---|
| default-main-readme | `README.md`，revision **未填（默认 main）** | 检查 succeeded；CLI `run` exit 0；快照固定 SHA `9fe32019…`；CLI `fetch` exit 0；版本 SHA `5e8b91b0…`、**1490 字节**；重复 fetch 同版本，再检查 `unchanged` |
| historical-a | `prompts.csv` @ `d9b32506…` | 版本 **74,565 字节**、SHA `7d431803…`；重复获取同版本 |
| historical-b | `prompts.csv` @ `459a6618…` | 版本 **84,053 字节**、SHA `f7567164…`；重复获取同版本 |
| 超限样本 | `main` 的 `prompts.csv` | CLI exit 1，**`file_too_large`**，`checkpoint_revision=0` |
| 副作用 | — | 版本 3、`publication_events=0`、加工 0 |
| 许可撤销 | — | HTTP 200 撤销后新检查 **403** |

三份原始响应字节均保留于 `rounds/ds-real-003/responses/`。

## 对 5 项缺陷的独立复验（不复用开发用例）

自写探针，用与开发方**不同的手段**构造反例：

| 缺陷 | 我的复验手段 | 实测结果 |
|---|---|---|
| **F-1** 默认 main 获取 409 | ① 真实网络：不填 revision 建订阅→CLI run→acquire→CLI fetch；② 数据层：把上游代理换成**不可用**的 `127.0.0.1:1` 再 fetch；③ 静态：审阅 `_validate` 分支 | ① acquire **200 queued**（修复前必为 409）、fetch exit 0、版本 SHA 与快照一致；② **坏代理下 fetch 仍 exit 0 成功导入**，证明获取阶段只读 CAS、不联网、不重解析 main；③ 代码从持久化 `requested_url` 提取 SHA，`_validate` 内**不调用** `resolve_commit`，仅当订阅显式填 40 位 SHA 时才要求相等 |
| **F-2** 45 秒截止未接入 | 把 `TOTAL_TIMEOUT` 临时改为 0.25s，用逐块慢速吐数据的本地服务器调 `_read_bounded` | **`request_timeout`，elapsed 0.25s**（精确截止）；修复前该常量 0 次引用。现常量在 `resolve/check/fetch` 三处实际参与 `deadline` 计算 |
| **F-3** HTTP-date Retry-After 被缩成 60s | 直接测 `_retry_after` 五种输入 | 数字 `120`→+120s；**未来 HTTP-date→精确回落到该日期 2027-12-22**；过去日期→钳到当前；非法/缺失→+60s 兜底 |
| **F-4** 异常传输头被接受 | 本地服务器返回 6 类异常头调 `_read_bounded` | 多值 TE、TE+CL、非法 TE、多值 CL、非法 CL、`Content-Encoding: gzip` **全部 `invalid_response` 拒绝** |
| **F-5** 超预算错误丢成 checker_failed | 查业务消息表 + 真实超限样本 | `MESSAGES` 已含 `file_too_large`，中文文案「上游目标文件超过本连接器大小限制，未获取原件，检查点保持不变。」；真实超限实测错误码即 `file_too_large`、检查点未推进 |
| 附带：目录内文件 | 审阅 paths-info 改造 | `check_file` 已改用官方 `paths-info` POST **只查唯一目标路径**，不再依赖根 tree 首页 |
| 附带：`connector_status` | 真实建 HF 订阅读取 | 已为 **`ready`**（candidate-01 时误报 `not_connected`，我上轮提出，本轮已修） |

## 我未能独立复现的一项（如实记录）

我尝试用**合成 HTTP fixture** 复现"检查时 main=X、排队后 main 移到 Y、获取仍须用 X"，被**产品契约正确拦下**：`HttpSnapshot` 强制要求 `requested_url`/`final_url` 为 HTTPS，http fixture 无法构造合法快照，直接抛 `ValidationError`。这不是产品缺陷，而是契约正确；但也意味着**"分支移动到 Y 后旧任务仍取 X"这一时序，我没能用自制 fixture 端到端跑通**。

替代证据（不等价，故明确标注）：
- 真实轮中把代理换成不可用地址后 `fetch` 仍成功 → 获取阶段**确不联网**，无从重解析分支；
- 代码路径 `_validate` 不含 `resolve_commit`，SHA 来自持久化的 `requested_url`；
- 开发方自检声明已覆盖该时序（其用例我未采信为验收依据，仅作参考）。

**结论：该时序在我这轮是 `not run`（被契约阻断的合成场景），不是 passed。** 若需硬性覆盖，建议后续用受控的 https 测试缝（例如注入 TLS 终止的本地 https 服务器）另做一轮。

## 判定

| 面向 | 判定 |
|---|---|
| F-1 固定性（默认 main 闭环、获取不重解析、不联网） | **passed**（时序场景 `not run`，见上） |
| 元数据精确性（paths-info 只查目标路径） | **passed**（代码+真实目录样本） |
| F-2 截止 | **passed**（缩短预算测试；真实 45 秒慢网与 DNS/TCP 系统调用边界 `not run`/限制保留） |
| F-3 Retry-After 四种形态 | **passed** |
| F-4 异常头 6 类 | **passed** |
| F-5 超预算归因 | **passed** |
| 真实链路（3 样本、幂等、超限、许可、无发布/加工） | **passed** |
| 工程回归（478 后端、迁移、ORM、Ruff/format/mypy、前端 15 与契约） | **passed** |
| 打包隔离、范围保全 | **passed**（478 内 `test_huggingface_acquisition` 覆盖；官方源与 M4.2a 恢复回归全绿） |
| 分支移动时序（自造 fixture） | **not run**（被 `HttpSnapshot` HTTPS 契约阻断） |
| 真实 45 秒慢网 / DNS 注入 | **not run**（未制造；沿用开发方已声明的系统调用边界） |
| DSH 浏览器 | **不适用**（本步无 UI 变更） |
| `code-review` 双轴 | **not run**（小阶段不重复大阶段双轴，按角色文档留待 M4 收口） |

## 未覆盖与边界

- 本轮**未**做真实 45 秒慢网试验；F-2 用缩短预算验证时间控制已接入，不能据此宣称进程级硬 45 秒。
- DNS 解析与 TCP 建连仍受系统调用边界限制，不宣称可强制中断。
- 未主动制造生产限流/5xx；429 路径以单测形态覆盖。
- 显式回环代理为本机环境适配；生产部署前提需重评。
- 跨 host CDN 拒绝、1 MiB 上限、gated/private 不支持均沿用既定设计，非缺陷。

## 产物

- 证据（E 盘，仓库外）：`E:/Codex存储/KEICurator-audits/M4.2b/deepseek-test-evidence-03-20261117T100643Z`，**938 文件 / 4,314,335 字节**；`manifest.json`（排除自身）SHA-256 **`78d7e22f1202c14a8fb20f17f351f077f938eae4a56a706197a51903211666ad`**；逐文件复核 938/938 一致，秘密扫描 0 命中。含四轮完整记录、真实响应字节与探针源码。
- 复现位置：`.tmp/ds-m42b-03-20261117/`（`precheck.py`、`f1_f5_probe.py`、`f1_pinning_probe.py`、`f1_branch_move_probe.py`、`freeze.py`）。
- 未提交、未推送、未合并；未进入 M4.2c。

## 交回

**candidate-03 对 F-1～F-5 及另两项的修复在本轮独立实测下通过**，478 后端 / 15 前端 / 迁移 / ORM / 契约 / 真实三样本链路全绿，且我另行构造的 8 类反例全部验证修复生效。附一项如实标注的 `not run`（分支移动时序被 HTTPS 契约阻断）与既定限制。

按交接单，交 GPT 核对本报告、代码与证据后决定 M4.2b 门禁；通过前不进入 M4.2c（Roboflow）。
