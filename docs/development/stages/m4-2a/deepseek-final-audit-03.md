# M4.2a candidate-03：GLM 复测报告的最终技术复核

2026-11-17，DeepSeek（用户明确代理 GPT 的报告最终技术复核栏位）。**兼声明独立性限制：本步修复由 DeepSeek 开发，本复核与开发为同一模型，弱于跨模型复核。** 用户明确授权代理该栏位，故按授权执行；本节用「核对原始证据 + 自行独立复现」补强，而非采信报告结论。

## 一、核对对象

- 被复核报告：[GLM candidate-03 独立增量复测报告](glm-test-report.md)
- 修复来源：[开发自检](deepseek-incremental-03-self-check.md)
- 裁定依据：[代理复核裁定](lead-proxy-review-and-strip.md) 裁定三
- 固定候选：`E:/Codex存储/KEICurator-audits/M4.2a/candidate-03`，manifest `cc5463fff03a6b091670c4c7f196ae2d30caaca283bd848735365818184353f6`
- 仓库基线：`codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`

## 二、证据核验（逐项）

| 报告声明 | 独立核对结果 | 判定 |
|---|---|---|
| 证据目录 30 文件 | 实际 31 文件（含清单自身），清单 30 项逐文件 SHA **全部一致**，0 缺失 0 不符，`self_excluded` 生效 | **采纳** |
| 源树 1068/1068 通过 | 与 candidate-03 manifest 一致；本轮我另行逐文件复核 candidate-03 亦为 1068/1068 | **采纳** |
| 三轮执行记录全 exit 0 | `glm-03-targeted-001`（3 命令）、`glm-03-full-001`（6 命令）、`glm-03-frontend-001`（6 命令）逐条 exit=0 | **采纳** |
| 388 passed / 0 失败 | JUnit 实测 **tests=388 failures=0 errors=0 skipped=0**；分组计数 `observation_snapshot_recovery=8`、`acquisition_snapshot_recovery=25`、`official_acquisition=31`、`subscriptions=49` 均可具名查到 | **采纳** |
| targeted 31 passed | JUnit 实测 tests=31 failures=0；迁移命令 exit=0 | **采纳** |
| 三轮源码零漂移 | 三轮 `source-before.json` vs `source-after.json` 逐文件比对漂移均为 0（各跟踪 63 文件） | **采纳** |
| 前端 6 步全 exit 0、契约与冻结一致 | 执行记录 6 命令 exit=0；我另行重生成 OpenAPI 与 schema.ts 并比对，与 candidate-03 冻结版本一致 | **采纳** |
| GLM 探针 14 项断言 | 探针为 GLM 自写，损坏形态（`javascript:alert(1)`、`not-a-sha`）与开发用例（非法 SHA/路径）不同，未见复用迹象；summary 记录读 200/恢复 0/再次恢复 1/原 JSON 保留 | **采纳** |

证据问题：无。本轮报告未出现前几轮那种「记录完整性」缺口（命令、退出码、JUnit、前后哈希齐备）。

## 三、复核方独立复现

不采信报告与开发用例的双重结论，另写探针，采用**与开发和 GLM 都不同**的 4 种损坏形态：字段类型错误、负字节数、快照根为数组、深度嵌套非法结构，并注入独立哨兵值。

| 阶段 | 结果 |
|---|---|
| 修复后跑复核探针 | **4/4 通过**：读详情与列表均 200、`snapshot_status=invalid`、`snapshot=null`、契约可校验、无哨兵值/traceback/pydantic 泄漏；CLI `recover` 退出 0 且真正提交 `interrupted`、stderr 为空；再次恢复 409；原损坏 JSON 逐字段保留 |
| 回滚到 candidate-02 原版再跑 | **4/4 全部失败**，报 `subscriptions.py:251 ValidationError` |

该对照证明：复核探针确实能捕获原缺陷，修复确实消除了它，而非测试与实际行为脱节。探针已移出仓库归档至 `E:/Codex存储/KEICurator-audits/M4.2a/lead-review-probe-20261117/`，不混入交付实现。

## 四、逐项裁定

| 报告项 | 裁定 |
|---|---|
| 修复在读路径与恢复路径均生效 | **采纳。** 证据核验与复核方独立复现双向支持。 |
| c02 的 `_task_view` 修复未回退 | **采纳。** 代码中仍为 try/except + `snapshot_status`，25 项 task 快照用例在 388 内 0 失败。 |
| 实现范围无蔓延 | **采纳。** 相对 candidate-02 净增量为 `ObservationRead` 加 1 字段、`_observation_snapshot()` 方法、`_check_view` 改用该方法，未触碰 HTTP 传输、来源清单、CAS 或发布规则。 |
| 契约同步完整 | **采纳。** OpenAPI 与 schema.ts 均含 `snapshot_status`，重生成与冻结版本逐字节一致。 |
| “available 仅表示元数据可解析”边界 | **采纳并要求保留。** 已写入 `_observation_snapshot` docstring 与契约，须在后续 UI 直接展示该字段时保持同款说明。 |

**无驳回项、无待验证项。**

## 五、未覆盖与证据边界（沿用，不扩张）

- 真实上游下载未在本轮重新执行（candidate-01 轮 2 资源 35 步真实链路证据按未变范围继承）；targeted 轮迁移往返为本轮新执行。
- 恢复场景的 `running` 由 SQL 构造，非杀进程试验；真实子进程中断用例仍在 388 全量内。
- 未取得真实上游历史修订对；生产限流/超时/5xx 未主动制造。
- 本步仅契约字段新增，无生产页面行为变化，DSH 浏览器链路不适用。
- 未运行 `code-review` 双轴技能；按角色文档，小阶段不重复大阶段双轴，M4 整体收口时仍需独立全量与双轴。

## 六、结论

**M4.2a 小阶段门禁满足：GLM 独立实测通过，代理复核逐项核对原始证据并自行复现通过。**

- 允许进入 **M4.2b（Hugging Face）**。
- 本通过**不替代**整个 M4 的大阶段验收；M4 收口仍需独立全量测试与 Standards/Spec 双轴审查。
- 代码仍**未提交**；candidate-03 的实现尚未获得提交授权，需要时另行请示。
- HF 的只读调研见 `E:/Codex存储/KEICurator/.tmp/m42b-research-20261116/research.md`，尚无生产代码或 SDK 安装。
