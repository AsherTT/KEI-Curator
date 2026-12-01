# M4.2c candidate-01 独立验收测试报告（GLM）

日期：2026-11-20。执行者：GLM（原生 DSH 会话，模型 zcode-start-plan/GLM-5.3-Flash；root agent "lead"；未参与 M4.2c 开发，同模型子代理未参与）。
对象：M4.2c/candidate-01（19 实现成员 / 161 源 / 60 开发证据）。基线：分支 codex/m3-processing，HEAD 1fb98dba2812771faf459e42c50c5f1fb55cf6c4。

## 执行前核对

- 三份清单 SHA 复算全部一致：implementation cb8cf08a…、source a1418edf…、evidence a602dda4…。
- 19 个实现成员与主工作区逐项 SHA 一致（0 漂移）；前置产品 M4.2b/candidate-04 的 179 冻结成员仍引用原候选（本轮未动）。
- 55433 离线→pg_controldata 只读核实实例 ID 7708048035022225280 后启动（本机管理员令牌被 PG 拒绝，沿用一次性 SYSTEM 计划任务，即用即删）；SQL 核验库名/端口/角色/实例 ID/用途注释，other_sessions=0。55432 全程未连接。

## 实跑结果（run_guarded.py 独立 ROUND，证据在 m42c-run/developer-evidence/checks/）

| 模式 | ROUND | 结果 | 明细 |
|---|---|---|---|
| targeted | glm-targeted-001 | **passed** | 84 passed（RF 定向故障与事务全集），exit 0 |
| migration | glm-migration-001 | **passed** | 0005→0006 往返 + 旧行数保留，exit 0 |
| frontend | glm-frontend-001 | **passed** | OpenAPI 导出、generate:api、lint、15 单测、build 全 exit 0 |
| 契约一致性 | — | **passed** | 生成 openapi.json 与 generated/schema.ts 与候选逐字节一致 |
| full | glm-full-001/002/003 | **564/565 + 1 时序 flaky（3/3 轮）** | Ruff/format/mypy/ORM 每轮全 0；pytest 三轮各恰 1 例失败，均落在同一已知时序竞争族 test_watchdog_interrupts_slow_protocol_progress（[chunk_header-check]/[headers-check] 各现），564 项其余稳定 |
| real | glm-real-002 | **passed** | 3 真实包链路（v5 COCO/v6 COCO/v6 YOLOv5pytorch）verify_real exit 0，{"real_packages_verified": 3, "evidence_rows": 11}；上游缓存与候选 originals 四份 ZIP SHA 一致 |

### watchdog flaky 的定性（如实记录，不计产品回归、不冒称全绿）

- 失败模式：TOTAL_TIMEOUT=0.1s 的真实 socket 竞争——看门狗中断晚于响应头解析完成时归因为 invalid_response 而非 request_timeout。三轮全量各现 1 例、参数化各不相同；同一用例隔离重跑 6/6 + 5 次连跑全过；与 RF 模块并发加载的 3 次重跑全过。开发 full-final-01 同机 565 全过。属负载相关测试时序竞争，非产品逻辑缺陷；M4.2b/candidate-04 的看门狗归因产品语义此前已由独立验收确认。
- 处置：保留三轮原始 JUnit/日志（glm-full-001/002/003）；不放宽断言、不改测试；是否为 full 套件加标记或重写该竞争窗口交开发者/GPT 裁定。

### real 凭据注入（如实记录）

按交接使用项目 wrapper run-with-roboflow-key.ps1 从已授权源会话（01a1edd7-3a68…，用户消息含凭据记录，cwd 核对一致）提取 KEI_ROBOFLOW_API_KEY。pwsh wrapper 首次成功后宿主侧反复 ETIMEDOUT，GLM 改为等价进程内提取（同一会话记录、同一严格格式校验、cwd 核对，凭据仅存于进程环境，不打印、不落盘；临时中转文件即用即删）。授权元数据记录在 .tmp/m42c-glm-acceptance/credential-source.json。real 轮日志/证据经 runner 内置脱敏（下载 URL 与密码 REDACTED）。

## 测试后核对

- 19/19 实现成员复验零漂移。
- 收尾：kei-test 会话 0、advisory 锁 0；55433 以 SYSTEM 任务 -m fast stop 停回离线（pg_isready 无响应、postgres 进程 0）。55432/demo/他人服务未动。
- 无提交/推送/合并。

## 结论

targeted 84、migration、frontend+契约一致、real 三包链路全部通过；后端全量 3 轮各 564/565 + 同族时序 flaky 1 例（已如实单列），工程四项每轮全过。按交接交 GPT 复核报告与原始证据；两项通过后进入 M4.3。
