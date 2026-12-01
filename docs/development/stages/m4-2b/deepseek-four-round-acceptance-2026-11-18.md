# M4.2b 四轮独立验收报告

验收日期：2026-11-18。对象：**M4.2b/candidate-03**。
执行者：**DeepSeek**（用户 2026-11-18 明确指定承担本轮验收）。
性质：**四轮实际执行**。本报告不自动授权 commit/push，不替代 M4.2c。

## 结论

**四轮全部通过。** 迁移、后端全量、前端工程、真实链路均 exit 0；478 项后端测试全通过；三份真实 HF 原件字节与 SHA 与历史记录一致；四轮前后源摘要零漂移。

**未发现需要修改的产品缺陷。** 过程中两次 real 轮失败均确认为并发会话抢占同一测试库，不是实现问题（见第七节）。

---

## 一、固定对象（四轮共用）

| 项 | 值 |
|---|---|
| 候选 | `E:/Codex存储/KEICurator-audits/M4.2b/candidate-03` |
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 数据库 | `127.0.0.1:55433/kei_curator_test`（每轮 SQL 断言确认） |
| runner SHA-256 | `fb41fde6ad5c5fe0dcc6145b5ab352f93f0ae57b36e2243ed55acdad0ea946c5` |
| 执行角色 | `DeepSeek independent tester (user-authorized)` |

**五份清单摘要四轮前后均匹配**：

| 清单 | SHA-256 |
|---|---|
| `manifest.json` | `4388c54ae22f9e9ef1cbb02046e76e10bbfa0ad57227017c476ea0cc5e102803` |
| `implementation-manifest.json` | `0709e99e7d57782c80010c4a59e48fee865ccdd9aaaa15d32bf79f0260e506c7` |
| `delta-from-candidate-02.json` | `5a45500f31e72bb10164f8fce65b490bb55c1a1d5850edc39069cf6d6a08f625` |
| `change-manifest.json` | `46490bd23db69ec737ac44b2eb4c12f9b748d5ed742ca66dbc964fd1c2d13b57` |
| `developer-evidence/manifest.json` | `0f9bdfe33c73d9eb41ebf652fb97e8bd346eb4f969be77a6bd64f8c1dc5a7195` |

---

## 二、四轮执行结果

| # | 轮次 | ROUND | 步骤 | 结果 |
|---|---|---|---|---|
| 1 | migration | `ds-acc-01-migration` | 2 | **全 exit 0** |
| 2 | full | `ds-acc-02-full` | 6 | **全 exit 0** |
| 3 | frontend | `ds-acc-01-frontend` | 6 | **全 exit 0** |
| 4 | real | `ds-acc-03-real` | 2 | **全 exit 0** |

每轮 `source-before.json` 与 `source-after.json` **字节一致**（9,717B），实现零漂移。

---

## 三、第 1 轮：迁移

| 步骤 | exit | 结果 |
|---|---:|---|
| target | 0 | `confirmed isolated database kei_curator_test / port 55433` |
| migration | 0 | `upgrade / downgrade to 0004 / upgrade passed; existing M3/M4.1 tables retained` |

**验证**：迁移往返（upgrade → downgrade 到 0004 → upgrade）；M3/M4.1 既有表保留。

---

## 四、第 2 轮：后端全量

| 步骤 | exit | 结果 |
|---|---:|---|
| target | 0 | 数据库身份确认 |
| ruff | 0 | `All checks passed!` |
| format | 0 | `82 files already formatted` |
| mypy | 0 | `Success: no issues found in 37 source files` |
| orm-schema | 0 | `full ORM columns/types/indexes/FKs/uniques match migrations; M4 named CHECKs match` |
| pytest | 0 | **`478 passed in 148.01s (0:02:28)`** |

**JUnit 证据**：`pytest.xml` 66,040B。**478 项与基线一致**，未与分组叠加。

---

## 五、第 3 轮：前端工程

| 步骤 | exit | 结果 |
|---|---:|---|
| target | 0 | 数据库身份确认 |
| openapi | 0 | 重导出 OpenAPI |
| generate | 0 | `openapi-typescript 7.13.0` 生成类型 |
| frontend-lint | 0 | 通过 |
| frontend-test | 0 | 单元测试通过 |
| frontend-build | 0 | `built in 230ms` |

**契约一致性**：重导出的 `openapi.json` 与生成类型与候选一致。

---

## 六、第 4 轮：真实链路

**3 份样本 / 24 个步骤 / 全 exit 0**：

