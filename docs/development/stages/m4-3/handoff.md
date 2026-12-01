# M4.3 周期检查、限流与恢复验收交接

2026-11-23。开发者 `gpt-m43-codex`。固定对象为 `M4.3/candidate-01`，分支 `codex/m3-processing`，HEAD `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`。独立验收由 GLM 执行，状态见产品任务卡。[M4.3 Spec](spec.md) · [当前任务](../../../collaboration/current-state.md#当前产品任务)

## 实现与开发自检

- Dagster 1.13.31 在独立依赖环境中读取 KEI 的调度投影。启用的日订阅按北京时间 09:00 检查，手动请求沿用许可门禁。调度器串行领任务，来源共享 Retry-After，暂时失败按原任务有限重试。固定原件获取需要显式申请，Roboflow 周期检查只发现版本。
- 尝试记录关联 Dagster run ID。失去租约的执行者停止提交，后续运行可以恢复。迁移 `0007_acquisition_schedule` 增加关联字段和来源冷却状态，并回填仍有效的旧限流期限。
- 后端定向 105 项、全量 579 项通过。Ruff、格式、mypy 和迁移与 ORM 的结构比对通过。实际测试库完成 `0007 → 0006 → 0007`，旧尝试保留，较晚的有效限流期限回填。前端重新生成 OpenAPI 和 TypeScript，15 项单测、Lint 和构建通过。
- 独立 E 盘 Dagster 实例通过正常 sensor 与 daemon 入口实跑。首次运行从英国政府公开数据源固定一份 93,502 字节的统计快照。停止本次 daemon 进程树后，使用同一 Dagster 实例重启，执行显式申请并导入同一 CAS 对象。仅一次日检查、一个版本、零发布，两个运行 ID 分别登记于检查与获取尝试。中文路径在隐藏启动时曾因控制台编码解析失败，启动脚本改用 ASCII JSON 传递路径后，完整复跑通过。

## 冻结范围与证据

在 `E:/Codex存储/KEICurator/.tmp/m43-development-20261122/candidate-01/`。以 `metadata.json` 为入口，`source-manifest.json` 覆盖 `files/` 的所有源成员，`implementation-manifest.json` 列出相对 M4.2c/candidate-02 的实现差异，`evidence-manifest.json` 绑定开发证据。产品任务卡登记实现清单摘要。

| 开发证据 | 同级 `checks/` 目录 |
|---|---|
| 早期定向 | `targeted-01/pytest.xml` |
| 最终迁移、全量与前端 | `migration-final-01/`、`full-final-01/`、`frontend-final-01/` |
| 实际 daemon、两次运行及固定快照 | `daemon-resume-02/daemon-steps.json`、两份 daemon 日志和固定清单内的 CAS 路径 |
| 初次隐藏启动错误 | `daemon-resume-01/daemon-first.log` |
| 测试实例归属、正常停库和监听证据 | `resume-02-control/lifecycle.json`、`final-01-control/lifecycle.json` |

## 独立执行

1. 实算快照和当前实现范围摘要，确认 Spec、候选及实际模型。使用经身份核实的 `127.0.0.1:55433/kei_curator_test`，系统 ID `7708048035022225280`，先获取测试租约。验收运行另设 E 盘 Dagster Home、临时目录与对象目录。
2. 用锁定的 Dagster 环境和 `scripts/dagster.ps1` 的 `sync`、`start`、`run`、`stop` 入口复验。显式配置 `DAGSTER_HOME`、`KEI_DATABASE_URL`、`KEI_STORAGE_ROOT`。在北京时间 09:00 后用每日订阅验证真实公开源检查，重启同一 Dagster 实例后执行显式获取，对比两次运行 ID、CAS 摘要、版本数和发布数。用可控故障分别覆盖限流、重试上限、暂停、并发、中断、进程失去租约及 Roboflow 发现与显式导出。
3. 独立复跑迁移、后端回归和前端契约工程检查。记录各项实际命令、结果、执行者、原始证据及停库状态。证据以当前状态里的八项必测 ID 绑定本候选。

浏览器验收不适用。现有来源页面只提供来源登记与许可管理，订阅调度页面尚未实现。OpenAPI 的差异是已有获取与检查尝试响应增加两个可空的运行 ID 字段，当前页面未使用这两种响应。共享 Catalog 的现有上传路径保持原入口与行为。真实 daemon 轮次使用公开官方源，限流、许可撤销和 Roboflow 导出由受控用例覆盖。[浏览器验收规则](../../../collaboration/roles-and-workflow.md#glm--deepseek-的-dsh-浏览器测试)
