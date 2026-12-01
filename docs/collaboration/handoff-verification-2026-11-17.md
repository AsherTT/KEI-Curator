# 交接核对总览（A/B 已拆分，C 暂缓）

日期：2026-11-17。性质：**交接对象的独立前置核对与可执行验收清单**，供未参与开发的独立验收角色直接领取。不是独立验收报告，不改变任何阶段状态。

执行者：本次核对的只读复核（主工作区会话）。本轮**未运行产品数据库/浏览器/后端测试**，未提交、推送、合并，未触碰 55432、未清库、未改 demo。

## 为什么需要这份文档

本页是**总览与导航**。A、B 两线已各自拆分为独立结论文档，可直接交给对应验收角色；C 线核验已按用户指示设为过期，暂缓处理。

| # | 待验收线 | 对象 | 状态 | 独立验收 | 独立结论 |
|---|---|---|---|---|---|
| A | **M4.2b** Hugging Face 固定提交快照 | 仓库外 candidate-03 | `awaiting_glm` | GLM `not run` | [A 线结论](../development/stages/m4-2b/a-line-verification-2026-11-17.md) |
| B | **H1** 文档事实、入口与导航 | 仓库内 26 份文档 | `awaiting_glm` | GLM `not run` | [B 线结论](../development/stages/project-hardening/b-line-verification-2026-11-17.md) |
| C | 会话交接工具（handoff 技能与 hook） | 持续重构中 | **`stale` 暂缓** | `not run` | 见下方 C 线章节 |

**A、B 的完整核验证据与可执行清单在其各自的独立文档中**；本页以下章节保留 A、B 的原始核对记录，作为总览来源。

三条线的共同前置事实：分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，暂存区为空，工作区 72 条状态项（含既有未提交与未跟踪实现）。**不能用整个 HEAD diff 归属任何一条线。**

---

## A 线：M4.2b 固定对象与前置核对

### 固定身份（本轮实测复核）

| 项 | 实测值 |
|---|---|
| 候选路径 | `E:/Codex存储/KEICurator-audits/M4.2b/candidate-03` |
| 源清单 `manifest.json` | `4388c54ae22f9e9ef1cbb02046e76e10bbfa0ad57227017c476ea0cc5e102803` |
| 实现清单 | `0709e99e7d57782c80010c4a59e48fee865ccdd9aaaa15d32bf79f0260e506c7` |
| 增量清单 `delta-from-candidate-02.json` | `5a45500f31e72bb10164f8fce65b490bb55c1a1d5850edc39069cf6d6a08f625` |
| `change-manifest.json` | `46490bd23db69ec737ac44b2eb4c12f9b748d5ed742ca66dbc964fd1c2d13b57` |
| 开发证据清单 | `0f9bdfe33c73d9eb41ebf652fb97e8bd346eb4f969be77a6bd64f8c1dc5a7195` |
| 成员规模 | 1082 源 / 179 实现 / 183 开发证据 |
| DS 复测证据 | `E:/Codex存储/KEICurator-audits/M4.2b/deepseek-test-evidence-03-20261117T100643Z`，938 成员 / 4,314,335 字节，清单 `78d7e22f1202c14a8fb20f17f351f077f938eae4a56a706197a51903211666ad` |
| 受保护入口 | `developer-evidence/work/run_checks.py`，SHA-256 `fb41fde6ad5c5fe0dcc6145b5ab352f93f0ae57b36e2243ed55cadad0ea946c5`（与仓库 `.tmp/m42b-fix-20261117/` 副本一致） |

### 本轮已实测（只读，非验收）

1. 五份清单摘要逐个重算，**全部匹配** metadata 声明。
2. `implementation-manifest.json` 的 **179 个实现成员逐个与工作区比对：0 缺失、0 漂移**（两次独立复算，结论一致）。
3. DS 证据清单 SHA 与 938 成员、4,314,335 字节**完全一致**。
4. `rounds/ds-full-001/pytest.xml`：`tests="478"`，`failures="0"`、`errors="0"`、`skipped="0"`，`testcase` 计数 478，耗时 163.492 秒。
5. 分支移动用例 `test_default_main_keeps_subscription_identity_and_cli_imports_frozen_bytes` **确在该 478 项内**——GPT 对 DS“未覆盖”的更正成立。
6. 用当前 `kei.processing.quality.inspect_content` 复算三份真实原件：README 1490B 通过、historical-a 74565B 通过、**historical-b 84053B 为 `csv.parse` 失败**，与 GPT 的 quarantined 裁定一致。
7. 重导出 `create_app().openapi()` 成功，与 `frontend/openapi.json` **逐字节一致**（115,045 字节）。GPT 记录中“导入崩溃、原因未诊断”一项，实测为宿主沙箱加载 DLL 失败（退出码 `0xC06D007E` = `ERROR_MOD_NOT_FOUND`），**非产品缺陷**，不影响契约比对结论。

