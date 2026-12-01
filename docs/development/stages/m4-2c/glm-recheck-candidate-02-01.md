# M4.2c candidate-02 独立复验报告（GLM）

日期：2026-11-22。执行者：GLM（原生 DSH 会话，模型 zcode-start-plan/GLM-5.3-Flash；root agent "lead"；未参与 M4.2c 任何候选的开发）。对象：M4.2c/candidate-02（21 实现成员 / 161 源 / 28 开发证据）。基线 HEAD 1fb98dba2812771faf459e42c50c5f1fb55cf6c4。

## 执行前核对（交接第 1 项）

- 三份清单 SHA 复算全部一致：implementation 5bd0221a…、source bbe78b2f…、evidence 7e20ad64…。
- 21 个实现成员与主工作区逐项 SHA 一致；161 个源成员与工作区逐项一致（0 漂移）。
- 相对 candidate-01 源级差异恰为两文件：backend/src/kei/acquisition/huggingface.py、backend/tests/test_huggingface_http.py；无新增/删除成员。

## 独立实跑

| 检查 | 结果 | 证据 |
|---|---|---|
| HF HTTP + transport 模块（交接第 2 项） | **passed** | .tmp/m42c-glm-acceptance/hf-http-transport-glm-001.xml：**72/72，0 失败 0 错误**；含原有慢协议 watchdog 六参数化（resolve/check/fetch × headers/chunk_header）、六项新固定时钟回归 test_watchdog_attribution_survives_late_monotonic_tick（六参数化全部 PASSED，期望 request_timeout）、proxy deadline 三项、response_close_cancels_watchdog |
| 受保护全量（交接第 3 项，独立轮次） | **passed（565→571 含新增 6 项回归）** | m42c-run/developer-evidence/checks/glm-m42c-c02-full-001/：Ruff/format/mypy/ORM 全 0，**571 passed in 177.43s，0 失败 0 错误 0 跳过**——candidate-01 三轮的 watchdog flaky 在 candidate-02 修复后未再出现 |
| 55433 身份 | **passed** | 离线→pg_controldata 核实实例 ID 7708048035022225280→SYSTEM 一次性任务启动；SQL 核验库名/端口/角色/实例 ID/用途注释，other_sessions=0；runner 内部断言同一身份与租约键 18031803 |
| 前轮证据适用性（交接第 4 项） | **adopted with source identity** | candidate-02 与 candidate-01 在 RF 定向（84 项）、真实链路、迁移、前端契约涉及的源成员摘要一致（161 源中仅 HF 两文件变化），因此 GLM candidate-01 报告中的 RF/迁移/前端/真实证据覆盖本次增量的相同路径；本轮未重跑 |
| 测试后漂移 | **passed** | 21/21 实现 + 161/161 源成员复验零漂移 |

## 收尾

- kei-test 会话 0、advisory 锁 0；55433 以 SYSTEM 任务 -m fast stop 停回离线（pg_isready 拒绝连接）。55432/demo/他人服务未动；无提交/推送。

## 结论

candidate-02 的 HF 修复经独立实跑确认：六项新固定时钟回归全部通过，原有慢协议用例保持通过，后端全量 571 项 0 失败（candidate-01 观察到的时序 flaky 已消除）；RF/迁移/前端/真实链路按源身份一致性沿用 candidate-01 的 GLM 原始证据。按 [codex-review-candidate-02-deepseek.md](codex-review-candidate-02-deepseek.md) 与本报告交 GPT 复核；通过后进入 M4.3。
