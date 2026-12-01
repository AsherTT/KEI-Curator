# B 线核验结论：H1 文档事实、入口与导航

核验日期：2026-11-17。核验对象：H1 文档维护（26 份文档）。
核验性质：**只读前置核对**，不是独立验收。本结论不改变 `awaiting_glm` 状态。

核验者：本轮只读复核（主工作区会话）。**未运行产品测试**，未提交、推送、合并，未触碰 55432、未清库、未改 demo。

---

## 一、结论

**B 线改动质量实质过关，但有 1 处文书缺陷必须修正后才能交 GLM。**

- 六份归档副本**忠实**：去掉链接目标后正文**零差异**。
- 三份 M3 历史报告**只改导航**：恰好 8 行、10 个链接目标，结论/署名/证据哈希零改动。
- 产品实现**零变更**：1096 份基线重算，非 Markdown 变化为 0（见第二节说明）。
- **缺陷**：`h1-self-check.md` 命令清单只记 3 轮，磁盘实有 **4 轮**，漏记 `verification-before-pointer`。

H1 独立验收仍为 `not run`。

---

## 二、固定对象身份（本轮实测）

| 项 | 实测值 |
|---|---|
| 范围清单 | `h1-scope.json`，SHA-256 `f90c5f37fb7eb322a5810aabaf001153f6117a5d263059bec9d23cf9d7f39746` |
| 范围成员 | 26 份（17 份修改前像 + 9 份新增），**0 漂移** |
| 检查脚本 | `.tmp/project-hardening-h1/verify.py`，SHA-256 `6899f2829e3b653a89e91ee27b6ef5fb12a98c175fc5535edeeded0b82ed1695` |
| 最终验证记录 | `verification.json`，`2026-11-17T11:47:44Z`，637 链接 / 132 入链 / 148 归档出链 / 0 失败 / exit 0 |
| 基线 | `baseline.json` 1096 个 Git 已跟踪/未忽略未跟踪文件 |

---

## 三、已实测项

### 3.1 归档忠实度（最容易出问题的一环）

六份 `*-before-h1.md` 与精确前像逐行比对，采用**归一化比对**（剥掉横幅、去掉链接目标）：

| 归档 | 原文 | 归档正文 | 判定 |
|---|---:|---:|---|
| agents-before-h1 | 64 行 | 64 行 | 仅链接重定位 |
| current-state-before-h1 | 150 行 | 150 行 | 仅链接重定位 |
| roles-before-h1 | 110 行 | 110 行 | 仅链接重定位 |
| roadmap-before-h1 | 74 行 | 74 行 | 仅链接重定位 |
| platform-design-before-h1 | 283 行 | 283 行 | 仅链接重定位 |
| frontend-readme-before-h1 | 60 行 | 60 行 | 仅链接重定位 |

**正文实质差异合计 0 行**；6 份横幅全部含“仅供追溯”声明。归档未篡改历史。

### 3.2 三份 M3 历史报告

| 报告 | 变化 |
|---|---|
| glm-full-acceptance-code-review.md | 5 行 |
| glm-full-acceptance-test-report.md | 1 行 |
| glm-incremental-01-test-report.md | 2 行 |

合计 8 行，对应 10 个链接目标（部分行含多个链接）。测试结论、署名、执行路径、证据哈希**零改动**；修复后链接失效数为 0。

### 3.3 产品实现保全

按 `baseline.json` 重算 1096 份文件：

- Markdown 变化：**20 份**
- 非 Markdown 变化：**1 份** —— `.gitignore`

> **归属澄清**：`.gitignore` 的改动（新增 `/.agent/skills/` 忽略行，20:29）由并行的交接工具会话产生，**不属于 H1，也不在 H1 的 26 份范围内**。H1 自身的“零新增产品变更”主张成立。验收 H1 时应以 `h1-scope.json` 的 26 份为准。
>
> 20 份 Markdown 中，17 份属 H1 范围；另 3 份（`skill-sources.md`、`research/README.md`、`execution-dispatch.md`）同样由并行会话追加，归属他线。

### 3.4 入口事实与门禁

- 过期短句（`M3待验收`/`M4未启动`/`待用户确认`）检索**为空**。
- M4.2b 门禁在 `current-state.md` 完整保留：`awaiting_glm`、GLM `not run`、下一合法动作明确。
- 入口瘦身真实：AGENTS 10,663 → 4,067 字节；current-state 31,136 → 4,436 字节。
- `verify.py` 的 `archive_preservation` 6/6 true、`report_prose_preserved` 3/3 true，是真实执行的检查。

---

## 四、必须修正的缺陷（1 处）

**`h1-self-check.md` 第 38–40 行的命令记录与实际不符。**

自检列出：
```
verify.py --freeze --output verification-first
verify.py --output verification-second
verify.py --freeze
```
并称“前两轮退出码均为 0”。

磁盘实有 **4 轮**：

| 轮次 | 时间 | links | scope_sha |
|---|---|---:|---|
| verification-first | 11:36:33 | 635 | `ca8df1ae` |
| verification-second | 11:37:08 | 635 | `ca8df1ae` |
| **verification-before-pointer** | **11:38:04** | **635** | **`ced3c7a7`** |
| verification（最终） | 11:47:44 | 637 | `f90c5f37` |

**性质判定：文书缺陷，不是造假。** 依据：4 份记录与日志完整落盘、无删除覆盖痕迹；每轮 `failures: []`、exit 0；漏记那轮反而更严格（AGENTS 指针补齐后重跑）。

**修正要求**：补记该轮并说明 `ced3c7a7 → f90c5f37` 的 scope 变化原因（新增 2 处链接 + 指针行）；随后重新冻结 `h1-scope.json` 并更新 after-hash。属 H1 范围内的文书修正，**无需重跑产品测试**。

---

## 五、验收执行入口（交未参与开发的独立验收者）

```powershell
# 先把现有 verification.json / 日志另存为验收方自己的证据，再用独立输出名重跑
& .\backend\.venv\Scripts\python.exe -B .tmp/project-hardening-h1/verify.py --output <新输出名>
```

脚本不连接数据库、不执行产品测试。**必须先保存现有记录**再运行，或改用独立输出文件，避免覆盖开发方证据。

必测矩阵按 [h1-handoff.md](h1-handoff.md) 的八项：接手导航、产品门禁、维护隔离、事实裁定、历史保全、本地导航、格式与语义、范围零越界。

---

## 六、门禁约束

- H1 是**文档维护**，不启动数据库测试。
- **H1 通过前不进入 H2**。
- H1 通过**不能**替代 M4.2b 独立验收（两线互不替代）。
- 验收通过**不自动**授权提交、推送、合并。

---

## 七、本轮未覆盖

未执行产品数据库、浏览器、后端、性能测试；未运行 `scripts/backend.ps1 check`；未验证 GLM/DSH 宿主环境；未提交、推送、合并；未修改 demo。

B 线独立验收仍为 `not run`。本文件只固定对象、复算已声明证据并给出可执行清单。
