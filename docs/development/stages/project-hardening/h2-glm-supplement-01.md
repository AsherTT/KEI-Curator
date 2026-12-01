# H2 独立验收补充报告（candidate-03状态核对＋宿主验证＋身份补全）

> 本报告承接[h2-codex-review-02](h2-codex-review-02.md)"下一位只补这些"的四项要求。原[h2-glm-test-report.md](h2-glm-test-report.md)（实际署名DeepSeek）保持原样不改写；本报告由本轮实际执行者出具并署实际身份。

## 执行者身份与授权（响应裁定第1条）

| 项 | 值 |
|---|---|
| 本轮执行者 | **DeepSeek**（模型家族DeepSeek；DSH宿主未向会话暴露具体模型版本号与内部会话ID，**如实记录为未核实**，不虚构版本号） |
| 本轮会话 | DSH lead会话（工作目录`E:\Codex存储\KEICurator`，2026-11-17 23:16起）；宿主未暴露会话ID，以本报告时间戳与证据文件为会话锚 |
| 角色性质 | 独立验收（未参与H2开发；H2开发者gpt-codex） |
| 替代GLM授权 | **用户于2026-11-17 23:27在本DSH会话中经结构化提问明确指定**："指定 DeepSeek（本会话）继续验收"（选项同时明示"替代GLM需要本次明确授权"背景）。授权绑定本阶段（H2），不复用H1特例；授权记录为本问答，非fixture文本 |
| 与原报告关系 | 原[DeepSeek报告](h2-glm-test-report.md)署名保留；本轮沿用其有效脚本证据并补齐其not run项与身份来源 |

## 固定对象核对（响应裁定：候选仍为H2/candidate-02）

| 对象 | 结果 |
|---|---|
| `h2-implementation-02.json` | SHA `66725b2654fb32329e2e4017cdd23d30dc0ecf4b45d636e2402d6f682e2a8a58`✅；**5个实现成员逐文件SHA零漂移**（runtime.py/test_runtime.py/collaboration.ps1/.codex/hooks.json/state.schema.json） |
| `h2-scope.json` | `f60e3ceb…`✅未变 |
| `h2-scope-supplement-01.json` | `70bf7a89…`✅与工作区一致 |
| state | revision **6**（context/check实测）；H2与M4.2b均`awaiting_glm` |
| HEAD/分支 | `1fb98db`/`codex/m3-processing`；暂存区未改动 |
| context命令 | 本轮实际执行：revision=6、两条任务（M4.2b+H2）、候选、实现摘要SHA、下一动作完整输出，无截断门禁 |

## 五条最小命令复跑（GLM/DeepSeek本轮独立执行，非引用DS旧日志）

| 命令 | exit | 证据 |
|---|---|---|
| `collaboration.ps1 context` | 0 | .tmp/h2-glm-02/context.log（rev 6，两任务齐全） |
| `collaboration.ps1 check` | 0 | check.log：`passed revision=6; 候选及投影一致` |
| `test_runtime.py` | 0 | tests.log：**30 tests OK（4.5s）** |
| `ruff check scripts/collaboration` | 0 | ruff.log |
| `ruff format --check scripts/collaboration` | 0 | format.log |

**七项关键门禁分支用例verbose逐名确认ok**（响应裁定"七项复验"与"门禁表逐项指向原始日志或对应单元断言"）：
`test_final_review_required`、`test_developer_cannot_be_tester`、`test_developer_history_cannot_be_removed`、`test_matrix_cannot_be_reduced_on_update`、`test_not_run_or_blocked_cannot_be_accepted`、`test_same_model_child_cannot_replace_glm`、`test_deepseek_replacement_requires_explicit_authorization`（另`test_blocked_and_not_run_remain_distinct`、`test_accepted_requires_binding_to_test_receipt`同轮确认ok）。verbose日志：`.tmp/h2-glm-02/tests-verbose.log`。

## 门禁矩阵判定口径落位（响应裁定第2条）

原`gate-matrix.json` 7行的判定口径按GPT裁定落位：

| gate-matrix行 | 判定 | 证据归属 |
|---|---|---|
| 1 H2直接accepted但test not run | **业务规则命中**（固定中文错误） | gate-matrix原行+`test_not_run_or_blocked_cannot_be_accepted`ok |
| 2 伪造passed无receipt | **业务规则命中** | gate-matrix原行+`test_accepted_requires_binding_to_test_receipt`ok |
| 3 test过但review未做 | 仅schema拒绝 | **业务规则由`test_final_review_required`ok承担** |
| 4 开发者当测试者 | 仅schema拒绝 | **业务规则由`test_developer_cannot_be_tester`ok承担** |
| 5 删除开发历史 | 仅schema拒绝 | **业务规则由`test_developer_history_cannot_be_removed`ok承担** |
| 6 缩减必测矩阵 | 仅schema拒绝 | **业务规则由`test_matrix_cannot_be_reduced_on_update`ok承担** |
| 7 blocked不能accepted | 仅schema拒绝 | **业务规则由`test_not_run_or_blocked_cannot_be_accepted`+`test_blocked_and_not_run_remain_distinct`ok承担** |

