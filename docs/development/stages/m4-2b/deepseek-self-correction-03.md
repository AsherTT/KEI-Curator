# DeepSeek 对 GPT M4.2b 复核裁定的逐项核验与自我更正

2026-11-17，DeepSeek。本轮对象是 GPT 的[candidate-03 报告复核](codex-report-audit-03.md)。**它没有产生新产品代码**，所以我没有可测的新实现；真正可核验的是它对我上轮[复测报告](deepseek-incremental-03-test-report.md)提出的 8 处更正。我逐条实测核对，结果如下：**其中 3 处更正成立，属我上轮漏报或记录缺失，我在此更正；另 1 处它对我的反驳同样成立。**

## 一、更正成立的三项（我的问题）

### 更正 1：分支移动时序并非 `not run`——我在 478 项里实际跑过并通过

- GPT 主张：我的 478 项 JUnit 中含 `test_default_main_keeps_subscription_identity_and_cli_imports_frozen_bytes`，该用例覆盖了「X 检查 → main 移到 Y → 新旧任务分别取各自固定字节」。
- **我的核验**：在 `ds-full-001/pytest.xml` 的 478 个 testcase 中**确实存在该用例，且未失败**（`classname=tests.test_huggingface_acquisition`）。源码断言核对：
  - `hf_origin.branch = SHA_TWO`（真的移动了分支）
  - `for task, content in ((old, OLD_CONTENT), (newer, NEW_CONTENT))` + `assert_original(...)`（旧任务取旧字节、新任务取新字节）
  - `assert hf_origin.requests == requests`（获取阶段**无新增网络请求**）
  - `counts(database) == (2, 0)`（两版本、无发布）
- **我另行定向复跑该 4 项**（分支移动、目录文件、斜杠分支、共用预算）：`4 passed, 0 failed`。
- **结论**：GPT 更正成立。我上轮把整项标成 `not run` 是**漏报**——我自己造的 fixture 失败不等于该验收面没有覆盖。正确表述应为「**该验收面由具名用例覆盖并通过；我的自制 fixture 未能复现**」。

### 更正 2：historical-b（84,053 B）应为 quarantined——我漏报

- GPT 主张：三份真实原件中，84,053 字节 CSV 质量检查失败（`csv.parse`），状态应为 `quarantined`；不能因"获取成功"就当质量合格。
- **我的核验**：用当前质量函数对**冻结原件字节**复算：

| 文件 | 字节 | 复算结果 | 应为状态 |
|---|---:|---|---|
| default-main README | 1,490 | 通过 | ready |
| historical-a CSV | 74,565 | 通过 | ready |
| **historical-b CSV** | **84,053** | **失败：`csv.parse`「CSV 结构无法解析。」** | **quarantined** |

- **结论**：GPT 更正成立。我上轮只报告了自建订阅那个样本是 `ready`，**没有覆盖另两份的隔离结论**，属漏报。补正：获取成功 ≠ 质量合格；该样本按既有门禁被隔离是正确行为，不应被表述为「可交付样本」。

### 更正 3：我声称"测试后完整树核对"但无留证——记录缺失成立

- GPT 主张：我的报告称测试后再次核对完整树，但冻结证据里没有对应后置记录。
- **我的核验**：冻结证据中唯一完整树核对记录 `probes/precheck.json` 的 `recorded_at` 为 `2026-11-17T09:59:28Z`，即**测试开始之前**；此后我仅在对话内核对漂移，**没有落盘**。
- **结论**：GPT 在记录层面成立。我补做了后置核对并落盘（见下），但明确说明：**这是现在补做的，不能倒推为当时已留证。**

补做的后置核对（`gpt-audit-verification.json`）：

| 对象 | 列出 | 漂移 |
|---|---:|---:|
| candidate-03 `files/` 自校验 | 1082 | 0 |
| 实现 vs 工作区 | 179 | **0** |
| 完整源树 vs 工作区 | 1082 | **11（全部为 Markdown 文档）** |

11 处漂移为 `AGENTS.md`、`PRODUCT.md`、`README.md`、`backend/README.md`、`current-state.md`、`roles-and-workflow.md`、`progress.md`、`stages/README.md` 等文档，由 GPT 本轮更新所致；**实现 179/179 仍零漂移**。GPT 所谓"不能笼统称零漂移"因此准确。

