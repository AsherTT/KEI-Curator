# M4.2c candidate-02：独立复验报告（DeepSeek）

2026-11-21，DeepSeek（`deepseek-v4.1-flash`，本 DSH 会话）。对象：**M4.2c/candidate-02**，交接见 [incremental-handoff-02.md](incremental-handoff-02.md)。开发与自检由 GPT-6.2-Sol 执行（`gpt-m42c-codex`）；本会话未参与 M4.2c 任何开发，亦未参与 candidate-01 的 GLM 验收，可承担独立复验。

## 结论

**candidate-02 通过独立复验。** 交接四项要求全部实际执行，六项新回归经红/绿换文件闭环复现，后端全量 571 项通过。

| 交接要求 | 结果 |
|---|---|
| 1. 核对候选，实算 21 实现 / 161 源，相对上候选仅两文件 | **passed** |
| 2. 跑 HF http + transport，核对六项新回归错误码与原有慢协议用例 | **passed** |
| 3. 核实 55433 身份，独立名称跑受保护 full | **passed**（571 passed） |
| 4. 核对 candidate-01 已有证据在本次增量的适用范围 | **passed**（RF 全部未变） |

## 一、固定对象

| 项 | 值 |
|---|---|
| 分支 / HEAD | `codex/m3-processing` / `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`（前后未变） |
| 候选 | `.tmp/m42c-development-20261120/candidate-02` |
| `implementation-manifest.json` | 21 成员，`5bd0221ad70f6f04fd300453e60cf85a477660763fe505454eaa6da10b0c1af0` |
| `source-manifest.json` | 161 成员，`bbe78b2f734422aa75e0b7fbe76f0bf4beac799ade5a81175edcc6b8f522f5db` |
| `evidence-manifest.json` | 28 成员，`7e20ad64a5615a5676414217c0353fcb1cfbec29a12100fe13168e9b2699b147` |

三份清单摘要与交接逐字一致。**逐成员实算**：21 个实现成员在候选 `files/` 与主工作区均 21/21 匹配；161 个源成员均 161/161 匹配。

**相对 candidate-01 的差异**（按清单实算，非依据文档）：

| 类别 | 结果 |
|---|---|
| 实现变更 | 仅 `backend/src/kei/acquisition/huggingface.py`、`backend/tests/test_huggingface_http.py` |
| 源变更 | 同样仅上述两文件（161→161，无增删） |
| 其余 19 个实现成员 | 逐字节未变 |

与交接「仅 HF 传输与对应回归两文件」完全一致。

## 二、HF 定向与六项新回归

在 E 盘主工作区实际运行 `test_huggingface_http.py` + `test_huggingface_transport.py`：**72 passed，0 failed**。

**六项新回归**（`test_watchdog_attribution_survives_late_monotonic_tick`，`SEAMS`×`headers|chunk_header`）全部通过。该用例以 `monkeypatch.setattr(hf, "monotonic", lambda: 42.0)` **强制时钟滞后**，断言抛出 `request_timeout`：

| 用例 | 结果 |
|---|---|
| headers × resolve / check / fetch | 3 passed |
| chunk_header × resolve / check / fetch | 3 passed |

**原有慢协议用例**（`test_watchdog_interrupts_slow_protocol_progress`，同 6 参数）全部通过；`test_response_close_cancels_watchdog`、`test_proxy_watchdog_interruption_is_timeout_before_clock_deadline` 三入口均通过。

## 三、红/绿换文件（我实际执行）

把 candidate-01 的旧 `huggingface.py` 换入主工作区（现场 SHA `9d48c8cc…`，与 c01 清单一致），跑同一六项用例：

| 相 | 结果 |
|---|---|
| **红相**（c01 旧实现） | **6 failed**，实际消息 `invalid_response`，期望 `request_timeout` |
| **绿相**（c02 修复） | **6 passed** |