原gate-matrix脚本"任意非零退出记PASS"的局限维持原判；本轮不改原脚本/日志，以上指向本轮独立复跑的verbose单元断言。**替代授权门禁**由`test_deepseek_replacement_requires_explicit_authorization`ok承担；H1特例未被复用（原30项内已有断言+本轮确认）。

## 第七面向：真实宿主SessionStart验证（响应裁定第3条）

本轮在本DSH宿主环境实际核查（证据`host-verification.json`）：

**已确认的阻塞条件（记blocked，非not run）**：
1. **宿主未安装hooks桥接插件**：profile插件清单247项中无`dsh-hooks-codex`/`dsh-hooks-claude-code`；安装目录均不存在这两个包。项目`.codex/hooks.json`当前无宿主机制装载。
2. **本宿主构建的桥接协议不支持项目级发现**：app.asar内桥接源码`Config.configPath`为**进程级**（load时读一次），"per-session discovery of a project-local hooks.json"是源码中**明示的TODO(pending)**——即使装上桥接，本构建也不会按会话cwd发现项目hooks.json。
3. **`SessionStartSource`枚举现状**：宿主运行时仅发射`startup|resume`；`clear|compact`为"reserved with no emitter yet"，`fork`不在枚举中——matcher中的这三个事件在本宿主构建无发射方。

**受控替代证据（不冒充桌面触发）**：
- 以宿主将执行的**原样stdin协议**（`hook_event_name=SessionStart`）调用H2 handler：exit 0，`additionalContext` **1068字符**，含`revision=6`、M4.2b与H2两任务、候选、实现SHA、下一动作——即宿主触发时将注入的确切字节（≤2000上限内）。
- 本会话自身的system prompt中**无**`KEI 接手上下文`注入——与上述宿主缺桥接的环境事实一致，反向印证F2。

**逐事件结论**：startup/resume=blocked（宿主缺桥接+configPath未接线）；compact=not run（无发射方）；fork=not run（枚举不含）；宿主审核=blocked（依赖同一桥接装载）。**修复路径**：安装`dsh-hooks-codex`桥接并以configPath指向项目hooks.json（或等宿主实现项目级发现）后，方可现场触发并留证。

## 阶段性结论（响应裁定第2条：总体结论改为与覆盖一致）

| 面向 | 结论 |
|---|---|
| 1 接手上下文 | **通过**（本轮复跑） |
| 2 状态/投影 | **通过**（本轮复跑+30项内投影用例） |
| 3 证据门禁 | **通过**（本轮verbose逐名确认） |
| 4 身份与独立性 | **通过**（本轮verbose确认+本轮授权本身按规则记录） |
| 5 历史与范围 | **通过**（30项内对应用例） |
| 6 并发与恢复 | **通过**（30项内真实双进程用例） |
| 7 真实hook | **blocked**（已确认宿主环境缺桥接+协议限制；handler可调用性以受控替代证据留存） |
| 8 保全 | **通过**（验收后5实现零漂移、state.json未被本轮写入、M4.2b门禁保留） |

**H2阶段性结论：7/8面向通过，第7面向已确认阻塞（blocked）**——阻塞条件为宿主环境缺hooks桥接与项目级发现协议限制，非实现缺陷（handler本身输出正确、有界、协议符合）。是否以"blocked已证实+其余7面通过"收口H2、或等待宿主装桥后补真实触发，由GPT/用户裁定；**不自动进入H3**，M4.2b门禁独立保留。

## 未覆盖

- 真实桌面SessionStart触发与宿主审核（blocked，见上）
- compact/fork事件（本宿主无发射方）
- 产品数据库/浏览器/性能测试（本步不涉及）
- 模型具体版本号与宿主会话ID（宿主未暴露，如实未核实）

## 证据位置

`E:/Codex存储/KEICurator-audits/M3/evidence/glm/h2/`（8文件含`evidence-manifest.json`，排除自身）：本轮五命令日志、verbose 30项日志、host-verification.json；原DS报告证据`.tmp/h2-glm-acceptance/`与gate-matrix保持原样未改。

## 下一步

交GPT核对本报告与证据。通过前H2保持`awaiting_glm`（第7面向blocked待裁定）；不进入H3；不自动授权commit/push；H2结果不替代M4.2b产品验收。
