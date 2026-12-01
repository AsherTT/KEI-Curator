# M4.2b candidate-04：独立测试报告（DeepSeek）

2026-11-18，DeepSeek（`deepseek-v4.1-flash`，DSH 会话 `lead` / 本会话）。对象：**M4.2b/candidate-04**，交接见 [incremental-handoff-04](../../development/stages/m4-2b/incremental-handoff-04.md)。

## 结论（先读）

**修复增量通过；本报告不构成整步独立验收。** 我在本会话实际执行了看门狗修复增量、HTTP 模块、后端全量、工程、迁移、前端和真实 HF 链路，全部 exit 0 且实现零漂移。但按[角色规则](../../../collaboration/roles-and-workflow.md#角色认领与接替)，独立性按整个 Spec 小阶段的全部开发参与历史判断，而我是 M4.2b 的原开发者（`deepseek-original`）。因此：

- 技术结果：**passed**（可被后续角色复用为增量覆盖证据）。
- 独立验收栏：**仍为 not run**。我不写 `test.status=passed`，不改校验脚本。
- 下一步：由未参与 M4.2b 开发的 GLM 或用户明确指定的其他未参与角色补齐整步验收，再交 GPT 复核。

## 一、固定对象与环境

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（前后未变） |
| 暂存区 | 空 |
| 候选 | `E:/Codex存储/KEICurator/.tmp/m42b-four-round-review-20261118/candidate-04` |
| `manifest.json` SHA-256 | `50c4bca69698f800b9457ef8cd72366eb2120743b24decf94328cfe15b0b4d41`（290 成员，全部匹配） |
| `implementation-manifest.json` SHA-256 | `926e696b628f601e0b6dc5ee2b4bc513035749425b26f71b8c048b073767e309`（179 成员，全部匹配） |
| 实现总字节 | 2,242,426（与复核记录一致） |
| `delta-from-candidate-03.json` | 仅 2 项修改：`backend/src/kei/acquisition/huggingface.py`、`backend/tests/test_huggingface_http.py`；无增删 |
| runner SHA-256 | `fb41fde6ad5c5fe0dcc6145b5ab352f93f0ae57b36e2243ed55acdad0ea946c5`（与交接声明一致） |
| 数据库 | `127.0.0.1:55433/kei_curator_test`，用户 `kei_m3_audit`，PostgreSQL 18.6 |
| 执行角色标签 | `DeepSeek independent tester`（写入每轮 environment/ledger） |

**身份核对结果**：179 个实现成员在工作区与候选 `files/` 中**逐字节一致**（大小 + SHA-256）；290 个候选成员在候选根目录一致。工作区与 candidate-03 的 implementation-manifest 差异**恰为**上述 2 文件，无新增、无删除，证明候选只承接增量而非全仓库快照。

**保留性核对**：`official.py`、`uv.lock`、`pyproject.toml`、`contracts/subscriptions.py` 在 candidate-03 / 工作区 / candidate-04 三处摘要相同；无 SDK、依赖、API 字段或迁移增量。

## 二、修复增量本身（本步核心）

**改动实质**：`_open()` 内新增 `Event()`；看门狗 `interrupt()` 与 CONNECT 定时器在主动中断时 `set()`；`connect()` 捕获 `(OSError, HTTPException)` 后若标志已置位则 `raise TimeoutError`。上层既有 `except TimeoutError → request_timeout` 映射不变。即：中断的**因果事实**优先于随后一次时钟比较。

**我独立复现了修复前失败**（不是引用开发方日志）：把候选 `developer-evidence/original-source/` 的修复前 `huggingface.py` 放入隔离源码树，用当前测试文件跑同一参数化用例：

```
FAILED ...::test_proxy_watchdog_interruption_is_timeout_before_clock_deadline[resolve]
FAILED ...[check]
FAILED ...[fetch]
AssertionError: assert 'upstream_unavailable' == 'request_timeout'
```

修复后同一用例 **3 passed**（JUnit `watchdog-3-ds.xml`，1.62s）。这条 red→green 由我实际执行，支持交接的缺陷描述与修复定位。

**测试增量核实**：修复前测试文件 10 个测试函数、修复后 11 个，新增**恰好 1 个参数化函数**（`SEAMS = (resolve, check, fetch)` → 3 个用例）；另两个看门狗函数（`test_watchdog_interrupts_slow_protocol_progress`、`test_response_close_cancels_watchdog`）**修复前已存在**。这与 [GPT 复核](../../development/stages/m4-2b/codex-candidate-04-review-2026-11-18.md)的更正一致。

**与 H3 已验收版本的关系**：H3/candidate-03 的这两个文件与工作区**文本完全相同**（仅换行不同：H3 为 CRLF 704 处，工作区为 LF，24470 vs 25174 字节）。即本轮确为“只迁入 H3 已验收的两个 HF 文件变化”，未整合 H3 其他实现。

## 三、我实际执行的轮次

| 轮次 | ROUND | 命令数 | 结果 | 关键数字 |
|---|---|---:|---|---|
| HTTP 模块定向 | — | 1 | exit 0 | **59 passed**，0 failed/error/skipped（`http-59-ds.xml`，59 testcase） |
| 看门狗回归 | — | 1 | exit 0 | **3 passed**（`watchdog-3-ds.xml`） |
| 修复前复现 | — | 1 | exit 1 | **3 failed**（`watchdog-3-prefix-ds.xml`），预期失败 |
| HF 定向（DB） | — | 1 | exit 0 | **58 passed**（acquisition 21 / transport 7 / connector 5 / snapshot-recovery 25） |
| 后端全量 | `ds-c04-full-001` | 6 | 全 exit 0 | Ruff/format/mypy/ORM + **481 passed**（151.72s） |
| 后端全量（持锁复跑） | `ds-c04-full-002` | 6 | 全 exit 0 | **481 passed**（149.05s），advisory lock 18031803 |
| 迁移往返 | `ds-c04-migration-001` | 2 | 全 exit 0 | upgrade→downgrade 0004→upgrade；M3/M4.1 表保留 |
| 前端工程 | `ds-c04-frontend-001` | 6 | 全 exit 0 | openapi/generate/lint(0/0)/**15 单测**/build |
| 真实 HF 链路 | `ds-c04-real-002` | 2 | 全 exit 0 | 3 样本 / 24 记录（13 CLI：12×exit 0 + 1×预期 exit 1） |

**集合关系**：59 项 HTTP 与 3 项看门狗包含在 481 项全量内；58 项定向与 481 项亦有包含关系。**不相加统计**。

**源漂移**：每轮 `source-before.json` 与 `source-after.json` 字节一致（68 个受保护文件），实现零漂移。

**68 项构成**（我按路径实际分类，与 GPT 更正一致）：37 源代码 + 23 测试 + 6 迁移 + 2 前端契约。

## 四、真实链路细节

| 样本 | 字节 | SHA-256 | 状态 |
|---|---:|---|---|
| default-main-readme（main） | 1,490 | `5e8b91b0c80be0af…` | `ready` |
| historical-a（`d9b3250…`） | 74,565 | `7d4318038b2e4594…` | `ready` |
| historical-b（`459a661…`） | 84,053 | `f756716488f2a15b…` | **`quarantined`** |

**三份原始响应字节**经我落盘复算，大小与 SHA-256 **与 ledger 及开发方 c04 原件逐一相同**（1490/74565/84053）。historical-b 的 `quarantined` 是既有 CSV 质量规则的正确结果，未放宽规则使其通过；**不得写成可发布**。

24 条记录覆盖：仓库元数据（license `cc0-1.0`、非 private/gated）、每样本 CLI run+fetch、固定字节、重复幂等（固定 SHA 二次检查为 `unchanged` 且任务数不增）、真实 main `prompts.csv` 超 1 MiB → `file_too_large` 且 `checkpoint_revision==0`、无自动发布/加工（versions=3, publications=0, processing=0）、许可撤销 200 后新检查 403。

## 五、浏览器验收适用性

**判定：不适用。** 依据：

1. 本次增量只改 `huggingface.py` 的传输错误归因与对应测试，无 UI/字段/路由/组件变化。
2. `frontend/src/App.tsx` 中 `/portal/acquisition` 仍映射 `PlannedModulePage`；`PortalLayout.tsx` 标 `planned: true`；`OverviewPage.tsx` 明确写“持续获取和任务历史尚未接入”。
3. 前端无订阅/检查/获取接口的消费者：`src/api/generated/schema.ts` 仅有类型，页面层没有调用；本次错误码 `upstream_unavailable → request_timeout` 不改变任何已渲染文案或状态。
4. 59 项传输测试与真实 CLI/API 链路**不冒充**视觉检查；未实现页面不作为通过项。

这与 [GPT 复核](../../development/stages/m4-2b/codex-candidate-04-review-2026-11-18.md)的“不适用”一致。H4 的浏览器/下载/插件欠项属另一候选，不由本步收口。

## 六、未覆盖 / 不计为通过

- **DNS 解析与 TCP 系统建连**不可硬中断；回归用缩短预算与真实本地慢网络，未等满 45 秒。不宣称精确 45 秒硬截止。
- **跨 host CDN 跳转一律拒绝**是本步既定选择；只支持经 HF resolve-cache 的小文件。
- 不支持 model 仓库、整库下载、gated/私有仓库。
- 本轮未新增针对性反例（如自造多值 TE 组合）；沿用既有 59 项矩阵。
- **独立验收栏 not run**：见结论。

## 七、结论与建议

1. 修复增量**技术通过**，可并入后续整步验收的有效覆盖。
2. **不把本轮改写为整步独立验收**；`awaiting_glm` 与 `test.status=not run` 保持。
3. 建议由未参与 M4.2b 开发的角色按 [incremental-handoff-04](../../development/stages/m4-2b/incremental-handoff-04.md) 执行最小增量并复用我这轮的 481/59/58/15/24 覆盖，避免重复全量。
4. 未提交、未推送、未合并；55432 与 demo 未触碰。

## 八、证据位置

| 内容 | 路径 |
|---|---|
| 本轮证据根目录 | `E:/Codex存储/KEICurator/.tmp/m42b-c04-ds-20261118/` |
| HTTP 59 JUnit | `.tmp/m42b-c04-ds-20261118/http-59-ds.xml` |
| 看门狗 3 JUnit | `.tmp/m42b-c04-ds-20261118/watchdog-3-ds.xml` |
| 修复前 3 failed JUnit | `.tmp/m42b-c04-ds-20261118/watchdog-3-prefix-ds.xml` |
| HF 定向 58 JUnit | `.tmp/m42b-c04-ds-20261118/hf-targeted-db-ds.xml` |
| 全量/迁移/前端/真实轮次 | `.tmp/m42b-fix-20261117/checks/ds-c04-{full-001,full-002,migration-001,frontend-001,real-002}/` |
| 持锁执行记录 | `.tmp/m42b-c04-ds-20261118/{full,real,migration,frontend}-guard/` |

## 九、轮次命名区分（避免与本轮之前的 DS 证据混淆）

`.tmp/m42b-fix-20261117/checks/` 下已存在 02:15–02:57 与 13:13 的 `ds-c04-*` / `ds-c04b-full` 目录，属于**本轮之前的 DS candidate-04 验收轮**（turn `01a1ed51`），不是本次执行。本报告引用的是带 `-001/-002` 后缀的 15:13 之后目录：

| 本次轮次 | 时间 | 归属 |
|---|---|---|
| `ds-c04-full-001` | 15:13–15:16 | 本次（无锁，先跑） |
| `ds-c04-full-002` | 15:22–15:25 | 本次（持 advisory lock 复跑） |
| `ds-c04-migration-001` | 15:18 | 本次 |
| `ds-c04-frontend-001` | 15:19 | 本次 |
| `ds-c04-real-002` | 15:20–15:21 | 本次 |

旧 `ds-c04-*`（无后缀）与 `ds-c04b-full` 保留原样，未覆盖、未改署。
