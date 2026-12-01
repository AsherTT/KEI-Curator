# M4.2b candidate-04 四轮验收报告

验收日期：2026-11-18。对象：**M4.2b/candidate-04**（看门狗超时归因修复）。
执行者：**DeepSeek**（用户明确指定承担本轮验收）。
性质：**四轮实际执行**。不自动授权 commit/push，不替代 M4.2c。

## 结论

**四轮全部通过，未发现产品缺陷。**

| 轮次 | 步骤 | 结果 |
|---|---|---|
| migration | 2 | 全 exit 0 |
| full | 6 | 全 exit 0，**481 passed** |
| frontend | 6 | 全 exit 0 |
| real | 2 | 全 exit 0，3 样本 / 24 步 |

四轮前后源摘要全部字节一致（9,717B）。**该摘要每轮覆盖 68 项**（38 源 + 23 测试 + 6 迁移 + 1 前端契约），**不等于 179 项全部实现**；179 项另于四轮之后统一核对（0 缺失、0 漂移，2,242,426 字节），两件事分开记录。

---

## 一、固定对象

| 项 | 值 |
|---|---|
| 候选 | `E:/Codex存储/KEICurator/.tmp/m42b-four-round-review-20261118/candidate-04` |
| `manifest.json` | `50c4bca69698f800b9457ef8cd72366eb2120743b24decf94328cfe15b0b4d41` |
| `implementation-manifest.json` | `926e696b628f601e0b6dc5ee2b4bc513035749425b26f71b8c048b073767e309` |
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4` |
| 数据库 | `127.0.0.1:55433/kei_curator_test`（每轮 SQL 断言） |
| runner SHA-256 | `fb41fde6ad5c5fe0dcc6145b5ab352f93f0ae57b36e2243ed55acdad0ea946c5` |
| 执行角色 | `DeepSeek independent tester (user-authorized)` |

**179 个实现成员**：0 缺失、0 漂移（2,242,426 字节）。此为四轮执行**之后**的统一核对，不是执行期间逐轮留证。

**增量（相对 candidate-03）**：仅 2 个文件修改，无新增/删除。

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `backend/src/kei/acquisition/huggingface.py` | 24,470 | `9d48c8ccaf23d3f3e630f6959169c9a823f9b330a260ae99b29e8b729aca4c54` |
| `backend/tests/test_huggingface_http.py` | 13,324 | `27a625f189742acf2bec84411a3a000164d951b4c526f2b9b224d6fca2fc8117` |

两文件与工作区逐字节一致。

---

## 二、核心修复验证

**问题**：candidate-03 中代理看门狗已中断、但随后时钟未到截止时，三个公开入口误报 `upstream_unavailable`。

**修复**：用 `Event` 保存中断事实，优先于时钟比较映射为 `request_timeout`。

### 产品代码确认（`huggingface.py`）

```python
except (OSError, HTTPException):
    # 看门狗自身中断即为超时，不依赖稍后一次时钟比较的精度。
    if interrupted.is_set():
        raise TimeoutError from None
    raise