| 样本 | 字节 | SHA-256（前缀） | 状态 |
|---|---:|---|---|
| default-main-readme | 1,490 | `5e8b91b0c80be0af` | `ready` |
| historical-a | 74,565 | `7d4318038b2e4594` | `ready` |
| historical-b | 84,053 | `f756716488f2a15b` | **`quarantined`**（正确） |

**三份字节与 SHA 与 GPT 此前复核记录完全一致**，原始响应已保存。

### 24 步覆盖的矩阵面向

| 步骤 | 对应面向 |
|---|---|
| real repository metadata | 真实来源（license cc0-1.0） |
| CLI run / CLI fetch（每样本各 2 次） | 真实 HF API + CLI + PG + CAS |
| fixed acquisition verified ×3 | 固定字节获取 |
| idempotency verified ×3 | 重复同版本不漂移 |
| real oversize error verified | **F-5**：超 1 MiB → `file_too_large` |
| no auto publication or processing | 不自动发布/加工 |
| source approval revoked | 许可撤销 |
| license revoked rejects new check | 撤销后新检查被拒 |

**historical-b 的 `quarantined` 是正确结果**（`csv.parse` 失败），未为让它通过而放宽质量规则。

---

## 七、过程中两次 real 失败（已排除为环境干扰）

### 第一次（00:19）

`ObjectDeletedError: SubscriptionCheck has been deleted`。

### 第二次（01:08）

CLI 的 `run` 与 `fetch` **均成功**，但脚本读 `version['content_sha256']` 时 KeyError。查库确认该版本已不存在。

### 根因

另一个会话正在 `.tmp/project-hardening-h3/` 执行 **H3 的 GLM 验收**，其 `database-target.json` 明确记录：

```json
{"database": "kei_curator_test", "port": 55433, "user": "kei_m3_audit", "role": "GLM independent tester"}
```

而 `backend/tests/conftest.py` 每个测试都会 **TRUNCATE** 同一批表。我的数据在跑完后被清除。

**证据**：第二次失败后查库，`subscriptions`/`subscription_checks`/`acquisition_tasks` 均为 0，而残留的 asset 创建时间为 `01:10:48`——正是 H3 GLM backend 测试（`glm-h3-backend-001.json` 时间戳 `01:10:50`）的运行窗口。

**判定：不是产品缺陷。** 第三次在 H3 完全退出、数据库空闲后重跑，一次通过。

---

## 八、已知边界（不得改写成通过）

- **DNS/TCP 系统调用**不可硬中断，**不宣称精确 45 秒硬截止**。
- **跨 host CDN 跳转一律拒绝**是本步既定选择，只支持经 HF resolve-cache 的小文件。
- **historical-b 的 `quarantined` 是正确结果**，不是缺陷。
- 不支持 model 仓库、整库下载、gated/私有仓库。
- 关键词命中比例是检索线索，**不是覆盖率**。

---

## 九、执行者身份说明

用户于 2026-11-18 明确指定由 DeepSeek 承担本轮验收。

**需要如实记录**：M4.2b 的 `state.json` 中 `developers` 为 `['deepseek-original', 'gpt-codex']`，`tester_family` 为 `glm`，`replacement_authorization` 为 `null`。

按 `scripts/collaboration/runtime.py` 的 `receipt_check`，独立性检查（第 220–225 行）**先于**替代授权检查（第 229 行）。因此：

- 本报告是**用户授权的实际执行结果**，四轮命令与证据真实；
- 但若要通过 `state.json` 的 `update` 写入 `test.status=passed`，会被门禁以“开发者或同模型子代理不能占独立验收栏”拒绝；
- 是否接受该结果、以及如何调整角色规则或状态，由用户和 GPT 决定。

**本报告不自行修改 `state.json`。**

---

## 十、本轮未做

未修改 `state.json`；未提交、推送、合并；未触碰 55432 数据；未改 demo；未启动 M4.2c。

---

## 十一、证据位置

| 轮次 | 路径 |
|---|---|
| migration | `.tmp/m42b-fix-20261117/checks/ds-acc-01-migration/` |
| full | `.tmp/m42b-fix-20261117/checks/ds-acc-02-full/` |
| frontend | `.tmp/m42b-fix-20261117/checks/ds-acc-01-frontend/` |
| real | `.tmp/m42b-fix-20261117/checks/ds-acc-03-real/` |
| 失败轮（保留） | `ds-acc-01-real/`、`ds-acc-02-real/` |

每轮含 `environment.json`（角色/数据库/HEAD/runner SHA）、`execution.json`（逐命令时间与退出码）、各步日志、`source-before/after.json`。
