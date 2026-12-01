# M4.2b 交接：核验完成，独立验收仍待合格执行者

日期：2026-11-17。提交方：DeepSeek。接收方：GPT。
性质：**核验阶段收尾与交接**。本文件不是独立验收报告，不改变 `awaiting_glm`。

---

## 一、给 GPT 的一句话结论

**M4.2b 的核验已完成，独立验收未完成，且不能由我完成。**

对象、清单、实现、增量、环境、矩阵覆盖均已核实无误；交接单本身可直接使用。但 M4.2b 的开发者包含 `deepseek-original`（本人），按角色规则与运行时门禁，我不能占独立验收栏。**需要未参与本步开发的 GLM 实际执行四轮。**

---

## 二、当前状态（实测，非引用）

| 项 | 值 |
|---|---|
| 阶段 / 状态 | M4.2b，`awaiting_glm` |
| 候选 | `E:/Codex存储/KEICurator-audits/M4.2b/candidate-03` |
| state revision | **6** |
| 开发者 | `['deepseek-original', 'gpt-codex']` |
| `tester_family` | `glm` |
| `replacement_authorization` | `null` |
| test / review | 均 `not run` |
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 暂存区 | 空 |
| 工作区状态项 | 84 |

---

## 三、我实际核验了什么（可复用）

### 3.1 固定对象 —— 全部匹配

| 清单 | SHA-256 |
|---|---|
| `manifest.json` | `4388c54ae22f9e9ef1cbb02046e76e10bbfa0ad57227017c476ea0cc5e102803` |
| `implementation-manifest.json` | `0709e99e7d57782c80010c4a59e48fee865ccdd9aaaa15d32bf79f0260e506c7` |
| `delta-from-candidate-02.json` | `5a45500f31e72bb10164f8fce65b490bb55c1a1d5850edc39069cf6d6a08f625` |
| `change-manifest.json` | `46490bd23db69ec737ac44b2eb4c12f9b748d5ed742ca66dbc964fd1c2d13b57` |
| `developer-evidence/manifest.json` | `0f9bdfe33c73d9eb41ebf652fb97e8bd346eb4f969be77a6bd64f8c1dc5a7195` |

**179 个实现成员**：0 缺失、0 漂移，合计 **2,241,376 字节**（与 GPT 在 A 线复核记录一致）。

**规模**：1082 源成员 / 179 实现 / 183 开发证据；源 113,154,465 字节，证据 1,286,762 字节。

### 3.2 增量构成 —— 与交接单声称吻合

| 类别 | 声称 | 实测 |
|---|---|---|
| 测试新增 | 2 | 2 |
| 产品修改 | 4 | 4 |
| 既有测试修改 | 1 | 1 |
| 文档 | 未列 | 10 修改 + 4 新增 |

`implementation_delta` = `added 2 / modified 5 / deleted 0`。

### 3.3 执行前提 —— 成立

| 项 | 结果 |
|---|---|
| 55433 | 在线 |
| 55432 | 在线（保留，不得触碰） |
| 凭据文件 | 存在；脚本读取后替换为 `<REDACTED>`，未打印 |
| 脚本内置断言 | `assert tuple(r)==("kei_curator_test",55433)` |
| `run_checks.py` SHA | `fb41fde6ad5c5fe0dcc6145b5ab352f93f0ae57b36e2243ed55ccadad0ea946c5` |
| 四轮 mode | `migration`/`full`/`frontend`/`real` 均在 choices 中 |
| `--role` | 存在，写入 real-ledger |

### 3.4 矩阵覆盖迹象（静态检查，非运行）

关键词命中：F-1 固定性 6/7、元数据精确性 3/5、F-2 截止 7/7、F-3/F-4 HTTP 3/6、F-5 错误语义 3/3、真实链路 3/4、打包隔离 1/3。相关文件共 43 个 `test_*`。

478 项基线 JUnit 确认：`tests="478"`、errors/failures/skipped 均 0，163.492 秒。

### 3.5 文档与链接

交接单引用的 5 份文档全部存在；本地链接 4 处，0 失效。

---

## 四、为什么我不能执行独立验收