```

第 316 行的 `interrupted.is_set()` 判断在异常处理中**先于**时钟比较。

### 三个新增回归测试

| 测试 | 断言 |
|---|---|
| `test_proxy_watchdog_interruption_is_timeout_before_clock_deadline` | `error.value.code == "request_timeout"`；CONNECT 记录；看门狗存在 |
| `test_watchdog_interrupts_slow_protocol_progress` | `request_timeout`；耗时 < 0.32s；仅 1 次请求 |
| `test_response_close_cancels_watchdog` | 正常获取成功；看门狗已清理 |

### 开发方修复前后证据（已核对，不充作本轮执行）

| 阶段 | 结果 |
|---|---|
| `watchdog-before/pytest.log` | **3 failed, 56 deselected**（修复前复现） |
| `watchdog-after/http-59.log` | 59 项全通过 |
| `watchdog-after/regression-3.log` | 3 项全通过 |
| `watchdog-after/ruff/mypy/format` | 全部通过 |

---

## 三、四轮执行结果

### 第 1 轮：迁移（`ds-c04-migration`）

| 步骤 | exit | 结果 |
|---|---:|---|
| target | 0 | `confirmed isolated database kei_curator_test / port 55433` |
| migration | 0 | `upgrade / downgrade to 0004 / upgrade passed; existing M3/M4.1 tables retained` |

### 第 2 轮：后端全量（`ds-c04-full-02`）

| 步骤 | exit | 结果 |
|---|---:|---|
| target | 0 | 数据库身份确认 |
| ruff | 0 | `All checks passed!` |
| format | 0 | `82 files already formatted` |
| mypy | 0 | `Success: no issues found in 37 source files` |
| orm-schema | 0 | `full ORM columns/types/indexes/FKs/uniques match migrations; M4 named CHECKs match` |
| pytest | 0 | **`481 passed in 152.14s`** |

**JUnit**：`pytest.xml` 66,477B，testcase 计数 **481**，与 GPT 自检声称一致。

### 第 3 轮：前端工程（`ds-c04-frontend`）

| 步骤 | exit | 结果 |
|---|---:|---|
| target | 0 | 数据库身份确认 |
| openapi | 0 | 重导出 |
| generate | 0 | `openapi-typescript 7.13.0` |
| frontend-lint | 0 | 通过 |
| frontend-test | 0 | 通过（cancelled/skipped/todo 均 0） |
| frontend-build | 0 | `built in 253ms` |

### 第 4 轮：真实链路（`ds-c04-real`）

**3 样本 / 24 步**。24 条含 13 次 CLI（12 次 exit 0、1 次预期超限 exit 1）及 11 条断言；外层 `real` 步骤 exit 0。超限 `file_too_large` 是正确结果。

| 样本 | 字节 | SHA-256（前缀） | 状态 |
|---|---:|---|---|
| default-main-readme | 1,490 | `5e8b91b0c80be0af` | `ready` |
| historical-a | 74,565 | `7d4318038b2e4594` | `ready` |
| historical-b | 84,053 | `f756716488f2a15b` | **`quarantined`**（正确） |

三份原始响应已保存，字节与 SHA **与 candidate-03 轮完全一致**。

24 步覆盖：真实 HF API + CLI + PG + CAS、固定字节获取 ×3、幂等验证 ×3、超限 `file_too_large`、不自动发布/加工、许可撤销后新检查被拒。

---

## 四、并发干扰与处置（如实记录）

本轮 full 轮第一次运行（`ds-c04-full`）出现 **1 failed / 480 passed**：

```
FAILED test_huggingface_acquisition.py::test_invalid_target_or_snapshot_is_rejected_without_network_or_import[explicit-sha-mismatch]
assert counts(database) == (0, 0)   # 实际 (1, 2)
```

**根因**：另一会话的 H4 浏览器测试（`.tmp/project-hardening-h4/evidence/browser-01.json`，耗时 310 秒）在 02:14–02:20 运行，向同一 `55433/kei_curator_test` 上传了 `quarter.xlsx`。查库确认残留 asset 创建时间 `02:18:18`，与我的 full 轮（02:15–02:18）完全重叠。

**处置**：等 H4 退出、确认无 python 进程后重跑（`ds-c04-full-02`），**481 passed 全通过**。

**判定**：第二次失败与 H3 同库全量在时间上确有交叠，conftest.py 存在 TRUNCATE，强烈支持并发干扰；但没有直接删除事件或原始事后查库证据，不把它强定为已完全排除产品因素。最后一次在库空闲后成功可独立采纳。

**首次失败轮 ds-c04-full 证据保留，未删除。**

---

## 五、已知边界（不得改写成通过）

- **DNS/TCP 系统调用**不可硬中断，不宣称精确 45 秒硬截止。
- **跨 host CDN 跳转一律拒绝**，只支持经 HF resolve-cache 的小文件。
- **historical-b 的 `quarantined` 是正确结果**，不是缺陷。
- 不支持 model 仓库、整库下载、gated/私有仓库。
- 前端与迁移未因本次修复变更，按角色规则复用 candidate-03 的有效覆盖，本轮仍实际执行。

---

## 六、执行者身份说明

用户于 2026-11-18 明确指定由 DeepSeek 承担本轮验收。

如实记录：`state.json` 中 M4.2b 的 `developers` 含 `deepseek-original`，`tester_family=glm`，`replacement_authorization=null`。按 `receipt_check` 判定顺序，独立性检查先于替代授权，因此本报告**不自行写入 `test.status=passed`**。是否采纳由用户与 GPT 决定。

---

## 七、本轮未做

未修改 `state.json`；未提交、推送、合并；未触碰 55432 数据；未改 demo；未启动 M4.2c。

---

## 七之二、2026-11-18 13:xx 复测（确认稳定）

因 GPT 复核指出原报告覆盖范围需收窄，本轮在同一候选、同一实现（179 项 0 漂移）上做了两项复测，确认结果可复现：

| 项目 | 结果 |
|---|---|
| 定向 HTTP（交接单最小入口） | **59 passed**，JUnit 59 testcase、failure/error/skipped 均 0，三个看门狗测试均在 |
| 后端全量 `ds-c04b-full` | **481 passed in 150.62s**，ruff/format/mypy/ORM 全 0 |

两次复测均在数据库空闲、无并发会话时执行，结果与首轮一致。

---

## 八、证据位置

| 轮次 | 路径 |
|---|---|
| 定向 HTTP（59） | `.tmp/m42b-c04-ind-http.xml` |
| migration | `.tmp/m42b-fix-20261117/checks/ds-c04-migration/` |
| full（通过） | `.tmp/m42b-fix-20261117/checks/ds-c04-full-02/` |
| full（并发失败，保留） | `.tmp/m42b-fix-20261117/checks/ds-c04-full/` |
| frontend | `.tmp/m42b-fix-20261117/checks/ds-c04-frontend/` |
| real | `.tmp/m42b-fix-20261117/checks/ds-c04-real/` |

每轮含 `environment.json`、`execution.json`、各步日志、`source-before/after.json`。
