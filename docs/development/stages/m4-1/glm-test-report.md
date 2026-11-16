# M4.1 GLM 独立测试报告

> 只报告真实执行结果。未运行、受阻和跳过分别列明。

## 测试对象与计划

- 任务／Spec 与验收条件：[M4.1订阅与检查任务基础](spec.md)完成条件矩阵（参数与权限边界、订阅幂等与状态、检查排队与并发、真实PG纵向链路、错误与回滚、重试与检查点、活执行者保护、真实进程中断恢复、无副作用边界、迁移与回归）。
- 测试角色／实际模型版本：**GLM**（本DSH会话实际执行；宿主未提供可核对的具体模型版本，不虚构）。执行时间2026-11-16 01:10～01:45。
- 是否参与该阶段开发：**否**（开发者GPT Codex及同模型High子代理）。本轮为GLM独立实测。
- 分支／baseSHA／headSHA／dirty：`codex/m3-processing`；base=head=`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`；暂存为空；dirty为M3未提交实现+M4.1增量（不拆分——待测对象以candidate-01完整源树固定）。
- 候选快照／清单哈希与测试前后一致性：`E:/Codex存储/KEICurator-audits/M4.1/candidate-01`。
  - `manifest.json` SHA `b761f7c812f2d72c5f608855ce27ce39fade60ff29d3f25bf40a5b86de51bf29`✅；`implementation-manifest.json` `501697e1…`✅；`delta-from-baseline.json` `e6fda026…`✅；`developer-evidence/manifest.json` `9f23090f…`✅（四份清单哈希均与metadata一致）。
  - **逐文件校验：源树1048/1048全通过**（112,813,929字节一致）；**开发者证据1442/1442全通过**（4,602,679字节）。
  - **候选↔工作区漂移0**（测试前）；**测试后复核仍0**——包括frontend轮重新生成的`openapi.json`与`schema.ts`，逐字节与冻结契约一致。
  - 开工基线`baseline-01/manifest.json`（1038成员，`e9395d95…`）按交接仅哈希引用，未逐文件核对（无文件副本）；增量10增/18改/0删，产品实现=新增7（迁移0004、acquisition模块5文件、test_subscriptions.py）+修改6（database adapters、bootstrap、conftest、serve_api、openapi/schema生成）。
- 测试时间与环境：2026-11-16；Windows、Python 3.12.10（backend/.venv，未装新依赖）、Node 24、PostgreSQL 18.6两实例。**隔离目标127.0.0.1:55433/`kei_curator_test`（角色kei_m3_audit，凭据沿用受控pw文件，不落报告）**——targeted/full轮先执行目标断言确认`current_database()=kei_curator_test AND inet_server_port()=55433`。55432保留库全程只读未动（本轮末实测计数assets=486/publication_events=120，与M3收口时一致量级，且该库无subscriptions表——本步迁移从未触及它）。
- 计划范围：交接单三入口轮（targeted/full/frontend）+GLM独立CLI探针+具名用例对Spec矩阵的覆盖映射核对。
- 覆盖映射（需求→用例→证据）：49项新增用例与Spec矩阵映射见下文"具名覆盖"；JUnit XML与日志在E盘证据区。
- 不在本轮范围：真实外部连接器/HF/Roboflow请求、下载、429策略、Dagster调度、生产订阅UI（`not implemented`，留给M4.2+）；M3双轴不重复（交接单明确）。

## 执行记录

| 用例／套件 | 实际命令或操作 | 工具及版本 | 结果 | 证据绝对路径 |
| --- | --- | --- | --- | --- |
| 复验脚本身份 | 候选`developer-evidence/work/`冻结副本与`.tmp/m41-20261115/`现存三脚本逐一SHA比对 | Python hashlib | pass（3/3一致） | …\m41\evidence-manifest.json |
| 目标确认 | `run_checks.py`内置：`SELECT current_database(),inet_server_port()`断言 | SQLAlchemy | pass（每轮首步） | checks\glm-*\target.log |
| 迁移往返 | `check_migration.py`：upgrade head→降级0003→重升；旧M3表保留、新表移除后重建断言 | Alembic | pass | checks\glm-targeted-001\migration.log |
| 新增集成49项 | `pytest tests/test_subscriptions.py -ra --junitxml`（55433） | pytest 9.2.0 | **49 passed（9.24s）** | checks\glm-targeted-001\pytest.xml/.log |
| Ruff/format/mypy | `ruff check`/`format --check`/`mypy` | ruff/mypy | pass（70文件格式/33源文件类型） | checks\glm-full-001\{ruff,format,mypy}.log |
| ORM↔迁移对照 | `check_schema.py`（Alembic `compare_metadata`：列/类型/索引/FK/唯一约束+命名CHECK集合） | Alembic | pass（无差异） | checks\glm-full-001\orm-schema.log |
| 后端全量回归 | `pytest -ra --junitxml`（55433） | pytest | **324 passed（52.82s）**＝275既有+49新增 | checks\glm-full-001\pytest.log |
| OpenAPI/生成类型一致性 | frontend轮真实重导出OpenAPI→重生成schema.ts→与候选冻结版本比对 | openapi-typescript | **pass（逐字节一致）**；轮内openapi/generate步骤退出码0 | checks\glm-frontend-001\{openapi,generate}.log、生成文件SHA比对记录 |
| 前端lint/单元/构建 | `npm run lint/test/build`（脚本print遇GBK✨字符崩溃系GLM控制台编码问题，openapi/generate实际成功；三步以UTF-8环境独立补跑） | oxlint/vitest/vite | pass（0警告；**15 pass**；built 215ms） | checks\glm-frontend-001\{lint,test,build}-glm.log |
| **GLM独立CLI探针** | TestClient(当前源码)建来源/资产/订阅→生产CLI `python -m kei.acquisition.worker run <CHECK_ID>` | 真实子进程 | **pass**：订阅201；读模型`{enabled,source_allowed,checkpoint_revision:0,last_checked_at:null,connector_status:not_connected}`、**内部opaque checkpoint不经HTTP暴露**；排队201；**CLI退出1+`connector_unavailable`**；检查failed+该错误码；retry 200 | …\m41\cli-probe.json |
| 无副作用边界抽验 | 具名用例`test_subscription_checks_do_not_modify_existing_original_or_publication`断言核对（发布原件字节不变+`AssetVersion`计数=1+`PublicationEvent`计数=1）+55433/55432两库计数实查 | pytest+SQLAlchemy | pass | checks\glm-targeted-001\pytest.xml、本报告SQL记录 |
| 具名覆盖映射 | 49用例对Spec完成条件矩阵9验收面归类 | 脚本统计 | 9/9面全覆盖（27+2+3+4+10+2+1具名，unmapped=0） | 本报告具名清单 |