### GLM 可执行命令（受保护入口，勿直接跑 `scripts/backend.ps1 check`）

```powershell
# 在主工作区执行；先核对 run_checks.py 与候选清单一致
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
$env:TEMP='E:/Codex存储/KEICurator/.tmp'; $env:TMP=$env:TEMP
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py glm-migration-001 migration --role 'GLM independent tester'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py glm-full-001      full      --role 'GLM independent tester'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py glm-frontend-001  frontend  --role 'GLM independent tester'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py glm-real-003      real      --role 'GLM independent tester'
```

必须换新的 ROUND 名，不得覆盖已有轮次；`--role` 按实际执行者填写。数据库**只用 127.0.0.1:55433/kei_curator_test**；入口会读取受保护配置而不输出凭据。

### 必测矩阵与判据

按 [incremental-handoff-03.md](../development/stages/m4-2b/incremental-handoff-03.md) 的九组矩阵执行：F-1 固定性、元数据精确性、F-2 截止、F-3/F-4 HTTP、F-5 错误语义、真实链路、工程回归、打包隔离、范围保全。

已知边界，验收时**不得**改写成通过：
- DNS 解析与 TCP 建连的系统调用不可硬中断，**不宣称精确 45 秒硬截止**。
- 跨 host CDN 跳转一律拒绝是本步的既定选择，只支持经 HF resolve-cache 的小文件。
- historical-b 的 quarantined 是**正确结果**，不是缺陷；不要为让它“通过”而放宽质量规则。

### 门禁约束

DS 是 M4.2b 原开发者，其 478 项与本次实测**不构成整步独立验收**。GLM 实测 + GPT 核对报告后，M4.2b 方可推进；通过前不进入 M4.2c。

---

## B 线：H1 文档维护

### 固定身份（本轮实测复核）

| 项 | 实测值 |
|---|---|
| 范围清单 | `docs/development/stages/project-hardening/h1-scope.json`，SHA-256 `f90c5f37fb7eb322a5810aabaf001153f6117a5d263059bec9d23cf9d7f39746` |
| 范围成员 | 26 份（含 6 份归档前像、9 份新增 Markdown、17 份修改前像） |
| 检查脚本 | `.tmp/project-hardening-h1/verify.py`，SHA-256 `6899f2829e3b653a89e91ee27b6ef5fb12a98c175fc5535edeeded0b82ed1695` |
| 最终验证记录 | `verification.json`，`2026-11-17T11:47:44Z`，637 处链接、132 入链、148 归档出链、0 失败、exit 0 |
| 基线 | `baseline.json` 1096 个 Git 已跟踪/未忽略未跟踪文件哈希 |

### 本轮已实测（只读，非验收）

1. `h1-scope.json` 的 26 个成员**逐个重算 after-hash 与 before-copy：0 漂移**；范围清单自身 SHA 与 verification 记录一致。
2. 按 `baseline.json` 重算 1096 份文件：**20 个 Markdown 变化、0 个非 Markdown 变化**。H1“零新增产品变更”的主张成立。
   - 其中 17 份属于 H1 范围；另 3 份（`docs/collaboration/skill-sources.md`、`docs/research/README.md`、`project-hardening/execution-dispatch.md`）由并行的交接工具会话在 H1 冻结后追加，**归属 C 线，不计入 H1**。验收 H1 时以 `h1-scope.json` 的 26 份为准，不要把这 3 份算作 H1 越界。
3. 独立重跑本地链接检查（26 份范围内 Markdown）：**503 处本地链接、0 失效**。
4. 三份 M3 历史报告与 before 前像逐行 diff：**恰好 10 行变化，全部为导航路径**；测试结论、署名、执行路径、证据哈希零改动。
5. 入口文档中 `M3待验收 / M4未启动 / 待用户确认` 等过期短句：**检索为空**。
6. M4.2b 门禁在 `current-state.md` 中被保留：`awaiting_glm`、GLM `not run`、下一合法动作明确。
7. 入口体积实测：AGENTS 10,663 → 4,067 字节；current-state 31,136 → 4,436 字节。

### GLM 可执行命令

```powershell
# 先把现有 verification.json / 日志另存为 GLM 自己的证据，再用独立输出名重跑
& .\backend\.venv\Scripts\python.exe -B .tmp/project-hardening-h1/verify.py --output glm-verification-001
```