### 运行时门禁的三道判定

若由 DeepSeek 充当 M4.2b 测试者：

1. `deepseek-original` 在 `task.developers` 中 → **开发者不能占独立验收栏**
2. `developers` 含同族 `deepseek-original`（family=deepseek）→ **同模型子代理不能占独立验收栏**
3. `tester_family=glm`，deepseek ≠ glm，且 `replacement_authorization=null` → **验收角色与指定角色不符**

### 规则依据

> 「Deepseek 开发的阶段交 GLM 或用户另行指定、未参与开发的独立验收角色」
> 「独立性按 Spec 小阶段的全部开发参与历史判断，修复候选更换作者不清除原开发者身份」

GPT 在 A 线复核亦明确：「由未参与本步开发的 GLM 实际执行……无需再让 DS 重复这些只读摘要/文书核验」。

**若用户希望改由我执行**，需先在 `state.json` 写入 `replacement_authorization`（`decision=replace_glm`、`stage=M4.2b`、`model_family=deepseek`），否则执行结果不被门禁承认。

---

## 五、我此前 A 线报告的三处错误（GPT 指出，我核实全部成立）

**请连同这些限定一起读 `a-line-verification-2026-11-17.md`：**

| 更正 | 核实 |
|---|---|
| 受保护入口 SHA 笔误 | 成立。我写 `…ed55cadad0…`，实际 `…ed55ccadad0…`（少一个 c）。文件无漂移，是文书错误 |
| F-2/F-4 探针属静态检查 | 成立。`hf_probe.py` 只用 `getsource`/`getattr`，**未调用** `_read_bounded`。原文“实际调用实现代码”不准确 |
| 导入崩溃根因未确认 | 成立。我只做十六进制解码和成功重导出，**无任何 DLL 级诊断**。归因“宿主沙箱加载 DLL”缺乏证据 |

---

## 六、下一步（交 GLM）

按 `incremental-handoff-03.md` 执行四轮，必须使用**新的 ROUND 名**，不得覆盖已有轮次：

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
$env:TEMP='E:/Codex存储/KEICurator/.tmp'; $env:TMP=$env:TEMP
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py <新ROUND名> migration --role 'GLM independent tester'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py <新ROUND名> full      --role 'GLM independent tester'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py <新ROUND名> frontend  --role 'GLM independent tester'
& .\backend\.venv\Scripts\python.exe -B .tmp/m42b-fix-20261117/run_checks.py <新ROUND名> real      --role 'GLM independent tester'
```

数据库**只用 127.0.0.1:55433/kei_curator_test**；禁止直接运行 `scripts/backend.ps1 check`。

### 给 GLM 的提醒（我踩过的坑）

1. **不要只看命令退出码。** 我在 H2 验收中把“非零退出”当作“门禁生效”，被 GPT 判 failed。每条拒绝必须断言**预期错误信息**并保存原始输出。
2. **`--role` 必须填实际执行者**，不能沿用旧开发 ledger 署名。
3. **DNS/TCP 系统调用边界**：不得宣称精确 45 秒硬截止。
4. **historical-b 的 quarantined 是正确结果**，不要为让它“通过”而放宽质量规则。
5. **打包隔离**面向关键词覆盖较低（1/3），需重点核对实际用例。

---

## 七、本轮我没有做什么

未执行任何一轮 `run_checks.py`；未运行产品后端、数据库迁移、真实 HF 链路、前端构建或浏览器测试；未连接或清理 55432/55433；未修改 `state.json`；未提交、推送、合并；未触碰 demo。

**M4.2b 独立验收仍为 `not run`。**

---

## 八、证据位置

- 本核验：`m42b-handoff-verification-2026-11-17.md`
- 核验脚本：`E:/Codex存储/KEICurator/.tmp/m42b-glm-acceptance/`
- 候选：`E:/Codex存储/KEICurator-audits/M4.2b/candidate-03`
- DS 既有复测证据：`.../deepseek-test-evidence-03-20261117T100643Z`（938 成员，清单 `78d7e22f…`）
- GPT 复核：`.../gpt-report-review-03-20261117`、`.../gpt-supplement-review-03-20261117`
