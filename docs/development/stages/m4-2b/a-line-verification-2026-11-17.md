# A 线核验结论：M4.2b Hugging Face 固定提交快照

核验日期：2026-11-17。核验对象：M4.2b candidate-03。
核验性质：**只读前置核对**，不是独立验收。本结论不改变 `awaiting_glm` 状态，不构成阶段通过。

核验者：本轮只读复核（主工作区会话）。**未运行产品后端/数据库/浏览器测试**，未提交、推送、合并，未触碰 55432、未清库、未改 demo。

---

## 一、结论

**A 线对象完好，可交独立验收，无需修复。**

五份清单摘要全部匹配，179 个实现成员与当前工作区**零漂移**，DS 复测证据 938 成员完整。GPT 此前裁定的技术结论（candidate-03 修复通过）在代码层面成立。

**整步独立验收仍为 `not run`。** DS 是 M4.2b 原开发者，其 478 项与本次核对均不构成整步独立验收。

---

## 二、固定对象身份（本轮实测）

| 项 | 实测值 |
|---|---|
| 候选路径 | `E:/Codex存储/KEICurator-audits/M4.2b/candidate-03` |
| 状态 | `awaiting_glm` |
| 成员规模 | 1082 源 / 179 实现 / 183 开发证据 |
| `manifest.json` | `4388c54ae22f9e9ef1cbb02046e76e10bbfa0ad57227017c476ea0cc5e102803` |
| `implementation-manifest.json` | `0709e99e7d57782c80010c4a59e48fee865ccdd9aaaa15d32bf79f0260e506c7` |
| `delta-from-candidate-02.json` | `5a45500f31e72bb10164f8fce65b490bb55c1a1d5850edc39069cf6d6a08f625` |
| `change-manifest.json` | `46490bd23db69ec737ac44b2eb4c12f9b748d5ed742ca66dbc964fd1c2d13b57` |
| `developer-evidence/manifest.json` | `0f9bdfe33c73d9eb41ebf652fb97e8bd346eb4f969be77a6bd64f8c1dc5a7195` |
| DS 复测证据 | `.../deepseek-test-evidence-03-20261117T100643Z`，938 成员，清单 `78d7e22f1202c14a8fb20f17f351f077f938eae4a56a706197a51903211666ad` |
| 受保护入口 | `developer-evidence/work/run_checks.py`，SHA-256 `fb41fde6ad5c5fe0dcc6145b5ab352f93f0ae57b36e2243ed55cadad0ea946c5` |

---

## 三、已实测项（全部为只读复算）

1. **五份清单摘要**逐个重算，与 `metadata.json` 声明**全部匹配**。
2. **179 个实现成员**逐个与工作区比对：**0 缺失、0 漂移**（多轮独立复算结论一致）。
3. **DS 证据清单** SHA 与 938 成员、4,314,335 字节**完全一致**。
4. **478 项 JUnit**：`rounds/ds-full-001/pytest.xml` 为 `tests="478"`，`failures="0"`、`errors="0"`、`skipped="0"`，`testcase` 计数 478，耗时 163.492 秒。
5. **分支移动用例**：`test_default_main_keeps_subscription_identity_and_cli_imports_frozen_bytes` **确在该 478 项内**，GPT 对 DS“未覆盖”的更正成立。
6. **三份真实原件质量复算**（用当前 `kei.processing.quality.inspect_content`）：

| 原件 | 字节 | SHA-256 前缀 | 复算结果 |
|---|---:|---|---|
| 默认 main README | 1,490 | `5e8b91b0…` | 通过 |
| historical-a CSV | 74,565 | `7d431803…` | 通过 |
| historical-b CSV | 84,053 | `f7567164…` | **`csv.parse` 失败** |

historical-b 的 quarantined 是**正确结果**，不是缺陷。验收时不得为让它“通过”而放宽质量规则。

7. **OpenAPI 契约比对**：重导出 `create_app().openapi()` 成功，与 `frontend/openapi.json` **逐字节一致**（115,045 字节）。

   > 附注：GPT 评估报告中“导入崩溃、原因未诊断”一项，本轮已定位为宿主沙箱加载 DLL 失败（退出码 `0xC06D007E` = `ERROR_MOD_NOT_FOUND`），**非产品缺陷**，不影响契约比对结论。

---

## 四、代码层面技术断言复核

除哈希外，本轮实际调用了实现代码验证 GPT 裁定的关键技术点：

| 断言 | 实测 |
|---|---|
| F-2 总截止常量 | `TOTAL_TIMEOUT = 45.0` |
| F-2 跨阶段共用预算 | `_read_bounded` 含 `deadline` 参数与 `monotonic()` 检查，**成立** |
| 文件/元数据上限 | `MAX_FILE_BYTES = 1048576`、`MAX_META_BYTES = 1048576` |
| F-4 传输头拒绝 | `_read_bounded` 覆盖 `transfer-encoding`/`content-length`/`chunked`/`identity`/`content-encoding` |
| 跨 host 跳转 | `_is_allowed_jump` 只允许同仓库、同 SHA、同路径的 resolve-cache；跨 host 一律拒绝，**成立** |

---

## 五、验收执行入口（交未参与开发的独立验收者）

```powershell
# 在主工作区执行；先核对 run_checks.py 与候选清单一致
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
$env:TEMP='E:/Codex存储/KEICurator/.tmp'; $env:TMP=$env:TEMP
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py <新ROUND名> migration --role '<实际执行者>'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py <新ROUND名> full      --role '<实际执行者>'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py <新ROUND名> frontend  --role '<实际执行者>'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py <新ROUND名> real      --role '<实际执行者>'
```

必须使用**新的 ROUND 名**，不得覆盖已有轮次。数据库**只用 127.0.0.1:55433/kei_curator_test**；入口读取受保护配置而不输出凭据。禁止直接运行会加载保留库配置的 `scripts/backend.ps1 check`。

必测矩阵按 [incremental-handoff-03.md](incremental-handoff-03.md) 的九组执行：F-1 固定性、元数据精确性、F-2 截止、F-3/F-4 HTTP、F-5 错误语义、真实链路、工程回归、打包隔离、范围保全。

---

## 六、已知边界（不得改写成通过）

- **DNS 解析与 TCP 建连**的系统调用不可硬中断，**不宣称精确 45 秒硬截止**。
- **跨 host CDN 跳转一律拒绝**是本步既定选择，只支持经 HF resolve-cache 的小文件。
- **historical-b 的 quarantined 是正确结果**，不是缺陷。
- 不支持 model 仓库、整库下载、gated/私有仓库。

---

## 七、门禁约束

- DS 为 M4.2b 原开发者，其 478 项与本轮核对**不构成整步独立验收**。
- 需未参与本步开发的 GLM 实际验收 → GPT 核对报告后，M4.2b 方可推进。
- 通过前**不进入 M4.2c**（Roboflow 仅完成开工准备与 Spec 草案，未开发）。
- 验收通过**不自动**授权提交、推送、合并。

---

## 八、本轮未覆盖

未执行产品后端全量、数据库迁移、浏览器、性能测试；未连接或清理 55432/55433；未提交、推送、合并；未修改 demo 实验工作树。

A 线独立验收仍为 `not run`。本文件只固定对象、复算已声明证据并给出可执行清单。
