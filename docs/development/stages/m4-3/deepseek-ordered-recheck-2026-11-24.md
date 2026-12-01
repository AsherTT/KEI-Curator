# M4.3/candidate-01：按规定顺序的复验（DeepSeek）

2026-11-24，DeepSeek（`deepseek-v4.1-flash`，原生 DSH 会话 `2cd723e7-41b9-42d6-b718-6724b16ccb6a`）。

对象：[GPT 的更正复核与验收顺序](codex-review-response-verification.md)。本轮按该文档规定的**迁移 → 前端 → 定向 → 全量 → daemon** 顺序执行。

## 结论

**四步已完成并通过；daemon 步因时间窗限制尚未执行。**

| 步骤 | 结果 | 计数 |
|---|---|---|
| migration | **passed** | `0007 → 0006 → 0007`，旧行保留、Retry-After 回填 |
| frontend | **passed** | OpenAPI/生成类型/ lint / 单测 15 / build 全 exit 0 |
| targeted | **passed** | **105 passed** |
| full | **passed** | **579 passed** |
| **daemon** | **未执行** | 需北京时间 09:00 后 |

## 一、先更正自己的两处问题

按 [codex-review-response-verification.md](codex-review-response-verification.md)，我核对并修正：

**1. 更正稿根字段仍写 `accepted`** —— 属实。我只加了 `correction` 块，根字段没改，容易误导。已改为：

| 字段 | 原值 | 现值 |
|---|---|---|
| `status` | `accepted` | `superseded` |
| `accepted_by` | `deepseek-m43-c01` | `null` |
| `role_substitution` | 声称替代 GLM | `WITHDRAWN - see correction_2026_11_23` |
| 新增 `status_note` / `authoritative_state` | — | 明确指向 state revision 67 |

**2. 前次复核引用的旧摘要** —— 复核方已把更正前后的两份回执分别保存并复算（`1e39e5f5…` / `388a3723…`，我核对均匹配），处理得当。

## 二、规定顺序下的四步实测

轮次名 `ds-c01-recheck-01`，使用固定交接的受保护入口 `run_checks.ps1`，目标为已核实的 `127.0.0.1:55433/kei_curator_test`（实例 ID `7708048035022225280`、用途标记一致、启动前零占用）。

| 步骤 | 命令退出 | 关键输出 |
|---|---|---|
| migration | 0 | `0007 → 0006 → 0007 passed, legacy rows retained, latest Retry-After restored` |
| frontend | 0 / 0 / 0 / 0 / 0 | `openapi`、`generate-api`、`lint`、`test`(15 pass)、`build` |
| targeted | 0 | JUnit `tests=105 failures=0 errors=0 skipped=0` |
| full | 0 / 0 / 0 / 0 / 0 | ruff、format（94 文件）、mypy（41 源）、orm、pytest **579 passed** |

**契约一致性**：前端步骤重新生成 `openapi.json` 与 `schema.ts` 后，两者与候选清单摘要**仍逐字节相同**（`423e777b…` / `074bf4c9…`）。

**零漂移**：四步跑完后实现 **18/18**、源 **171/171** 与清单一致；每步 `source-before.json` 与 `source-after.json` 均相同。

## 三、一处执行器问题（非产品缺陷、非测试失败）

包装脚本整体退出 1，但**四个步骤全部 exit 0**。原因是停库检查：

```
stop: 1, status_after_stop: 0, cluster_after: "shutting down"
error: The test cluster did not verify as cleanly shut down.
```

`pg-stop.log`：

```
等待服务器进程关闭 ............................ 失败
pg_ctl: server进程没有关闭
提示: "-m fast" 选项可以立即断开会话
```

**根因**：控制器用 `pg_ctl -m smart stop`，该模式等待现有会话自行断开。刚跑完 579 项测试时连接池仍有残留连接，smart 停止在包装脚本的检查点超时并报失败。

**实际状态**：我在脚本退出后复查 —— 55433 无 listener、postgres 进程 0、磁盘 `shut down`。即服务器在检查点之后**已经正常关闭**，只是检查太早。

**分类**：执行器/时序问题，不是产品缺陷，也不是测试失败。与 [H6 候选 04 复核](../project-hardening/h6-storage-restore-04-final-review.md)记录的「停库证据需补强」属同一类。建议控制器在 smart 超时后回落 `-m fast` 并等待，或延长检查窗口。

## 四、daemon 步：时间窗阻塞

文档要求「在北京时间 09:00 后运行」。本轮启动时北京时间 **02:27**，无法满足。这不是环境缺失，而是产品自身的日计划窗口：

| 位置 | 约束 |
|---|---|
| `.tmp/m43-development-20261122/verify_daemon.py` | `assert local.hour >= 9, "daemon daily test must run during the configured daily window"` |
| `backend/src/kei/acquisition/scheduler.py` | `if local.hour < 9: return result` —— 09:00 前不派发日计划 |

伪造时钟会直接作废该步证据，故未执行。记录于 `window-blocker.json`。

**后续计划**：09:00 后运行 daemon 步，并**立即**留存检查与获取尝试的 ID、状态及各自 `scheduler_run_id`，核对同一 Dagster 实例两次运行成功；同轮保留固定快照摘要、版本/发布计数与停库证据。顺序上必须在迁移与全量之后，否则会被 TRUNCATE 与降级清掉。

## 五、状态与门禁

- 产品任务卡：**revision 67，M4.3 `awaiting_glm`，`test.status=not run`，`replacement_authorization=null`**。
- 本轮是**技术复验**，不改变门禁。正式独立验收仍需 GLM 实测，或用户**针对本候选**的明确指定（不能沿用 H6 的授权）。
- 真实 Roboflow 导出仍由受控用例覆盖，非真机验证。

## 六、证据位置

| 内容 | 路径 |
|---|---|
| 本轮证据根 | `.tmp/m42b-c04-ds-20261118/m43-ordered-recheck/` |
| 运行日志 | `run-01.log`（参数格式失败，保留）、`run-02.log` |
| 四步证据 | `.tmp/m43-development-20261122/checks/{migration,frontend,targeted,full}-ds-c01-recheck-01/` |
| 控制与停库记录 | `…/ds-c01-recheck-01-control/`（含 `pg-stop.log`、`pg-status-after-stop.log`） |
| 本轮结论 | `round-01-result.json` |
| 时间窗阻塞 | `window-blocker.json` |