红相失败形态与 [GPT 复核](codex-review-01.md)描述的「看门狗已中断、随后时钟读数仍报未到截止 → 归因错误」一致。换回后该文件 SHA `91930697…` 与 c02 清单逐字节相符（见 `red-swap-record.json`）。

## 四、受保护全量

以独立名称 `ds-m42c-c02-full-001` 运行 `.tmp/m42c-development-20261120/run_guarded.py full`：

| 步骤 | exit |
|---|---|
| ruff | 0 |
| format | 0 |
| mypy | 0 |
| orm | 0 |
| pytest | 0 |

**571 passed in 166.64s**，JUnit `errors=0 failures=0 skipped=0 tests=571`。

**租约与身份**（`database.json`）：`kei_curator_test` / 55433 / `kei_m3_audit` / `system_identifier=7708048035022225280` / 用途标记 `KEICurator disposable test database v1` / advisory guard `18031803` / 执行前其他活动会话 **0**。

**零漂移**：`source-before.json` 与 `source-after.json` 完全一致（75 个受跟踪文件）；跑完后 21/21 实现、161/161 源仍与清单逐字节匹配。

## 五、candidate-01 已有证据的适用范围

本次增量只改 HF 传输与其测试，因此逐项核对 RF 相关实现是否未变：

| 文件 | 相对 c01 |
|---|---|
| `backend/src/kei/acquisition/roboflow.py` | 未变 |
| `backend/annotation-runtime/roboflow_export.py` | 未变 |
| `backend/migrations/versions/0006_roboflow_export_state.py` | 未变 |
| `test_roboflow_http.py` / `test_roboflow_package.py` / `test_roboflow_acquisition.py` | 未变 |

**因此 candidate-01 的 Roboflow 定向、真实三包链路、0005/0006 迁移往返与前端契约证据，在本增量下仍然适用**（GPT 复核已采纳这些结果）。

为独立佐证，我另跑了 RF 定向三文件：**84 passed，0 failed**，与 c01 的 84 项一致，说明本增量未回归 RF 行为。

**c01 真实链路证据完整性**：`candidate-01/developer-evidence/checks/real-final-01/` 中 `real` exit 0，四份原包（v2 COCO 5,580,921B、v5 COCO 2,652,645B、v6 COCO 8,213,922B、v6 YOLOv5 8,202,098B）留存且摘要可核。

## 六、未覆盖

- **未重跑真实 Roboflow 链路**：本次增量为纯 HF 传输修复，RF 代码逐字节未变；c01 真实链路证据经复核适用。若要求在新候选上重取真实包，需注入受保护 RF 凭据，本轮未获该授权。
- **未重跑迁移与前端契约**：交接仅要求 full；两处对应实现相对 c01 未变，c01 的 0006 往返与 OpenAPI/生成类型证据继续适用。
- **未做浏览器验收**：本增量无 UI/接口字段变化，前端未消费 RF 任务接口；适用性判定为不适用。
- 未触碰 55432、demo 与 H6 证据。

## 七、收尾

- 全量结束、租约在 `finally` 中释放；测试实例按既有方式停回离线（`pg_ctl -m fast stop`，postgres 进程 0），55433 无 listener。
- 8014/5184 全程未占用。
- HEAD 未变、暂存为空；未提交、未推送。

## 八、证据位置

| 内容 | 路径 |
|---|---|
| 本轮证据根 | `.tmp/m42b-c04-ds-20261118/m42c-c02-independent/` |
| 全量（受保护入口） | `.tmp/m42c-development-20261120/checks/ds-m42c-c02-full-001/`（database/execution/pytest.xml/source-before-after） |
| HF 定向 JUnit | `m42c-c02-independent/hf-targeted.xml`（72） |
| 六项红相 | `hf-red.xml`（6 failed） |
| 六项绿相 | `hf-green.xml`（6 passed） |
| 换文件记录 | `red-swap-record.json` |
| RF 定向 JUnit | `rf-targeted.xml`（84） |
| 全量运行日志 | `full-run.log` |
