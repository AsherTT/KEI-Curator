# M4.2b candidate-04：看门狗归因修复开发自检

2026-11-18，GPT（Codex）。**开发自检完成，固定 candidate-04 后 awaiting_glm，独立验收 not run。** 未提交、推送或合并。

## 问题与最小修改

复核 [DS 四轮报告](deepseek-four-round-acceptance-2026-11-18.md)时，确认 H3 已验收的 HF 看门狗修复尚未进入主产品。看门狗主动中断代理连接，而随后时钟判断尚未到截止值时，原实现会误报 upstream_unavailable，期望 request_timeout。

只修改 HF 传输文件和对应 HTTP 测试：Event 保存主动中断事实；连接异常且标志已设置时抛出 TimeoutError，沿用现有错误映射。新增 resolve/check/fetch 三入口回归，驱动本机 socket。两文件文本与 H3 已验收版本相同，保留主文件换行；未整合 H3 其他 11 个实现成员。无依赖、迁移、API 字段或前端增量。

## 实际验证

| 检查 | 结果与证据 |
|---|---|
| 修复前 | 3 failed，均为 upstream_unavailable != request_timeout；watchdog-before/junit.xml 与 pytest.log。 |
| 修复后三入口 | 3 passed；watchdog-after/regression-3.xml。 |
| HTTP 模块 | 59 passed，0失败/错误/跳过；watchdog-after/http-59.xml。 |
| 后端全量 | 481 passed，0失败/错误/跳过，150.56秒；gpt-c04-full-001/pytest.xml。包含前述59项，不相加。 |
| 工程 | Ruff、format、mypy、ORM全部exit 0；全量runner六命令均成功。 |
| 真实 HF | 三份原件、24条记录，默认main/两历史SHA、重复幂等、超限、撤销许可、无自动加工/发布通过。外层real exit 0；超限CLI为预期exit 1。 |
| 不受影响部分 | 前端实现、OpenAPI/生成类型、迁移与candidate-03一致；复用DS四轮中15前端及迁移证据，本次未重跑。 |

回归主动缩短计时器回调，证明中断原因优先于随后时钟判断，不冒称复现Windows计时器自然调度原因。单元探针不用数据库；新全量和真实链路先SQL核实55433/kei_curator_test/kei_m3_audit，持有与H3共用的advisory lock 18031803，观察到其他活动查询数0后执行。该锁只保护遵守约定的任务，不宣称约束所有旧runner。

## 固定范围与交接

候选：`E:/Codex存储/KEICurator/.tmp/m42b-four-round-review-20261118/candidate-04`，承接旧候选179个M4.2b产品成员，仅2项变化，非全仓库所有实现。implementation-manifest及metadata给出完整摘要、字节和证据身份。

证据主目录为同级`m42b-four-round-review-20261118/`；新全量/真实原件另在`.tmp/m42b-fix-20261117/checks/gpt-c04-{full,real}-001/`。冻结只收日志、JSON、JUnit、原始响应和必要脚本，不纳入缓存、测试存储对象或凭据。

用户指定DS执行旧四轮的授权和模型身份已核实，见[报告复核](codex-four-round-review-2026-11-18.md)。旧结果仍对应candidate-03，本次为GPT开发自检，不改署独立验收。按[增量交接](incremental-handoff-04.md)继续本步验收，不进入Roboflow；55432、demo和旧候选保留。
