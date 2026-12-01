# M4.2b 交接单核验结论

核验日期：2026-11-17。核验对象：[incremental-handoff-03.md](incremental-handoff-03.md)，candidate-03。
核验者：**DeepSeek**。核验性质：**只读前置核对**，不是独立验收。

> **重要前提**：M4.2b 的开发者包含 `deepseek-original`，即本人。按项目规则，**我不能承担本步独立验收**。本文件只核对交接单的对象与事实是否准确、是否可执行，不构成验收结论。

---

## 一、结论

**交接单本身质量高、事实准确、可直接交 GLM 执行。**

- 五份清单摘要全部匹配
- 179 个实现成员零漂移，字节数与 GPT 复核完全一致
- 交接单声称的增量构成（2 测试新增 / 4 产品 / 1 既有测试修改）与实际完全吻合
- 引用的文档与链接全部可达，四轮命令参数与脚本实际定义一致
- 环境前提成立（55433/55432 均在线，凭据从受保护文件读取）

**但独立验收仍为 `not run`**，因为合格执行者（未参与开发的 GLM）尚未执行。我不能替代。

---

## 二、独立性问题（核心结论）

### 状态中的事实

| 项 | 值 |
|---|---|
| M4.2b `developers` | `['deepseek-original', 'gpt-codex']` |
| `tester_family` | `glm` |
| `replacement_authorization` | `null`（无用户指定替代） |
| `deepseek-original` 的 family | `deepseek` |

### 按运行时门禁逻辑判定

若由 DeepSeek 充当 M4.2b 测试者，**三道判定全部拒绝**：

1. `deepseek-original` 在 `task.developers` 中 → **开发者不能占独立验收栏**
2. `developers` 含同族 `deepseek-original` → **同模型子代理不能占独立验收栏**
3. `tester_family = glm`，deepseek ≠ glm，且无 `replacement_authorization` → **验收角色与指定角色不符**

### 角色规则依据

> 「Deepseek 开发的阶段交 GLM 或用户另行指定、未参与开发的独立验收角色」
> 「独立性按 Spec 小阶段的全部开发参与历史判断，修复候选更换作者不清除原开发者身份」

GPT 在 [A 线复核](codex-a-line-review-2026-11-17.md) 中也明确：「由未参与本步开发的 GLM 实际执行……**无需再让 DS 重复这些只读摘要/文书核验**」。

### 结论

**我不执行 M4.2b 独立验收。** 若用户希望我承担，需先由用户明确指定替代授权（`replacement_authorization` 指向 `decision=replace_glm`、`stage=M4.2b`、`model_family=deepseek`），否则即使执行也不被门禁承认，且违反角色规则。

---

## 三、固定对象核验（全部匹配）

| 项 | 实测 |
|---|---|
| 候选路径 | `E:/Codex存储/KEICurator-audits/M4.2b/candidate-03` |
| 状态 | `awaiting_glm` |
| 成员规模 | 1082 源 / 179 实现 / 183 开发证据 |
| 源字节 | 113,154,465 |
| 证据字节 | 1,286,762 |

**五份清单摘要逐个重算，全部匹配**：`manifest.json`、`implementation-manifest.json`、`delta-from-candidate-02.json`、`change-manifest.json`、`developer-evidence/manifest.json`。

**179 个实现成员**：0 缺失、0 漂移，工作区合计 **2,241,376 字节**——与 GPT 复核记录的数字完全一致。

---

## 四、交接单声称的增量构成（核实吻合）

| 类别 | 交接单声称 | 实测 |
|---|---|---|
| 测试新增 | 2 | 2（`test_huggingface_acquisition.py`、`test_huggingface_http.py`） |
| 产品修改 | 4 | 4（`huggingface.py`、`acquisition.py`、`releases.py`、`subscriptions.py`） |
| 既有测试修改 | 1 | 1（`test_releases.py`） |
| 文档 | 未具体列 | 10 修改 + 4 新增 |

`implementation_delta` 为 `added 2 / modified 5 / deleted 0`，与上述一致。`delta_counts` 为 `6/15/0`，含文档。

交接单关于「`delta-from-candidate-02.json` 与本轮增量、`change-manifest.json` 含此前全部未提交范围，两者不可混称」的提醒准确。

---

## 五、执行前提核验

| 项 | 结果 |
|---|---|
| 55433 端口 | 在线 |
| 55432 端口 | 在线（保留库，不得触碰） |
| 凭据文件 `M3/independent-runtime/secrets/pw.txt` | 存在（未读取内容、未打印） |
| 凭据处理方式 | 脚本从文件读取，输出前替换为 `<REDACTED>` |
| 脚本内置数据库断言 | 有：`assert tuple(r)==("kei_curator_test",55433)` |
| `run_checks.py` 与候选副本 | SHA 一致，`fb41fde6ad5c5fe0dcc6145b5ab352f93f0ae57b36e2243ed55cadad0ea946c5` |
| 四轮 mode 参数 | `migration`/`full`/`frontend`/`real` 均在脚本 choices 中 |
| `--role` 参数 | 存在，写入 real-ledger |

---

## 六、必测矩阵覆盖迹象

