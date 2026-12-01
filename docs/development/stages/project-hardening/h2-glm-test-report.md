# H2 独立验收报告

验收日期：2026-11-17。对象：**H2/candidate-02**，state revision **5**。
执行者：**DeepSeek**（独立验收角色；未参与 H2 开发，仅此前做过只读前置核对）。
性质：**独立验收实测**。本报告不自动授权 commit/push，不替代 M4.2b 产品验收。

## 结论

**通过。** 五个实现成员零漂移；八项必测矩阵全部实际执行并符合判据；30 项行为测试独立复跑全通过；门禁拒绝路径逐条验证有效。未发现需要修复的缺陷。

**遗留事项 1 项（不阻塞）**：`AGENTS.md` 与冻结范围哈希不一致，已在补充清单中说明归属为用户授权的技能迁移，本轮确认该说明成立。

## 环境与身份

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 暂存区 | 空 |
| 执行角色 | DeepSeek，独立验收 |
| 是否参与开发 | 否。H2 开发者为 GPT（`gpt-codex`）；本人此前仅提交过只读前置核对报告 |
| 测试数据库 | **未使用**（本步不涉及产品数据库） |
| 55432 / demo | 未触碰 |

身份核实按项目规则由人工完成；本报告记录实际执行者为 DeepSeek，不冒称 GLM。

## 固定对象核对

| 对象 | SHA-256 | 判定 |
|---|---|---|
| `h2-implementation-02.json` | `66725b2654fb32329e2e4017cdd23d30dc0ecf4b45d636e2402d6f682e2a8a58` | 与交接单、context 输出三方一致 |
| `h2-scope.json`（冻结） | `f60e3ceb6cb8bd69197d099f77f446bc53c0f00f9bc6c3901f186f1d22b782a5` | 未变 |
| `h2-scope-supplement-01.json` | `70bf7a89000fb14443d0ae91222d5f71a19a181f62f7b2deb14dddd29f18b8fa` | 与工作区一致 |

**5 个实现成员逐个核对，0 漂移**：`runtime.py`、`test_runtime.py`、`collaboration.ps1`、`.codex/hooks.json`、`state.schema.json`。

**补充清单 20 份成员逐个核对，0 漂移。**

## 八项必测矩阵执行结果

### 1. 接手上下文 —— PASS

`context` 从三个位置执行均 exit 0 并返回完整 revision 5 上下文（含 M4.2b 与 H2 两条任务、候选、实现摘要、spec/交接路径、下一动作）：

| 执行目录 | 结果 |
|---|---|
| 项目内 | exit 0，revision=5，两条任务齐全 |
| `E:/Codex存储`（父目录） | exit 0，同上 |
| `E:/`（盘根） | exit 0，同上 |

### 2. 状态/投影 —— PASS

- `check` exit 0：`passed revision=5; 候选及投影一致；不授予 Git 权限`
- 未知 schema（`schema_version=999`）→ **拒绝**，exit 1，`状态格式非法；请核对 schema`
- 投影漂移与恢复由 30 项测试覆盖（`test_projection_drift_and_recovery`）

### 3. 证据门禁 —— PASS

在真实 Git fixture（含 179 个 M4.2b 实现文件 + 全部 H2 交付文件）上逐条验证：

| 场景 | 结果 | 实际错误信息 |
|---|---|---|
| H2 直接 accepted 但 test 仍 not run | 拒绝，状态未改写 | `独立实测未通过，拒绝提升状态` |
| 伪造 test passed 无 receipt | 拒绝，状态未改写 | `缺少执行者或实际执行记录` |
| test passed 但 review 未做 → accepted | 拒绝 | `最终技术复核未通过，拒绝 accepted` |
| review passed 但 test 未通过 | 拒绝 | `技术复核未绑定本次测试记录` |
| 报告 candidate_sha256 与实现不符 | 拒绝 | `报告对应的候选身份不符` |
| 执行记录与模型会话不符 | 拒绝 | `执行记录与模型会话不符` |

### 4. 身份与独立性 —— PASS

| 场景 | 结果 | 实际错误信息 |
|---|---|---|
| 开发者本人（`gpt-codex`）当测试者 | 拒绝 | `执行者身份尚未由人工核实` / `开发者或同模型子代理不能占独立验收栏` |
| 同族 gpt 子代理充当独立验收 | **拒绝** | `开发者或同模型子代理不能占独立验收栏` |
| 未人工核实身份（`identity=unverified`） | 拒绝 | `执行者身份尚未由人工核实；角色字符串不构成身份凭证` |
| 身份核实记录与执行者字段不符 | 拒绝 | `身份核实记录与执行者不符` |
| DeepSeek 替代但无用户授权 | 拒绝 | 需 `replacement_authorization` 且须指向本阶段 |
| 改写/删除开发历史 | 拒绝 | `开发历史只能追加，不能删除参与者` |

**同模型门禁确认有效**：源码判定为 `record.actor in task.developers or 任一 dev.model_family == actor.model_family or dev.session_id == actor.session_id`，实测同族 gpt 被拒。

