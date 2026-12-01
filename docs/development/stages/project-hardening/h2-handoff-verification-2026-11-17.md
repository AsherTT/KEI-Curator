# H2 交接单核验结论

核验日期：2026-11-17。核验对象：H2 状态、上下文与检查入口，候选 **H2/candidate-02**。
核验性质：**只读前置核对**，不是独立验收。本结论不改变 `awaiting_glm` 状态。

核验者：本轮只读复核（主工作区会话）。未运行产品数据库/后端/浏览器测试，未提交、推送、合并，未触碰 55432/55433，未改 demo。

---

## 一、结论

**H2 交接单质量高，对象完整，可直接交 GLM 独立验收。**

五条最小命令全部实跑 exit 0；30 项行为测试独立复跑全部通过；交接单声称的证据文件全部存在且内容相符；原 hook handler 保全验证通过；跨目录 context 运行正常。

**发现 1 处冻结后漂移，但判定为良性且由他线引起**（详见第四节），不阻塞验收。

GLM 独立验收与其报告复核仍为 `not run`。

---

## 二、固定对象核验（全部匹配）

| 项 | 实测 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| state revision | 4 |
| `h2-implementation-02.json` SHA-256 | `66725b2654fb32329e2e4017cdd23d30dc0ecf4b45d636e2402d6f682e2a8a58`（与交接单及 `context` 输出一致） |
| `h2-scope.json` SHA-256 | `f60e3ceb6cb8bd69197d099f77f446bc53c0f00f9bc6c3901f186f1d22b782a5` |
| 实现成员 | 5 个，**逐个匹配，0 漂移** |
| 完整交付范围 | 18 份，**17 份匹配**（1 份见第四节） |
| E 盘范围快照 | `candidate-02-r2` 存在，含 baseline-before / source / developer-evidence / 三份清单 |

5 个实现成员：`scripts/collaboration/runtime.py`、`test_runtime.py`、`scripts/collaboration.ps1`、`.codex/hooks.json`、`docs/collaboration/state.schema.json`。

---

## 三、实际执行结果

### 3.1 交接单列出的五条最小命令

| # | 命令 | 结果 |
|---|---|---|
| 1 | `collaboration.ps1 context` | exit 0 |
| 2 | `collaboration.ps1 check` | exit 0，`passed revision=4; 候选及投影一致；不授予 Git 权限` |
| 3 | `test_runtime.py` | **30 tests / OK**，exit 0，4.45 秒 |
| 4 | `ruff check scripts/collaboration` | `All checks passed!`，exit 0 |
| 5 | `ruff format --check` | `2 files already formatted`，exit 0 |

### 3.2 30 项行为测试（独立复跑，非引用开发方数字）

全部 30 项逐一列出并确认 ok，涵盖交接单矩阵的八个面向。抽查断言强度：

- `test_two_concurrent_updates_only_one_wins`：**真实启动两个子进程**竞争同一 revision，断言退出码排序为 `[0, 1]`、最终 revision 为 2——不是模拟。
- `test_stale_revision_does_not_write`：断言旧 revision 抛错且**状态文件字节不变**。
- `test_missing_evidence_rejects_and_does_not_write`：删证据文件后断言拒绝且状态字节不变。
- `test_developer_cannot_be_tester`：匹配错误信息 `独立验收栏`。
- `test_same_model_child_cannot_replace_glm`：匹配 `同模型`。
- `test_not_run_or_blocked_cannot_be_accepted`：对 `not run`/`blocked`/`failed` 三种状态逐一断言拒绝。

### 3.3 Hook 实测

按 `.codex/hooks.json` **原样 command** 经 Windows cmd + stdin JSON 执行：

| handler | exit | 输出长度 | 声明上限 | 判定 |
|---|---:|---:|---:|---|
| 原 handoff（700 上限） | 0 | 330 | 700 | OK |
| H2 新增（2000 上限） | 0 | 1150 | 2000 | OK |

H2 handler 输出含两条任务、候选、实现摘要、门禁与下一动作，内容与 `state.json` 一致。

### 3.4 跨目录运行

从 `E:/Codex存储` 与 `E:/` 两处外部目录经 PowerShell 入口执行 `context`，均 exit 0 并返回完整 revision 4 上下文。

### 3.5 原 handler 保全

事件级比对 H2 前像与当前 `.codex/hooks.json`：

- `PostToolUse`：1 → 1，**原 handler 保留**
- `PreCompact`：1 → 1，**原 handler 保留**
- `SessionStart`：1 → 2，原 handler 保留，**仅新增 1 个**

交接单“只追加一个 SessionStart handler”的声明成立。

### 3.6 证据文件

自检声称的 20 份日志/记录**全部存在**，含 `unit-final.log`、`ruff-final.log`、`format-final.log`、`state-check.log`、`context-cli.log`、5 份 `hook-*.log`、`candidate-transitions.log`、`git-status-before/after.txt`、`snapshot-location-failure-note.txt` 等。

`verification.json` 记录：`implementation_zero_drift: True`、`product_m42b_members_checked: 179`、`checked_local_links: 297`、`broken_local_links: []`、`original_handoff_handlers_preserved: True`、`real_desktop_hook: not run`、`independent_glm: not run`、14 条命令、exit 0。

---

