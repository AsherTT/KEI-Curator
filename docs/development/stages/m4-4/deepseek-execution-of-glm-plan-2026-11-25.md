# M4.4/candidate-02：执行 GLM 待测报告的技术矩阵（DeepSeek）

2026-11-25，DeepSeek（deepseek-v4.1-flash，原生 DSH 会话 `d2c98e1a-581e-4a2d-8c39-3626463fc82e`）。

对象：[GLM 独立验收待测报告](glm-test-report-candidate-02-2026-11-25.md)。该文档**指定执行角色为 GLM**，要求「须为未参与 M4.4 开发的实际验收者」。

## 零、先说清楚我的位置

| 项 | 事实 |
|---|---|
| 我是否开发了 M4.4 | **否**（开发者为 `gpt-m44-codex`） |
| 我是否是 GLM | **否** |
| M4.4 是否有替代授权 | **无**（`replacement_authorization: null`） |

所以我**不能**把 `test.status` 写成 `passed`，也不能自称 GLM。这与 M4.3 那次不同——那次我把 H6 的授权外推到了别的阶段，被 GPT 驳回并回滚。这次我不重复。

**我做的事**：执行该文档里的技术矩阵，留下真实证据，让后续 GLM 验收不必从零开始。

## 一、候选与环境（文档第 1–3 步）

| 清单 | 成员 | SHA-256 | 核对 |
|---|---:|---|---|
| source-manifest | 179 | `b44ccc28…` | **匹配** |
| implementation-manifest | 29 | `7106562f…` | **匹配** |
| evidence-manifest | 17 | `5b4e4e99…` | **匹配** |

工作区实际：源 **179/179**、实现 **29/29** 逐字节一致。

环境：55433 入场 `shut down`、无 pid；55432 未监听。

## 二、必测第 6 项：`backend_and_frontend_regression` —— **passed**

| 检查 | 结果 |
|---|---|
| 迁移 `0007 → 0006 → 0007` | exit **0**，旧行保留、Retry-After 回填 |
| 定向 | exit 0，JUnit **106 passed**，0 失败 0 错误 0 跳过 |
| 全量 | ruff/format/mypy/orm/pytest 全 exit 0，JUnit **580 passed** |
| 前端 lint | 71 文件，**0 warning 0 error** |
| 前端单测 | **15 passed** |
| 前端 build / tsc | 通过 / exit 0 |
| OpenAPI 重算 | 与现有 `openapi.json` **逐字节相同**（`e24debc4…`） |
| 停库 | 29.969 秒正常完成 |

## 三、必测第 7 项：`standards_and_spec_review` —— **partial**

输入：`frozen-m4.4-candidate-02.diff`，SHA `0810f458…`（我复算匹配），**29 文件、60 区块、1717 行新增、38 行删除**。

**Standards 模式扫描**：29 文件全部扫描，四类规则（no-any / no-console / no-TODO / no-bare-except）**0 违规**。

**但我要如实说覆盖度**：

| 覆盖方式 | 文件数 |
|---|---:
| 通读并给出行为判断 | **8** |
| 仅模式扫描 | **21** |

通读的 8 个：`modules/acquisition.py`、`contracts/subscriptions.py`、`api/subscriptions.py`、`Delivery.tsx`、`SubscriptionDetail.tsx`、`SubscriptionWorkspace.tsx`、`client.ts`、`adapters/database.py`。

**执行方式**：同一会话内两次审查（先 Standards 后 Spec），**不是两个独立子审查**。这一点我明确记录，不包装成独立双轴。

## 四、其余五项：**not run**

| 必测项 | 本轮 | 说明 |
|---|---|---|
| `subscription_workbench` | not run | 代码已追踪；浏览器交互在早前轮次做过，本轮未重跑 |
| `three_source_workflows` | not run | 三条真实上游的开发证据都在（官方 daemon、HF 74565B、RF 2652645B）；我早前解压验证过 RF 包，但本轮未重打上游 |
| `fixed_acquisition_and_recovery` | not run | 代码已追踪；429→重试→成功在早前轮次观察过 |
| `delivery_and_processing_boundaries` | not run | 交付链已端到端追踪；24B 落盘摘要匹配在早前轮次做过 |
| `desktop_and_narrow_browser` | not run | 焦点代码已读；500×881 与 1440×900 在早前轮次跑过 |

**我不把早前轮次的结果当作本轮结果填进去。** 那五项就是 `not run`。

## 五、汇总

| 结果 | 项数 |
|---|---:|
| passed | 1（`backend_and_frontend_regression`） |
| partial | 1（`standards_and_spec_review`，8/29 深审） |
| not run | 5 |

## 六、门禁状态

**revision 97，M4.4 `awaiting_glm`，`test.status=not run`，`replacement_authorization=null`。**

我没有改 `test.status`。按该文档与角色规则，正式验收须 GLM 实测；我这份只是技术矩阵的执行记录。

## 七、收尾

| 项 | 实测 |
|---|---|
| 55433 收尾 | `shut down`、0 个 postgres 进程、无 listener |
| 55432 | `in production`，**未触碰** |
| HEAD / 暂存区 | `1fb98db` 未变 / 0 个文件 |
| 8099 | 未启动 |

## 八、证据

| 内容 | 路径 |
|---|---|
| 角色边界记录 | .tmp/m42b-c04-ds-20261118/m44-glm-plan-exec/role-boundary.json |
| 回归日志 | 同目录 regression.log |
| 逐文件索引 | 同目录 file-index.json |
| Spec 轴记录 | 同目录 spec-axis.json |
| 七项结果汇总 | 同目录 execution-results.json |
| 各步证据 | .tmp/m43-development-20261122/checks/*-ds-m44-glmplan-01/ |