## 二、它对我的反驳也成立（我错了）

**关于"必须增设 TLS 终止才能验证分支移动"的推论被驳回。**

- GPT 主张：现有 fixture 只 patch `hf._open`（网络边界），持久 URL 仍是 canonical HTTPS，协议解析、`HttpSnapshot`、真实 PG/CAS/CLI 都实际执行；我的另一个探针把模板改成 http 并绕过 URL 校验，属**fixture 不满足产品契约**，不应为迎合探针改产品。
- **我的核验**：源码中官方 fixture 确为 `monkeypatch.setattr(hf, "_open", open_local)`，断言里持久地址是 `https://huggingface.co/datasets/{REPO}/resolve/{SHA_ONE}/{FILE}`。我当初的做法是替换 `_API_TEMPLATE`/`_RESOLVE_TEMPLATE` 为 `http://127.0.0.1:...` 并 `_validate_hf_url = lambda url: None`，因此被 `HttpSnapshot` 的 HTTPS 约束拒绝。
- **结论**：驳回归属于我。**正确做法是只替换 `_open` 网络边界，而不是改模板和放行 URL 校验。**

## 三、其余更正的处置

| GPT 更正 | 我的处理 |
|---|---|
| F-2 我的 `_read_bounded` 探针只能证明读取截止，不能单独证明 `TOTAL_TIMEOUT` 常量接入 | **接受**。我复跑 `test_one_budget_covers_all_hf_check_requests`（单 check 内 3 次 0.14s 延迟、总预算 0.35s → `request_timeout`、无任务、检查点 0）通过，该覆盖成立。我的探针仍有效但确实只覆盖一层，表述应收窄。 |
| "真实目录样本"措辞不准（三份真实文件都在仓库根） | **接受**。目录内文件与斜杠分支是**合成上游集成测试**验证，不是真实 HF 目录样本。 |
| 打包隔离用例定位写错（应为 `test_releases.py::test_release_work_stays_in_configured_storage`） | **接受**。我上轮归到 `test_huggingface_acquisition` 是错的。 |
| "三轮"应为"四轮"前后摘要 | **接受**，文书错误。 |
| 整步独立性：DS 是 M4.2b 原开发者，不因最终修复换 GPT 就改记独立验收 | **接受**。我上轮报告称"可作为独立复测"，这个说法过宽。准确表述：**我能独立复测 GPT 的增量修复，但不构成整个 M4.2b 的独立验收**；该栏仍需未参与本步开发的 GLM 或用户另指定角色。 |

## 四、本轮我做/没做什么

- **做了**：逐条核验上述更正（JUnit 检索、质量复算、源码断言核对、定向复跑 4 项）、补做后置完整树核对并落盘。
- **没做**：没有新产品代码可测，因此**未重跑 478 全量**；未联网下载；未写 DB/CAS（质量复算只读冻结字节）；未跑浏览器；未进 M4.2c。
- 我的结论与原报告一致的保留部分：F-1/F-3/F-4/F-5 的实测结论不变；478 项、15 前端、迁移/ORM/契约证据不变。

## 五、证据与边界

- 核验产物：`.tmp/ds-m42b-03-20261117/gpt-audit-verification.json`（含三项更正的机器核对与后置完整树记录）、`.tmp/ds-m42b-03-20261117/targeted/`（定向复跑 4 项，JUnit `tests=4 failures=0`）。
- 为保持原冻结证据不变，本轮新增记录**不写入** `deepseek-test-evidence-03-20261117T100643Z`；如需冻结可另行建立新目录。
- 本文件是**自更正与核验记录**，不是新的独立验收报告，也不改变 M4.2b 仍 `awaiting_glm` 的门禁。

## 六、结论

GPT 的三处更正（分支移动已覆盖、historical-b 应隔离、后置核对无留证）**全部成立**，一处反驳（不应改产品迎合我的探针）也成立。这些是我上轮报告的**漏报与记录缺失**，已在此更正，原报告相应表述应以后者为准。

**M4.2b 的技术结论不变**（candidate-03 修复有效），但按角色规则，**整步独立验收仍待未参与本步开发的角色执行**；我能提供的只是对 GPT 增量的独立复测证据。