## 四、发现：1 处冻结后漂移（良性，不阻塞）

**`AGENTS.md` 与 `h2-scope.json` 记录的 after 哈希不一致。**

| 项 | 值 |
|---|---|
| scope 记录 | `4473adcddae552b8855073b532bdd164acc83eb43292da61f12995b3dfcbe6b7` |
| 当前实际 | `4ef05f046f0fa2271839de89dce7e6e1517e2ef4b0beeea80e0b5f7b0d16301f` |
| 冻结时间 | 21:39:15 |
| 当前 mtime | 21:48:41（**冻结后 9 分钟**） |

**唯一差异**（冻结版 vs 当前，共 2 行）：

```
- 读取 kei-handoff 技能（旧路径 .agents/skills/kei-handoff/SKILL.md，现已不存在）
+ 读取 context-handoff 技能（新路径 .agents/skills/context-handoff/SKILL.md，存在）
```

**判定为良性，理由三条：**

1. **修复了失效链接**。旧路径 `.agents/skills/kei-handoff/SKILL.md` 当前**已不存在**（技能迁移为 `context-handoff`）；若不改，AGENTS 该行是死链。
2. **不属于 H2 实现**。`AGENTS.md` 不在 5 个实现成员中，是交付范围文档；五实现成员实测 0 漂移。
3. **不破坏门禁**。`collaboration.ps1 check` 仍 exit 0（`候选及投影一致`），因为 check 校验的是实现清单，不是 scope 文档哈希。

**但需处理**：`h2-scope.json` 的 `AGENTS.md` after 哈希已过期。建议由开发方在 H2 范围内重新冻结该条目，或明确标注“该行由并行技能迁移修正，非 H2 成果”。否则 GLM 按 scope 逐项核对时会报不一致。

---

## 五、验收执行入口

```powershell
# TEMP/TMP 与所有输出在 E 盘，保存自己的日志，不覆盖开发结果
$env:TEMP='E:/Codex存储/KEICurator/.tmp'; $env:TMP=$env:TEMP
./scripts/collaboration.ps1 context
./scripts/collaboration.ps1 check
./backend/.venv/Scripts/python.exe -X utf8 -B scripts/collaboration/test_runtime.py
./backend/.venv/Scripts/python.exe -X utf8 -B -m ruff check scripts/collaboration
./backend/.venv/Scripts/python.exe -X utf8 -B -m ruff format --check scripts/collaboration
```

状态转换、错误注入、并发使用 E 盘隔离 fixture；**勿为测拒绝路径改真实 `state.json`**。行为测试只在临时 Git fixture 创建空提交，不修改主仓历史。

报告建议 `h2-glm-test-report.md`，记录实际模型/会话、候选清单摘要、命令时间/退出码、日志、前后哈希和未覆盖项，并登记阶段索引。

---

## 六、GLM 必测矩阵（照交接单）

| 面向 | 判据 |
|---|---|
| 接手上下文 | context/check 从项目内和外部目录运行；拿到两条任务、实现摘要、spec/交接及合法下一步；数据超上限不能静默截掉门禁 |
| 状态/投影 | schema 版本、字段、引用/摘要、Git 身份/投影漂移均拒绝；render 可恢复投影 |
| 证据 | 缺证据、错候选、未执行必测项/非零退出、未复核均不能 accepted；失败不写原状态 |
| 身份与独立性 | 原开发者、同模型子代理、未核实/错会话身份拒绝；替代 GLM 授权绑定本阶段，**不能复用 H1 用户特例** |
| 历史与范围 | 开发历史不删除；matrix/spec/Git 基线不借状态推进改写；未跟踪/删除项验证；换候选回开发态并清空旧结果 |
| 并发与恢复 | 旧 revision 拒绝；两个 CLI 进程同 revision 只有一个成功；活锁不抢；JSON 已提交但投影失败可恢复 |
| 真实 hook | 经宿主审核后记录 SessionStart 实际触发与模型实际收到的 revision/门禁；startup/resume/compact/fork 按适用事件现场验证，未触发项明确 `not run` |
| 保全 | 原 handoff handler/技能/账本和产品候选不改；M4.2b 独立门禁保留；验收不自动授权 commit/push |

---

## 七、未覆盖与门禁

**H2 自检已明确标注的 `not run` 项（不得写成通过）：**

- 新 SessionStart handler 的**真实桌面触发**
- **宿主审核**（需人工在 Settings → Hooks 完成）
- **恢复后模型实际读到上下文**
- 其它 DSH 客户端启动机制

手工命令通过**不能**替代上述结果。

**门禁约束：**

- 需未参与 H2 开发的 GLM 实际验收 → GPT 核对报告后方可推进。
- **H2 通过前不进入 H3。**
- H2 通过**不能**替代 M4.2b 产品验收（M4.2b 仍 `awaiting_glm`）。
- 验收通过**不自动**授权提交、推送、合并。
- H1 的用户特例**不外推**本步。

---

## 八、本轮未覆盖

未运行产品数据库、后端全量、浏览器、性能测试；未连接或清理 55432/55433；未改 demo；未提交、推送、合并；未验证宿主 hook 审核与真实桌面触发。

H2 独立验收仍为 `not run`。本文件只固定对象、复算已声明证据并给出可执行清单。
