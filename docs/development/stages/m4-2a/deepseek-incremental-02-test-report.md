# M4.2a candidate-02 Deepseek 增量复测报告

> 只报告本轮真实执行结果。原 candidate-01 报告、原 DS 证据与 GLM 记录均不改写；本轮为坏快照恢复修复的增量独立复测。

## 测试对象与计划

- 任务／Spec 与验收条件：[增量复测交接](incremental-handoff-02.md) 的五项步骤与三处修复预期；[GPT 复核裁定](codex-report-audit.md) 的最小修复要求 1–3；[本步 Spec](spec.md) 中"快照损坏明确失败、保留历史及恢复"的要求。
- 测试角色／实际运行模型：**Deepseek**（本 DSH 会话实际执行）。用户 2026-11-16 明确"GPT 又交给你来进行核验"，交接单亦写明 Deepseek 已获本阶段独立测试指定、可按实际角色继续。**GLM 本步仍为 `not run`，未改写。**
- 是否参与该阶段开发：**否**（candidate-02 修复由 GPT 开发，见[增量交接](incremental-handoff-02.md)）。
- 分支／base／head／暂存：`codex/m3-processing`；base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`；暂存为空；`git diff --check` 退出 0。
- 候选与固定对象：`E:/Codex存储/KEICurator-audits/M4.2a/candidate-02`（冻结 `2026-11-16T07:33:42Z`）。五份清单摘要与 `metadata.json` 声明**全部一致**（`manifest.json` `dae55b22…`、`implementation-manifest.json` `9e75d9a3…`、`delta-from-candidate-01.json` `1cc3336b…`、`change-manifest.json` `6ccaa39f…`、`developer-evidence/manifest.json` `d4cce8bb…`）。
- 继承对象核对：`candidate-01/manifest.json` 等于 metadata 声明的 `5fdf2453…`；`candidate-01/developer-evidence/manifest.json` 等于 `74646579…`；原 DS 证据目录 `manifest.json` 等于 `448ecffd…`。三者均未被改写。
- 逐文件校验（测试前、全部轮次结束后各一次，结果相同）：
  - candidate-02 源树 **1064/1064** 通过（112,984,228 字节，`unlisted=0`）；
  - candidate-02 开发证据 **883/883** 通过（`unlisted=1` 为其自身 `manifest.json`，符合 `self_excluded`）；
  - 实现清单 **173/173**，与当前工作区**逐字节一致（漂移 0）**；
  - candidate-02 完整源树与工作区 **1064/1064 零漂移**；
  - candidate-01 源树 **1060/1060** 仍通过（原候选未被回写）。
- 复验脚本：candidate-02 `developer-evidence/runners/` 的四个脚本与工作区 `.tmp/m42a-20261116/` 现存副本 **SHA 逐一相同**，未改动。
- 环境：2026-11-16 15:40～16:00（Asia/Shanghai）；Windows；Python 3.12.10（`backend/.venv`，无新依赖）、Node 24.21.0、PostgreSQL 18.6；隔离目标 **127.0.0.1:55433 / `kei_curator_test`**（角色 `kei_m3_audit`），每轮首步断言库名与端口。开工时 alembic 为 `0005_official_acquisition`。
- 55432 与 demo：未连接、未改写。本轮无迁移、无网络传输变更、无生产 UI 变更。

## 执行记录

| 轮次 | 命令 | 结果 | 证据 |
|---|---|---|---|
| `deepseek-snapshot-full-001` | `run_checks.py … full` | target/Ruff/format/mypy/ORM 全部 exit 0（76 文件格式、36 源文件类型）；**380 passed / 0 failed / 0 skipped（108.03s）** | `rounds/deepseek-snapshot-full-001/*` |
| `deepseek-snapshot-frontend-001` | `run_checks.py … frontend` | 6 步全部 exit 0；lint 通过、**单元 15 passed / 0 failed / 0 skipped**、tsc 与 Vite build 完成；重生成 `openapi.json` `12043e28…`、`schema.ts` `07da8d80…` 与 candidate-02 冻结版本**逐字节一致** | `rounds/deepseek-snapshot-frontend-001/*` |

两轮 `source-before.json` 与 `source-after.json` **逐一相同**，测试期间源码零漂移。**380 = 355 既有 + 25 新增**，与交接单预期一致；按实际 JUnit 收集记录，未手工补数。

## 修复点独立复验（不复用开发者用例）

自写探针 `probe_snapshot_recovery_02.py`：**10 种损坏 × 3 条独立路径 = 30 个场景**，每种损坏都独立新建来源/资产/订阅/任务；真实 `TestClient(raise_server_exceptions=False)` 加真实 CLI 子进程。

| 路径 | 内容 |
|---|---|
| A | 先损坏 → 读取 → 申请 → CLI fetch |
| B | 先排队 → 损坏 → CLI fetch（验证 failed 真正提交） |
| C | 先排队 → 损坏 → SQL 构造遗留 running → CLI `recover-fetch` → 再申请 |

损坏种类：快照缺失、空对象、非法 SHA、路径型文件名、摘要与 revision 不符、非受控 `final_url`、错误 `requested_url`、错误文件名、非 443 端口、`http://` 终点。

**30/30 场景全部满足不变量**（逐项自动判定，`probe-02-summary.json`）：

- **读模型**：`missing→not_saved`；空对象/非法 SHA/路径文件名/摘要不符/非 443/`http://` → `invalid` 且 `snapshot=null`；仅固定 URL 或文件名不符但形状合法 → `available`（这类由 `_validate` 在执行期拒绝，不属于读模型 invalid，与 GPT 裁定第 1 条一致）。全部 200 可读，无哨兵值、无 Traceback、无 pydantic 字样。
- **申请**：10 种损坏全部 **409** + 固定中文「固定响应快照缺失或校验失败，未导入原件。」；拒绝后尝试数 0；无额外联网（`State.requests` 不变）。
- **执行（B）**：CLI 退出 **1**，`failed` **真正提交**（不再是 running），`error_code=snapshot_unavailable`，错误文案与申请一致，`asset_version_id=null`，尝试数 1，**无新版本、无发布事件**。
- **恢复（C）**：遗留 running 可读，CLI `recover-fetch` 退出 **0**，`interrupted` **真正提交**，`worker_interrupted`，**不需要先修坏行**；随后重新申请仍 **409**；无新版本、无发布事件。
- **证据保全**：所有 30 个场景中，存储行原损坏 JSON、`revision`、`representation` **均未被改写**（逐场景比对入库前后值）。
- **无静默修复**：全程未重抓上游、未替换 latest、未导入任何损坏字节。

补充探针 `probe_history_readable.py`（成功历史的损坏后可用性）：成功后写坏快照 → 任务仍 200 可读、`status=succeeded`、`snapshot_status=invalid`、尝试历史与 `asset_version_id` 完全一致；对应版本仍 200 可读且 SHA 与原件一致；下载仍 **409**（未发布）；`publication_events` 前后 0、版本数 1→1；存储 JSON 保留；再申请 409；**无自动加工**（加工入口 404）。

## 与原 DS 发现的对应

| 原发现（candidate-01） | 复验结果（candidate-02） |
|---|---|
| 申请阶段形状非法 → 500 `Internal Server Error` | 统一 **409 + 固定中文**，无堆栈泄漏 |
| CLI `recover-fetch` 因 `ValidationError` 退出 1 并打印 pydantic 堆栈 | 退出 **0**，`interrupted` 提交，**stderr 为空** |
| 执行期未捕获 `ValidationError`，尝试滞留 `running` | `failed` **真正提交**，`snapshot_unavailable` |
| 需先手工修复坏行才能 recover | **无需修行**即可收口；重新申请仍 409 |

## 发现与判定

1. **三处修复点（读模型状态、错误归因、可恢复性）在本轮独立实测下全部生效，且未突破"不导入坏数据、不自动发布、保留历史与原始证据"的边界。**
2. **`available` 的语义边界已核实并需保持书面限定**：`available` 只表示该元数据可解析且与固定 `revision`/`representation` 一致，**不**证明 CAS 字节完整、许可有效或网络健康；4 个"仅固定 URL/文件名不符"的损坏在读取阶段仍显示 `available`，要到申请/执行才被 `_validate` 拒绝为 `snapshot_unavailable`。这与 GPT 裁定和 Spec 表述一致，不是缺陷；但若后续 UI 直接展示该字段，需保留同款说明。
3. **`_check_view` 的观察快照仍直接 `model_validate`（`subscriptions.py:251`）**：本轮 30 个场景与 380 项回归均未触发（观察行由检查阶段写入已验证对象，且损坏场景只改任务行）。这与原发现同源但范围不同，**不构成本轮失败项**，记录为同类残余风险。
4. 本轮**未重跑**真实上游下载与迁移往返（交接单明确"未变范围可按证据继承"）。原 31/355/15/2 资源 35 步的真实执行证据仍由 candidate-01 冻结对象与 DS 原证据承担，不称本轮新执行。

## 未覆盖与证据边界

- **GLM 本步仍 `not run`。** 本报告为 Deepseek 执行，不改写 GLM 记录。
- 恢复场景中的 `running` 由 SQL 明确构造，**不是杀进程试验**；真实子进程中断的两个用例仍在 380 项全量内（原 31 项官方用例）。
- 未取得真实上游历史修订对；未制造真实上游限流/超时/5xx；DNS 硬截止边界沿用原 Spec 说明。
- 未运行 DSH 浏览器链路：本步无新增生产页面与前端行为变化（仅契约字段新增）。
- 本轮未连接 55432；测试角色对该库认证失败属既有配置，不作"业务库全程未动"的历史证明。
- 自写探针首轮有两处**探针自身缺陷**（`wrong_final_port` 替换为空操作、把 `available` 场景的暴露判为泄漏），已修正预期并重跑，最终结果以 `probe-02-summary.json` 为准；修正过程保留，不隐藏。

## 产物与复现

- 证据目录（仓库外，E 盘）：`E:/Codex存储/KEICurator-audits/M4.2a/deepseek-evidence-incremental-02-20261116T075613Z`。**1202 文件 / 4,093,603 字节**，含两轮完整 `checks`、候选核对结果、探针脚本与结果；`manifest.json`（排除自身）SHA-256 `732ac019309c604db6f42bc2fa4504483f05ab0ca383b728697487e990ea52cd`。
- 秘密扫描：以实际 pw 值及其 URL 编码形式扫描全部 1202 文件，**0 命中**。
- 工作区复现位置：`.tmp/ds-m42a-20261116/`（`verify_candidate_02.py`、`probe_snapshot_recovery_02.py`、`summarize_probe_02.py`、`probe_history_readable.py`、`freeze_evidence_02.py` 及结果 JSON）。
- 未提交、未推送、未合并、未部署；未进入 M4.2b。

## 交回

按交接单交 GPT 复核。结论：**candidate-02 的坏快照恢复修复在本轮独立实测下通过**（380 后端 + 15 前端 + 30 探针场景 + 历史可读性 17 项断言），附两条需书面保持的边界说明与一条同类残余风险（第 3 条）。是否据此判定 M4.2a 通过并进入 HF / M4.2b，由 GPT 按其复核职责裁定。
