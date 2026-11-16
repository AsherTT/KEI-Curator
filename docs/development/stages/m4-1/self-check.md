# M4.1 开发自检

2026-11-15。执行者：GPT（Codex）及同模型 High 开发子代理。**开发自检通过，状态 `awaiting_glm`；GLM 独立测试 `not run`。** 本报告不替代独立验收。范围以 [Spec](spec.md) 为准，下一角色操作见 [交接单](handoff.md)。

## 实际交付

新增订阅、检查、尝试、上游观察及固定待获取任务五张 PostgreSQL 表；新增 HTTP 创建/查询/暂停/排队/重试接口和单次 CLI 执行/恢复入口。来源许可在创建、排队、执行、提交结果时重新核对。检查点、观察和固定任务同事务提交；重复请求复用记录，进程中断后保留尝试并显式恢复。

本步没有真实来源连接器、下载、CAS 写入、自动发布、Dagster 或生产订阅页面。默认 worker 返回 `connector_unavailable`，不是联网检查成功。内部可信确定性 checker 用于验证实际 HTTP→PostgreSQL→业务服务的持久化契约；不允许 HTTP 注入上游结果。固定任务状态仅 `discovered`。

## 待测版本与环境

- 工作区 `E:/Codex存储/KEICurator`，分支 `codex/m3-processing`，base/head 均为 `9a3dd7f9f08a322c6bd2f081483fe492d214b70d`；既有 M3 未提交代码保留，暂存为空，未提交/推送/合并。
- 开工前基线 `E:/Codex存储/KEICurator-audits/M4.1/baseline-01/manifest.json`，1038 个源成员，SHA-256 `e9395d95f665b981b08b05e09a1315d539c4cbbd3ad69b1d6b774cd10d06bd9b`。这是预实现文件哈希基线，不是完整文件副本。
- 自检完成后的待测对象另存 `E:/Codex存储/KEICurator-audits/M4.1/candidate-01`；确切文件/字节/摘要以其 `metadata.json`、`manifest.json` 和 `delta-from-baseline.json` 为准。完整源树包含既有 M3，只有本步增量属于 M4.1。
- 真实数据库测试均先执行目标查询并确认 **`kei_curator_test / 55433`**，角色 `kei_m3_audit`。只在该隔离实例迁移和清理测试表；没有操作 `55432` 业务实例。
- Python 使用 E 盘 `backend/.venv`；TEMP/TMP、Ruff/mypy/npm/Playwright 缓存、pytest 临时目录和对象都在 E 盘。未安装新依赖。凭据从既有 E 盘受控文件读取，未写入日志或候选。
- 旧 API8022/Vite5183 未重启，不能作为本步新接口服务；实验 demo 工作树和服务没有操作。当前业务测试使用最新源码创建 TestClient 及独立 worker 进程。

## 执行与结果

原始日志在 `.tmp/m41-20261115/checks/`，冻结副本为候选的 `developer-evidence/work/checks/`。各轮 `execution.json` 保存实际命令、工作目录、开始/结束时间及退出码；pytest XML 保存具名用例结果。各计量分开，不把多轮相同用例累加为覆盖数。

| 轮次 | 实际执行 | 结果及适用范围 |
|---|---|---|
| `targeted-001` | 数据库目标确认；迁移 upgrade→降级0003→重升；新增集成测试 | 迁移通过；43 passed / 5 failed，11.21s。首次发现新读模型时间字符串不一致，原失败证据保留。 |
| `targeted-002` | 同一迁移往返；修复后的新增集成测试 | 48 passed，11.13s；旧表保留、新表移除及重建断言通过。此时尚未增加空白游标参数用例。 |
| `frontend-001` | 从 FastAPI 导出 OpenAPI；生成 TypeScript；lint、Node 单元、tsc 和 Vite build | 全部退出0；15 单元通过。未改生产页面样式或交互。 |
| `full-001` | 后端 Ruff、format、mypy、完整 pytest | 323 passed，52.49s。属于增加空白游标用例之前的检查，不用它冒称最终源的全量结果。 |
| **`full-002`（最终）** | 数据库目标确认；Ruff；format；mypy；新表 ORM/迁移对照；完整 pytest | **全部退出0，324 passed，56.43s**，含275项既有回归及49项本步用例。format 70文件、mypy 33源文件通过。执行于2026-11-15 23:34:21～23:35:20（上海时间）。 |

