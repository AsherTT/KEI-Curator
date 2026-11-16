# M3.1：加工任务、派生产物与血缘基础

日期：2026-11-13。状态：`accepted`，独立测试及[GPT最终报告复核](codex-final-audit.md)通过；本步通过不代表整个M3通过。开发者：GPT（Codex）；本地提交基线：`9a3dd7f`，分支`codex/m3-processing`。上级范围见[M3 Spec](../m3/spec.md)，执行门禁见[角色规则](../../../collaboration/roles-and-workflow.md)。已有M2、M3-UI及文档整理已分4条中文提交保存，未推送；本步新实现尚未提交。

## 用户价值与本步范围

同一原件版本的加工输入、处理器、配置、运行尝试、输出摘要及失败原因可以追溯；失败后重试保留历史，工作进程中断可安全恢复，产物缺失可明确诊断，原件及旧可用版本保持不变。

本步先用真实的`input-manifest`基线处理器建立纵向链路：验证既有原件的大小和SHA-256，输出`input-manifest.json`与`integrity-report.json`。它只产出输入清单和完整性依据，语义质量始终为`not_evaluated`，不冒称PDF、OCR、XLSX或标注解析。具体解析在M3.2～M3.4实施；前端关键流程及派生发布/下载在相应后续步骤贯通，本步不新增未经确认的页面。

## 契约与执行

- 三张表保存加工运行、尝试和产物。运行固定输入version、摘要/大小、处理器版本、规则版本、模型信息（本处理器为空）、配置与配置摘要；尝试记录编号、状态、时间、错误、质量报告和实际资源数据；产物固定到具体尝试及输入位置。
- 本步处理器为`input-manifest`版本`1`，规则为`m3-integrity-1`。配置仅有严格布尔`include_filename`（默认true），控制输入清单是否带显示文件名；未知配置拒绝。配置/处理器/规则变化通过新运行保留，不能改写旧记录。
- 同一输入版本与同一幂等键的相同请求返回同一运行，不同请求返回409；不同配置使用新键产生新运行。失败或中断后重试新增尝试，重复请求queued或已成功任务复用现有记录。
- HTTP只建任务、读历史和请求重试；独立CLI执行一次指定运行，不在API中解析，不增加常驻调度、Redis或新解析依赖。
- 每个运行用PostgreSQL advisory lock排除并发执行与错误恢复。执行连接独立且物理关闭，锁及状态事务使用同一连接；活动执行不能恢复，失去执行者的running尝试经显式恢复记为interrupted，再请求重试。
- BlobStore按内容寻址保存输入与输出，绝不覆盖。读取加工记录时核验产物是否存在且摘要/大小正确；历史成功不因后来丢件而被改写，可用性另列。
- processing不新增发布事件，不开放派生下载；内部允许验证未发布/隔离原件，既有原件发布、许可和下载门禁继续由Catalog执行。完整性通过不代表处理结果允许发布。

| 入口 | 本步行为 |
|---|---|
| `POST /api/v1/versions/{version_id}/processing-runs` | 带Idempotency-Key建立queued运行 |
| `GET /api/v1/versions/{version_id}/processing-runs` | 分页读取运行历史 |
| `GET /api/v1/processing-runs/{run_id}` | 输入快照、全部尝试及产物/位置/可用性 |
| `POST /api/v1/processing-runs/{run_id}/retry` | 失败/中断后新增queued尝试 |
| `python -m kei.processing.worker run <运行ID>` | 独立进程执行指定运行 |
| `python -m kei.processing.worker recover <运行ID>` | 确认无活动执行者后记录中断 |

复用当前SQLAlchemy、Alembic、PostgreSQL与BlobStore，不升级依赖。开工已复核成熟项目[SQLAlchemy官方仓库](https://github.com/sqlalchemy/sqlalchemy)与[既有M3调研](../../../research/m3-processing-foundation-2026-11-11.md)；锁和连接语义依据[PostgreSQL官方说明](https://www.postgresql.org/docs/current/explicit-locking.html#ADVISORY-LOCKS)、[SQLAlchemy连接池说明](https://docs.sqlalchemy.org/en/20/core/pooling.html#switching-pool-implementations)。现有10MiB输入限制沿用；只记录实测耗时/字节，不宣称吞吐或重解析预算已验证。

## 自检与GLM测试链路

| 验收面 | 必须实际覆盖 |
|---|---|
| 纵向链路 | 固定输入→HTTP入队→独立执行→两份JSON产物；摘要、大小、血缘与not_evaluated正确 |
| 幂等与并发 | 同键重复/冲突、不同配置；并发建任务/执行不重复尝试或产物 |
| 失败与恢复 | 输入缺失/损坏、存储不可写；错误保留，修复后新尝试；活动进程不可恢复，真实CLI中断后恢复重试 |
| 历史保留 | 新坏原件或新坏运行不影响旧成功记录及已发布原件；成功重试不改写产物 |
| 输出缺失 | 删除或损坏派生产物后显示不可用，历史成功及输入快照仍可读 |
| 业务门禁 | processing全过程没有新publication_events，许可撤销仍阻断原件下载 |
| 持久化与迁移 | 新app/新CLI读取同一记录；迁移升降级与ORM一致 |
| 回归 | 后端全部既有回归、Ruff/format/mypy；OpenAPI快照/类型更新后前端unit/type/build |

测试仅使用`kei_curator_test`，本阶段不启动浏览器或重置业务库。GLM在固定候选上执行本步矩阵并如实记录实际角色、结果和证据；无新增页面，本步浏览器新增流程不适用，既有浏览器证据按实现影响复用，不冒称本轮重跑。

开发完成后记录自检、固定含未跟踪文件的候选及哈希，设为`awaiting_glm`并停止进入M3.2。本步新实现保持未提交，等GLM实际测试和GPT报告复核后再依授权保存；提交既有积累不自动授权提交尚未验收的新阶段。