测试文件中矩阵关键词命中情况（静态检查，非运行验证）：

| 面向 | 关键词命中 |
|---|---|
| F-1 固定性 | 6/7（frozen、branch、identity、recover、interrupt） |
| 元数据精确性 | 3/5（paths-info、directory、feature/data） |
| F-2 截止 | 7/7（deadline、budget、timeout、slow、connect） |
| F-3/F-4 HTTP | 3/6（429、retry_after、chunked） |
| F-5 错误语义 | 3/3（file_too_large、checkpoint、too_large） |
| 真实链路 | 3/4（real、license、withdraw） |
| 打包隔离 | 1/3（release_work） |

相关测试文件共 43 个 `test_*` 函数。478 项全量的 JUnit 证据（`rounds/ds-full-001/pytest.xml`）确认 `tests="478" errors="0" failures="0" skipped="0"`。

交接单「478 为全量、不能和分组叠加」的提醒正确。

---

## 七、文档与链接

- 交接单引用的 5 份文档全部存在
- 交接单本地链接 4 处，**0 失效**

---

## 八、GPT 对我此前 A 线报告的更正（已核实全部成立）

我此前提交的 [A 线核验结论](a-line-verification-2026-11-17.md) 被 GPT 指出三处问题，本轮逐条核实：

| 更正 | 核实结果 |
|---|---|
| 受保护入口 SHA 笔误 | **成立**。我写作 `…ed55cadad0…`，实际 `…ed55ccadad0…`（少一个 c）。文件本身无漂移，是文书笔误 |
| F-2/F-4 探针属静态检查 | **成立**。`hf_probe.py` 只用 `inspect.getsource` 与 `getattr`，**未调用** `_read_bounded` 执行传输行为。我原文「实际调用实现代码」的表述不准确 |
| 导入崩溃根因未确认 | **成立**。我当时只做十六进制解码（`0xC06D007E`）和成功重导出，**没有做任何 DLL 级诊断**。归因为「宿主沙箱加载 DLL 失败」缺乏证据支撑 |

三处均是我的表述问题，GPT 的更正准确。后续引用我的 A 线报告时应连同这些限定一起读。

---

## 八之二、我的 H2 报告被 GPT 判 failed（同时记录）

本轮核验期间，GPT 复核了我此前提交的 [H2 独立验收报告](../project-hardening/h2-glm-test-report.md)，裁定 **failed**，见 [h2-codex-review-02.md](../project-hardening/h2-codex-review-02.md)。**其批评成立，我核实如下：**

| 批评 | 核实结果 |
|---|---|
| 八项矩阵不能称“总体通过” | **成立**。我报告第 7 项与未覆盖节已写明真实桌面 SessionStart、宿主审核、恢复后模型收到上下文为 `not run`，却仍下“通过”结论 |
| 门禁矩阵 7 行中 5 行只到 schema 拒绝 | **成立**。我的 `gate-matrix.json` 实测：仅 2 行命中预期业务拒绝，另 5 行报 `状态格式非法；请核对 schema`，而我记为 PASS |
| 脚本判定过宽 | **成立**。我的脚本把“任意非零退出”记作 PASS，未区分是否命中预期规则 |
| 后续 step19/20/22 无原始输出 | **成立**。那些脚本确实构造了合法 identity/receipt 并观察到正确拒绝，但**未保存输出**，源代码不能证明执行结果 |
| 身份来源不足 | **成立**。我只写模型家族，没有实际版本、执行会话 ID 及核实来源；fixture 里的 `sess-*` 与模拟 `human_reviewed` 不能登记为真实验收身份 |

**教训**：我在 H2 验收中把“命令返回非零”等同于“门禁规则生效”，没有验证拒绝是否来自目标规则。后续任何验收必须逐条断言**预期错误信息**，并保存原始输出。

因此 H2 当前状态为 `awaiting_glm` + review `failed`，需要补真实宿主证据与身份授权。本文件不对 H2 作任何通过结论。

---

## 九、交接单本身的小建议（不阻塞）

1. 第 3 条称 `delta-from-candidate-02.json` 是「本轮增量」，但该文件同时包含 10 份文档修改；建议明确「产品/测试增量 7 项，其余为文档」，避免执行者误判范围。
2. 「必测矩阵」中「打包隔离」面向的关键词覆盖较低（1/3），建议执行者重点关注该面向的实际测试用例。

---

## 十、下一合法动作

**由未参与 M4.2b 开发的 GLM 实际执行**交接单的九组矩阵（迁移、后端全量、前端工程、真实链路四轮），保存自己的身份/会话/命令/退出码/日志/前后摘要，产出 `glm-incremental-03-test-report.md` 并登记阶段索引，再交 GPT 核对。

**若用户希望改由 DeepSeek 执行**，需先明确指定替代授权并写入 `state.json` 的 `replacement_authorization`，否则不被门禁承认。

---

## 十一、本轮未覆盖

未执行任何产品测试、数据库迁移、真实 HF 链路、前端构建或浏览器测试。未运行 `run_checks.py` 的任何一轮。未修改 `state.json`、未提交、未推送、未合并。未触碰 55432 数据、未改 demo。

M4.2b 独立验收仍为 `not run`。