脚本不连接数据库、不执行产品测试。**必须先保存现有记录**再运行，或改用独立输出文件，避免覆盖开发方证据。

### 必测矩阵与判据

按 [h1-handoff.md](../development/stages/project-hardening/h1-handoff.md) 的八项矩阵：接手导航、产品门禁、维护隔离、事实裁定、历史保全、本地导航、格式与语义、范围零越界。

重点核对：从 AGENTS 一跳或两跳能否找到当前候选、角色规则与 H1；六份归档是否只“加历史提示 + 重定位相对导航”；三份报告是否只改 10 处；仓库外冻结元数据是否如实标为仓库外而非伪装成仓库内链接。

### 门禁约束

H1 是**文档维护**，不启动数据库测试。H1 通过前不进入 H2。H1 通过**不能**替代 M4.2b 独立验收。

---

## C 线：会话交接工具 —— 核验已过期（暂缓）

**状态：`stale`（核验结论已过期，暂不核验）。** 2026-11-17 20:41 用户明确指示：C 线先不核验，留待后续单独处理。

本文件此前记录的 C 线哈希与测试结果**全部作废**，不得作为验收依据。原因：该线在 20:17–20:33 期间持续重构，对象不断漂移——

- `scripts/handoff/runtime.py` 由 12,389B 全量实现改为 435B 兼容转发层
- 实际逻辑迁入可移植技能 `.agent/skills/context-handoff/`（`.agents/skills/context-handoff` 为 Junction，非副本）
- 原 `candidate.json` 的 6 份哈希中 3 份已漂移
- 新增 `test_portability.py`，单元测试由 17 项增至 24 项

因此任何此前记录的 C 线数字都不可信。

### 恢复核验前必须满足

1. 开发方明确停止改动并**重新冻结**对象范围（含前后哈希）。
2. 补齐固定交接单（目前只有 `handoff-automation.md` 与已过期的 `candidate.json`，无验收角色可领取的标准入口）。
3. 交接单需覆盖：范围清单与哈希、开发自检命令、宿主 hook 审核前置条件、真实验收步骤、异常补验项，以及“脚本通过不等于宿主已信任”的边界声明。
4. 重新核验时须记录实际执行模型、会话、冻结时间，并声明宿主 `Settings → Hooks` 审核状态（该审核需人工完成，不得写信任数据库绕过）。

### 当前已知的未验证项（沿用，不作通过依据）

- `desktop_hooks_trust`：`not_verified`
- `automatic_desktop_end_to_end`：`not_run`
- `independent_glm`：`not_run`

---

## 验收人领取须知

1. **一次只领一条线**，各自固定对象独立核对；不要用一条线的通过结论外推另一条。
2. 开工先记录：实际模型/会话、分支、HEAD、暂存状态、对象清单 SHA、以及是否发生并发写入。本轮实测期间确有另一会话并行改写文档（已结束），验收时应重新确认对象未漂移。
3. 结果按 `passed / failed / not run / blocked` 分别记录。**尚未执行写 `not run`，只有确认无法执行并附证据才写 `blocked`。**
4. 报告命名：A 线 `glm-incremental-03-test-report.md`；B 线 `h1-glm-test-report.md`；C 线待交接单确定。报告须登记阶段索引。
5. 验收通过**不自动**授权提交、推送、合并；三者分别按用户授权。

## 本轮未覆盖

- 未执行产品后端全量、浏览器、性能测试；未连接或清理 55432/55433。
- 未运行 `scripts/backend.ps1 check`（该入口仍会加载保留库配置，H4 未修复前不得直接用）。
- 未验证 GLM/DSH 宿主环境、未触发真实自动交接、未做跨客户端自动加载探针。
- 未提交、推送、合并；未修改 demo 实验工作树。

三条线的独立验收均仍为 `not run`。本文件只固定对象、复算已声明证据并给出可执行清单，不构成任何阶段通过。

## 索引登记状态（需 H1 验收后补）

本文件**暂未**登记到 `docs/collaboration/README.md` 与 `docs/README.md`。原因是这两份文件属于 H1 的 26 份冻结范围；本轮登记曾使 H1 范围清单出现 2 处 after-hash 漂移，已回退以保全 H1 证据。

待 H1 独立验收通过（或该两步文件解冻）后，再按[文档管理约定](documentation-guide.md)补登记，并同步更新 `h1-scope.json`。在此之前，本文件可从[当前状态](current-state.md)与本次交接记录到达。