新表 ORM 对照实际使用 Alembic `compare_metadata`，检查列、类型、索引、外键、唯一约束无差异，另核对 CHECK 约束名称集合。CHECK 表达式不是由该名称对照证明等价，实际约束以迁移和集成断言为依据。迁移往返在最终轮之前完成，此后只修改读模型及内部结果校验，没有修改表定义或迁移。

封存前另执行 `check_final_contract.py`：最终 FastAPI OpenAPI 与生成快照的 JSON 值完全一致；将 Windows 导出产生的 CRLF 规范为 LF，并断言 JSON 无变化，`git diff --check`通过，结果保存在 `final-contract.json`。复验导出脚本同步固定 LF。该调整只有换行，没有改 API 语义或已测试的前端行为；没有因此重复运行单元/构建。首轮静态类型标注修正记录也保留在 `mypy-first.log`，以最终 Ruff/mypy 结果为准。

最终新增49项覆盖：三种结构化来源目标；准入/许可/资产归属；参数与未知字段拒绝；幂等冲突和分页；暂停与手动检查；单活动检查；并发创建/排队；观察、任务及游标原子提交；无变化和不同revision/representation；上游时间缺失；失效许可与非法结果回滚；固定脱敏错误；重试历史与旧检查点拒绝；活动 worker 锁；实际进程中断恢复；不改既有原件/版本/发布事实。

真实进程用例先调用生产 CLI，确认默认 `connector_unavailable` 失败；随后重试，在子进程使用内部 checker，确认 running 已持久化后实际终止该进程，再由生产 CLI recover、HTTP retry 和新服务实例完成恢复。子进程未连接外部来源。成功用例的详细 CLI 输出由测试捕获并断言，未另建逐操作 SQL/控制台账本；现有原始证据是执行日志、JUnit、测试源码和保留的临时产物，不能描述成不存在的完整逐步录屏或账本。

## 自检中修复的问题

1. 首轮五项失败是同一时间在创建响应中为 UTC `Z`、从 PostgreSQL 读取后为 `+08:00`，导致幂等响应比较不同。仅将本步五个 Read 模型的时间统一输出 UTC，未改变 Catalog 的时间或全局 `utc_now`；复测通过。
2. 最终检查发现内部 opaque checkpoint 会继承输入模型的去首尾空白规则，可能改写上游游标。为 `CheckResult` 单独保留空白，仍拒绝控制符/超长值；参数化正常与带空白游标，最终49项及完整324项通过。该模型不通过 HTTP 暴露，未改变已生成的外部 OpenAPI 契约。

## 未覆盖与下一门禁

GLM 尚未执行本步；真实官方/HF/Roboflow 请求、下载、429策略、Dagster 调度与生产订阅页面均 `not implemented / not run`，留给对应小阶段。当前安全标识限定 ASCII；真实来源需要非 ASCII 路径时在适配器阶段明确扩展及测试。计划 `daily` 仅保存每日09:00语义，没有到时触发。未做压测或推断性能数字。

本步无生产 UI 变化，新增浏览器流程不适用；M4.0 原型13组操作仅为内存合成示例，不计入本步业务测试。没有重跑独立 Docling/OCR/XLSX/标注语义脚本或浏览器全套；既有后台 pytest 全量回归已实际执行，不将其外推为重新验证全部解析运行环境。

按 [小阶段规则](../../../collaboration/roles-and-workflow.md#大阶段与小阶段) 固定版本后停在 `awaiting_glm`。**等待 GLM 实测及 GPT 报告复核后才进入 M4.2a；本轮无新提交或推送。**