**替代授权门禁确认有效**：非 glm 的 `tester_family` 必须提供 `decision=replace_glm`、`stage` 与 `model_family` 三项全部匹配的授权记录。**H1 的用户特例未被复用为本步授权**。

### 5. 历史与范围 —— PASS

- 缩减必测矩阵 → 拒绝：`不能在状态推进时删改必测矩阵`
- 删除开发参与者 → 拒绝：`开发历史只能追加，不能删除参与者`
- 未跟踪实现纳入校验：`test_untracked_implementation_is_checked` 通过
- 预期删除成员校验：`test_expected_deleted_member_is_verified` 通过
- 换候选清空旧结果：`test_changing_candidate_clears_old_test_result` 通过

### 6. 并发与恢复 —— PASS

| 场景 | 结果 |
|---|---|
| 旧 revision 提交 | 拒绝：`state_revision 冲突；重新读取当前状态`，状态文件字节未变 |
| 两个真实 CLI 进程同 revision 竞争 | 测试断言退出码排序 `[0, 1]`、最终 revision 正确 —— **真实双进程，非模拟** |
| 活锁不抢占 | `test_live_lock_is_not_stolen` 通过 |
| JSON 已提交但投影失败 | `test_projection_write_failure_keeps_committed_json_recoverable` 通过 |

### 7. 真实 hook —— 部分 PASS / 桌面触发 not run

**手工接口实测通过：**

按 `.codex/hooks.json` **原样 command** 经 Windows cmd + stdin JSON 执行：

| handler | exit | 输出长度 | 声明上限 |
|---|---:|---:|---:|
| 原 handoff（SessionStart） | 0 | 330 | 700 |
| H2 新增（SessionStart） | 0 | 1150 | 2000 |

H2 handler 输出含两条任务、候选、实现摘要、门禁与下一动作，内容与 `state.json` 一致。

**handler 保全确认**：事件级比对 H2 前像与当前——`PostToolUse` 1→1 保留、`PreCompact` 1→1 保留、`SessionStart` 1→2（原保留 + 新增 1）。交接单“只追加一个 SessionStart handler”成立。

**以下为 `not run`（不得写成通过）：**
- 真实桌面 SessionStart 触发
- 宿主 Settings → Hooks 审核
- 恢复后模型实际读到的上下文
- startup/resume/compact/fork 的事件级现场验证
- 其它 DSH 客户端启动机制

### 8. 保全 —— PASS

| 项 | 结果 |
|---|---|
| 5 个实现成员验收后 | 0 漂移 |
| 真实工作区 `state.json` | revision 仍 5，两任务均 `awaiting_glm`，test/review 均 `not run`（**未被我的验收改动**） |
| HEAD / 分支 | `1fb98db` / `codex/m3-processing` 未变 |
| 暂存区 | 空 |
| 原 handoff handler / 技能 / 账本 | 未修改 |
| M4.2b 门禁 | 保留 `awaiting_glm` |
| 产品代码 | 未改动 |

## 命令与退出码

| 命令 | exit | 耗时 |
|---|---:|---:|
| `collaboration.ps1 context` | 0 | 0.31s |
| `collaboration.ps1 check` | 0 | 0.31s |
| `test_runtime.py` | 0 | 4.74s |
| `ruff check scripts/collaboration` | 0 | 0.05s |
| `ruff format --check` | 0 | 0.05s |

**30 项行为测试逐项列出并全部 ok**（详见 `.tmp/h2-glm-acceptance/tests.log`）。

## 遗留事项

**`AGENTS.md` 冻结哈希不一致（不阻塞）。**

- 冻结：`4473adcd…`；当前：`4ef05f04…`
- 唯一差异 2 行：技能指针 `kei-handoff` → `context-handoff`
- 补充清单已说明归属为用户授权的目录迁移
- **本轮确认该说明成立**：旧路径 `.agents/skills/kei-handoff/SKILL.md` 当前确实已不存在，新路径存在
- 不在 5 个实现成员内；`check` 仍通过

**建议**：由开发方在后续文档更新时把该条目标注为并行迁移修正，避免后续验收人误判为 H2 越界。

## 未覆盖

- 未运行产品数据库、后端全量、浏览器、性能测试
- 未连接或清理 55432/55433
- 未修改 demo 实验工作树
- 真实宿主 hook 审核与桌面触发（见上）
- 脚本不提供模型身份认证；身份与原始日志真实性仍由人工核实

## 证据位置

`E:/Codex存储/KEICurator/.tmp/h2-glm-acceptance/`：`context.log`、`check.log`、`tests.log`、`ruff.log`、`format.log`、`commands.json`（含各命令 UTC 时间与退出码）、`gate-matrix.json`。

隔离 fixture 位于 `E:/Codex存储/h2-glm-fixture`（与项目同级，满足“外部证据须位于同级存储区”规则），测试后已删除。未在真实 `state.json` 上执行任何写入。

## 下一步

本报告交 GPT 核对报告与必要证据。**H2 通过前不进入 H3**；H2 通过**不替代** M4.2b 产品验收（M4.2b 仍 `awaiting_glm`）；验收通过**不自动**授权提交、推送、合并。
