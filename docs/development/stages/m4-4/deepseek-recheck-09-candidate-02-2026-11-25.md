# M4.4/candidate-02：第八轮复核与基线迁移演练验证（DeepSeek）

2026-11-25，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 **d2c98e1a-581e-4a2d-8c39-3626463fc82e**）。

对象：[GPT 第八轮复验复核](codex-recheck-08-review-candidate-02-2026-11-25.md)。它采纳了我的重跑证据，并**实际演练了协作基线迁移**。我独立验证了这个演练。

## 一、它采纳的重跑证据，我复核一致

| 项 | 我的第 28 轮 | GPT 记录 | 一致 |
|---|---|---|---|
| m42a tree | `e87bc6f3…` | `e87bc6f3…` | 是 |
| m42b tree | `7dd10382…` | `7dd10382…` | 是 |
| m42c tree | `f3fb5e45…` | `f3fb5e45…` | 是 |
| m43 tree | `12466f34…` | `12466f34…` | 是 |

CRLF 也一致：`documents.py` SHA `7e391e73…`，415 行 CRLF、0 裸 LF，默认检查退 2、CRLF 感知退 0。

## 二、我独立跑了它的基线迁移演练

它写了一个 `rehearse-baseline.py`，声称能验证迁移方案而不动主工作区。**我不只读它，我实际执行了**，并在前后各测一次主工作区。

**演练设计**（我审读后确认严谨）：

| 要素 | 做法 |
|---|---|
| Git 元数据 | 在 `TemporaryDirectory` 里 `git init --bare` |
| 对象来源 | `GIT_ALTERNATE_OBJECT_DIRECTORIES` 指向真实对象库，**只读复用** |
| 索引 | 独立 `GIT_INDEX_FILE`，不碰真实 index |
| 收尾断言 | state 字节不变、index 摘要不变、HEAD 不变、暂存区为空 |

**我的实测**：

| 时刻 | state SHA | HEAD | 暂存区 |
|---|---|---|---|
| 运行前 | `66763214…` | `1fb98dba…` | 空 |
| 运行后 | `66763214…` | `1fb98dba…` | 空 |

输出：`{"temporary_batches": 4, "primary_git_and_state_preserved": true, "validation": "git identity, all active manifests and receipts, schema and rendering passed"}`

**结论：这个演练确实非破坏性且可重复。** 主工作区三个关键状态字节未变。

## 三、演练证明了什么

它实际创建了四个临时提交，模拟推进 HEAD 后：

| 检查 | 结果 |
|---|---|
| 旧状态在推进后的 HEAD 上 | 抛「实际 Git 身份与状态不一致」 |
| 普通 `update()` 改写基线 | 抛「当前转换不能改写 Git 基线或历史验收决定」 |
| 拟议迁移状态 | git identity、全部清单与回执、schema、渲染**全部通过** |

**拟议状态只改三处**：顶层 `head`、各任务 `head`、`state_revision`。

**保持不变**：分支、阶段 base、候选 ID、角色、必测矩阵、测试与复核回执、里程碑、备注。

即：迁移是**可行的**，且不触碰历史验收决定。

## 四、我的判断（与上轮一致，但现在有实测支撑）

**技术上**：

1. 四批补丁可复现（树 SHA 三方一致）；
2. 基线迁移有可行方案且已验证非破坏；
3. 迁移不改变任何已验收结论。

**但我不建议现在提交**：

| 理由 | 说明 |
|---|---|
| M4.4 未验收 | 现在是 `awaiting_glm`，提交 M4.2a–M4.3 会造成已提交代码落后于当前阶段 |
| 需要授权 | AGENTS.md：提交、推送、合并、部署分别按用户授权 |
| 基线成本 | 一旦推进 HEAD 就必须同步迁移基线，且要作为同一次授权操作 |
| 还会再提交 | M4.4 验收后其实现也要进补丁，届时批次需重评 |

**建议**：等 M4.4 正式验收通过后，一次性规划 M4.2a–M4.4 的提交，届时基线只需迁移一次。

## 五、门禁状态

**revision 96，M4.4 `awaiting_glm`，`test.status=not run`，`replacement_authorization=null`。**

本轮未提交、未推送、未改基线、未改 state 内容（只记录本轮核验）。

## 六、收尾

| 项 | 实测 |
|---|---|
| 主工作区 state | `66763214…`，演练前后一致 |
| HEAD | `1fb98db`，未变 |
| 暂存区 | 空 |
| worktree | 2 个（主工作区 + demo），无残留 |
| 55433 / 8099 | 未启动，无监听 |
| 55432 | in production，未触碰 |

## 七、证据

| 内容 | 路径 |
|---|---|
| 本轮验证记录 | .tmp/m42b-c04-ds-20261118/m44-c02-verify10/recheck08-verification.json |
| GPT 的演练记录 | .tmp/m44-recheck08-review-20261125/baseline-rehearsal.json |
| 演练脚本 | .tmp/m44-recheck08-review-20261125/rehearse-baseline.py |