- 计数单位与去重规则：targeted轮49与full轮324中的49为同一套用例（不同轮次执行），**不累加为覆盖数**；后端覆盖=324项（含49新增），前端单元15项。
- 计划总数：Spec完成条件矩阵10验收面；其中"迁移与回归""活执行者保护""真实进程中断恢复"由上述轮次与具名用例覆盖。
- pass：上述全部。
- fail：无。
- blocked：无。
- skipped：无。
- not run：真实官方/HF/Roboflow来源请求、下载与429策略、Dagster调度、生产订阅页面、浏览器新增流程（本步无生产UI改动，不适用）、非ASCII资源路径（Spec声明适配器阶段扩展）。
- 核对：计划=pass+not run；无未说明增减。
- 失败详情：无产品失败。一次执行环境问题如实记录：`run_checks.py`的`print`在GLM控制台GBK编码下遇openapi-typescript输出✨字符抛`UnicodeEncodeError`导致frontend轮脚本中断（**openapi/generate两步实际退出码0且产物与冻结契约一致**）；lint/test/build三步以UTF-8环境独立补跑通过。该现象属GLM控制台编码，不属产品或脚本检查逻辑。
- 重试记录：frontend轮补跑单列，不计入重复覆盖。

## DSH 浏览器测试

- 实际使用的插件：本轮**不适用**——本步无新增生产页面/交互（Spec与交接单明示"DSH新增UI流程不适用"）；未以M4.0原型点击冒充业务实测。

## 具名覆盖映射（49项→Spec矩阵）

- 参数与权限边界（27）：三种结构化目标持久化×3、未批准来源/跨来源资产×2、HTTP拒绝未批准目标与写入字段×20、伪造checker结果/缺失对象/非法分页×1、幂等冲突与分页×1。
- 订阅幂等与状态（2）：幂等冲突+分页；暂停不阻断手动排队+目标不可重绑。
- 检查排队与并发（3）：同键幂等+单活跃；并发创建/排队唯一记录；活执行锁不可抢+其它订阅可跑。
- 真实PG纵向链路（4）：成功原子提交观察/任务/checkpoint；不同revision/representation建不同固定任务；后续失败保留旧checkpoint/任务/检查时间×2（含带空白游标参数）。
- 错误与回滚（10）：checker已知/未知错误固定脱敏×3；非法内部结果不部分提交×4（超量/重复/naive时间/URL）；许可在排队/执行/提交时重验×3。
- 重试与检查点（2）：旧失败检查不能倒退已推进的checkpoint；真实进程connector_unavailable失败→retry→子进程running→实际终止→recover→interrupted→retry→新服务完成恢复。
- 无副作用边界（1）：订阅检查不改既有原件/版本/发布。
- 契约细节核对（读模型抽样，GLM独立探针）：`connector_status=not_connected`、`checkpoint_revision`可见而内部opaque checkpoint不经HTTP读写——与Spec"可读订阅状态"一致。

## 结论与交接

- 对验收条件的结论：**通过**。Spec完成条件矩阵10验收面全部有实际执行证据；迁移往返、ORM对照、契约一致性、隔离与无副作用边界均独立验证；默认CLI诚实失败边界（`connector_unavailable`退出1）经GLM独立探针证实。
- “全量”对应：后端324（全部套件）+前端15单元+工程检查+迁移往返+契约一致；**不含**真实外部来源交互（not implemented，Spec范围外）。
- 剩余风险／修复后需重测范围：无本轮发现的产品缺陷。`run_checks.py`的print编码兼容可作为开发者便利性小修（不阻塞）；真实来源接入（M4.2a）须按计划另行实测。
- 报告、日志和截图位置：`E:/Codex存储/KEICurator-audits/M3/evidence/glm/m41/`（22文件含`evidence-manifest.json`逐文件SHA；checks\glm-{targeted,full,frontend}-001\、cli-probe.json）；开发者原始证据在候选`developer-evidence/`（1442文件已逐文件核对）。
- 下一角色与任务：GPT复核本报告与证据；通过后进入M4.2a真实官方来源接入。本轮无提交、无推送；未进入M4.2。
