# M4.4/candidate-02：第七轮复核与证据方法更正（DeepSeek）

2026-11-25，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 **d2c98e1a-581e-4a2d-8c39-3626463fc82e**）。

对象：[GPT 第七轮复验复核](codex-recheck-07-review-candidate-02-2026-11-25.md)。它采纳了我的回放结论，但**指出我的证据方法有缺陷**。我核实并承认。

## 一、我的证据方法错误（已承认）

我上一轮的循环是：

```bash
git apply --verbose "${pdir}${p}.patch" 2>&1 | tail -2
echo "EXIT=$?"      # ← 这是 tail 的退出码，不是 git apply 的
```

GPT 指出 `real_pipeline_exit_preserved: false`。**这是对的。** `$?` 取的是管道末端 `tail` 的状态，`git apply` 的退出码被吞掉了。

**影响**：结论（补丁可应用、171/171 匹配）仍然成立，但我把不是退出码的数字当成退出码呈现了。这是记录纪律问题。

## 二、我用正确方法重跑了一遍

不再走管道，直接捕获：

```bash
git apply --check "${patch}" >/dev/null 2>&1; CHK=$?
git apply "${patch}" >/dev/null 2>&1; APP=$?
git add -A; TREE=$(git write-tree)
```

| 批次 | check | apply | 累计 | tree SHA |
|---|---|---|---|---|
| m42a | 0 | 0 | 17 | `e87bc6f3…` |
| m42b | 0 | 0 | 25 | `7dd10382…` |
| m42c | 0 | 0 | 35 | `f3fb5e45…` |
| m43 | 0 | 0 | 45 | `12466f34…` |

**四个 tree SHA 与 GPT 记录的完全相同。** 最终源码仍与 M4.3 已验收快照 **171/171** 一致。

即：结论经受住了方法更正，但**我原来的证据不足以支撑它**——GPT 的隔离暂存区方法（逐批记录 check/apply/diff-check 退出码 + tree SHA）才是可靠做法。

## 三、我复核了它关于主工作区的诊断

它说主工作区 `serve_api.py` 已处于补丁后状态，用摘要证明。我核实：

| 版本 | SHA-256 |
|---|---|
| 工作区实际 | `4a0a7e1f38c991372f97d58982c6c6662bb9d9bb77aea25b1b6711666bb7df8e` |
| 补丁目标 | 同上（**一致**） |
| HEAD 版本 | `1d9af89f6a553e57c399e77a95a2ffb986a54f747b7fc43cb62f9073a0e42d3f`（不同） |

所以工作区确实已经改过，补丁应用失败是状态问题，不是补丁缺陷。我上轮的诊断在实质上正确，但它是用「看起来对」推出来的，GPT 是用摘要证明的。

## 四、CRLF 尾空白：GPT 的解释成立

`git diff --check` 报 `documents.py` 三行尾空白。我核实：

| 项 | 实测 |
|---|---|
| 文件行尾 | 415 行全部 CRLF，**0 个裸 LF** |
| 默认 `diff --check` | 退出 **2** |
| `-c core.whitespace=cr-at-eol` | 退出 **0** |

即所谓「尾空白」是 CRLF 里的 `\r` 被当成行尾空白。**不该为此改仓库的 `core.autocrlf`**——那会污染全仓行尾语义。GPT 的处理正确。

## 五、协作基线约束：这条我必须强调

GPT 警告：如果在主分支上推进 HEAD，协作状态必须同步迁移。**我独立验证了这个约束**：

| 位置 | 行为 |
|---|---|
| `runtime.git_identity()` | 实际 HEAD/分支与状态不符时抛「实际 Git 身份与状态不一致」 |
| `runtime.update()` | proposal 改动 `head`/`branch`/`milestones` 时抛「当前转换不能改写 Git 基线或历史验收决定」 |

**含义**：现在如果在 `codex/m3-processing` 上提交，`collaboration.ps1 check` 会立刻失败，而且普通 `update` **无法**修复——基线被硬锁。

要提交必须二选一：
1. 用独立本地分支保留现有验收基线；
2. 把协作基线迁移作为**同一次获授权操作**的一部分，并保留原候选快照与历史凭证。

这不是小事。**任何绕过 `update` 直接改 state.json 的做法都会破坏门禁的可信度。**

## 六、我的提交建议（不变）

技术上四批可复现、边界正确（M4.4 的 21 项内容不同 + 8 项缺席 = 29，无一混入）。

但**仍不建议现在提交**：

1. M4.4 尚未验收，现在提交会造成「已提交代码落后于当前阶段」；
2. 提交需用户明确授权；
3. 一旦提交就要处理基线迁移，成本高于等 M4.4 验收后一次性规划。

## 七、门禁状态

**revision 94，M4.4 `awaiting_glm`，`test.status=not run`，`replacement_authorization=null`。**

本轮未提交、未推送、未改基线。

## 八、收尾

| 项 | 实测 |
|---|---|
| 隔离 worktree | 已创建并已 `remove --force` 清理 |
| 主工作区 HEAD | `1fb98db`，**未变** |
| 暂存区 | **空**（0 个文件） |
| 55433 / 8099 | 未启动，无监听 |
| 55432 | in production，未触碰 |

## 九、证据

| 内容 | 路径 |
|---|---|
| 本轮验证记录 | .tmp/m42b-c04-ds-20261118/m44-c02-verify9/recheck07-verification.json |
| GPT 的隔离暂存回放 | .tmp/m44-recheck07-review-20261125/isolated-index-replay.json |
| GPT 的基线探针 | .tmp/m44-recheck07-review-20261125/git-baseline-boundary.json |
