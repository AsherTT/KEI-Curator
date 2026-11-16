# M4.1：订阅与检查任务基础

日期：2026-11-16。状态：**`accepted`**；[GLM独立测试](glm-test-report.md)及[GPT最终报告复核](codex-final-audit.md)通过，证据修正和范围限制以复核为准。开发：GPT（Codex）及同模型High子代理；独立测试：GLM。原[开发自检](self-check.md)、[交接单](handoff.md)按当时事实保留。上级范围见[M4 Spec](../m4/spec.md)，用户原话“可以的，开发吧”及固定原型见[批准记录](../../../design/direction-approved.md#m4来源订阅与持续取数流程2026-11-15)。原型批准与本步业务验收分别记录。

工作区`E:/Codex存储/KEICurator`，分支`codex/m3-processing`，本地HEAD基线`9a3dd7f9f08a322c6bd2f081483fe492d214b70d`。开工前未提交基线保存在`E:/Codex存储/KEICurator-audits/M4.1/baseline-01`，manifest SHA-256 `e9395d95f665b981b08b05e09a1315d539c4cbbd3ad69b1d6b774cd10d06bd9b`；该基线不是本步完成后的待测候选。既有M3未提交产物保留，实验demo工作树不进入、不修改、不合并。

## 用户价值与范围

已准入来源能绑定目标资产，持久记录订阅和检查计划；每次检查的尝试、上游观察、固定待获取任务与检查点可以追溯。重复请求不生成重复任务，失败和进程中断后保留历史、显式恢复，成功检查才推进检查点。

本步沿用FastAPI、SQLAlchemy、Alembic、PostgreSQL及既有来源准入判定，不引入新依赖。先复用本轮[成熟开源与固定源码调研](../../../research/m4-continuous-acquisition-2026-11-15.md)：Dagster负责后续周期调度，官方HTTP/Hugging Face/Roboflow适配器负责后续来源接入；本步只建立KEI业务持久化契约。Star、维护和许可按调研原始日期理解，不由本步文档冒称重新核查。

本步真实能力是数据库持久化、HTTP排队与查询、独立CLI执行/恢复。内部可信确定性checker仅用于服务契约测试；默认CLI尚未接通外部连接器，明确失败`connector_unavailable`。`discovered`任务表示已发现固定目标，不能解释成已排队下载、已获取、已加工或可交付。

本步不连接真实来源、不下载文件、不写CAS、不创建原件/资产版本/发布事件，不接Dagster、不自建调度器、不自动发布、不改生产前端。OpenAPI与生成类型按真实API同步，生产工作台在M4.4接入。所有新增产物、日志、测试与运行数据保存E盘。

## 订阅与结果契约

写入及内部结果模型拒绝未知字段，内部结果重新验证实例；名称、目标及版本标识去除首尾空白后检查长度与路径。内部opaque checkpoint按原字节字符串保留首尾空白，仍拒绝控制符并限制长度，不把它当名称清洗。目标使用可判别结构，不能把任意URL或响应下载地址存成目标。

| 对象 | 本步契约 |
|---|---|
| 订阅 | 名称1～200字符，绑定`source_id`与同来源`asset_id`；目标、绑定和计划创建后固定，本步更新仅允许`enabled`。 |
| 官方目标 | `kind=official_http`；`resource`为1～500字符来源内相对路径。 |
| HF目标 | `kind=huggingface`；`repo_id`为两个安全段`owner/repo`，长度1～200；`path`为1～500字符相对路径；`revision`长度1～200，默认`main`。订阅可跟踪分支，发现结果必须保存已解析的固定revision；本步不实际调用HF解析。 |
| Roboflow目标 | `kind=roboflow`；`workspace`、`project`为1～100字符安全slug；`format`为`coco`或`yolov5`，默认`coco`。具体固定版本来自可信检查结果，重试不切到新版本。 |
| 路径与标识 | 当前限定安全ASCII，拒绝URL、反斜杠、空段、点段、控制符及不适用的query/fragment；结果revision和representation只用安全标识，不能携带下载链接或任意metadata。非ASCII真实资源需求在适配器阶段明确扩展。 |
| 计划 | `manual`或`daily`，时区仅`Asia/Shanghai`；`daily`只记录原型每日09:00计划，本步没有到期触发。暂停只停止未来计划，仍可手动排队。 |
| 可读订阅状态 | 返回`enabled`、`source_allowed`、`checkpoint_revision`、`last_checked_at`和`connector_status=not_connected`；内部opaque checkpoint不经HTTP读写。 |
| 检查结果 | 最多100条版本；每条固定`revision`（1～200字符）、`representation`（1～80，默认`original`）及可缺失的带时区`upstream_updated_at`。同结果内`(revision, representation)`不重复；checkpoint可空，非空长度1～2000。 |
| 时间 | 系统检查/观察/创建时间使用实际UTC时间；上游缺更新时间时保留空值，不能用本次检查时间补造。 |

来源必须存在、许可非空且已批准；资产必须存在并属于该来源。复用`Catalog._source_allowed`判定，在创建订阅、排队、运行和提交检查结果时各自重验。暂停操作在许可撤销后仍可执行，重试必须重新通过许可判定；读取历史不改写原记录。沿用既有本机访问/权限边界，不增加网络多用户认证或凭据管理；不通过HTTP接收checker结果，也不开放执行与恢复接口。

## 持久化、幂等与原子提交

新增迁移`0004_subscriptions`，从`0003_releases`升级，追加5张表；降级按外键逆序移除本步表，不改变旧表。

| 表 | 持久事实与唯一约束 |
|---|---|
| `subscriptions` | 来源/资产、结构化目标及摘要、计划、启用状态、创建请求摘要、内部checkpoint、checkpoint revision和最后成功检查时间；唯一`(source_id, idempotency_key)`及`(asset_id, target_sha256)`。 |
| `subscription_checks` | 订阅、幂等键、排队时固定的`checkpoint_before`和`checkpoint_revision`、结果`changed/unchanged`；唯一`(subscription_id, idempotency_key)`。 |
| `subscription_check_attempts` | 同检查的编号、`queued/running/succeeded/failed/interrupted`、创建/开始/结束时间及脱敏错误；唯一`(check_id, number)`。检查读状态以最新尝试为准。 |
| `acquisition_tasks` | 订阅目标副本、固定revision/representation、首次观察到的上游更新时间和创建时间；唯一`(subscription_id, revision, representation)`；状态仅允许`discovered`。 |
| `upstream_observations` | 每次成功检查观察到的固定revision/representation、当次上游时间、关联待获取任务及实际观察时间；唯一`(check_id, revision, representation)`。 |

创建订阅在来源行锁下序列化：先按幂等键判断相同请求返回原订阅，异请求409；不同键提交相同资产与目标仍409。幂等键沿用ASCII `[A-Za-z0-9._:-]{1,128}`，不能通过清库或吞重复错误代替数据库约束。

检查排队在订阅行锁下序列化：同键返回原检查且不重新绑定checkpoint；不同键在存在queued/running检查时409，否则固定当前checkpoint及revision并建立第一条queued尝试。每个订阅只允许一个活动检查。

执行使用每订阅独立PostgreSQL session advisory lock，沿用既有加工服务的独立物理连接/NullPool模式，使用独立锁namespace与稳定signed64键。取得锁后先持久化queued→running，离开事务再调用checker；活执行者持锁期间并发execute/recover返回409，不靠超时猜测进程死亡。

成功结果经重新验证及来源/检查点重验后，在同一事务中写当次观察、只新增未见固定任务、checkpoint与revision递增、`last_checked_at`和成功尝试；新增任务为0则`unchanged`。同一固定任务可在后续检查中复用，但每次观察分别保存，不覆盖旧任务的目标与时间。成功execute重复调用直接返回原结果，不重复调用checker或写数据。

许可在检查期间被撤销、检查点revision已变化、结果非法或checker失败时，本轮失败，观察/任务/checkpoint不得部分提交。已开始的尝试保留错误与时间。已知错误使用固定脱敏说明；未知异常仅保存`checker_failed`固定说明，不泄漏原异常、路径、凭据或响应内容。

## 入口与恢复

所有HTTP入口前缀为`/api/v1`。列表`limit`为1～100、默认50，`offset`非负。

| 入口 | 行为 |
|---|---|
| `POST /subscriptions` | `SubscriptionCreate`与`Idempotency-Key`创建持久订阅，返回201。 |
| `GET /subscriptions` | 分页读取订阅。 |
| `GET/PATCH /subscriptions/{id}` | 读取详情；PATCH仅更新`enabled`。 |
| `POST /subscriptions/{id}/checks` | `Idempotency-Key`排队检查，返回201；请求不接收观察、checkpoint或checker结果。 |
| `GET /subscriptions/{id}/checks` | 分页检查历史。 |
| `GET /subscriptions/{id}/acquisition-tasks` | 分页固定待获取任务。 |
| `GET /subscription-checks/{id}` | 检查、全部尝试与当次观察。 |
| `POST /subscription-checks/{id}/retry` | 失败/中断后新增queued尝试，返回检查；已queued幂等返回。 |
| `python -m kei.acquisition.worker run CHECK_ID` | 独立进程执行一次指定检查；默认connector未接通，以`connector_unavailable`失败。 |
| `python -m kei.acquisition.worker recover CHECK_ID` | 取得同订阅执行锁后，把遗留running记为interrupted；恢复不访问网络。 |

retry仅适用failed/interrupted；running/succeeded返回409，queued原样返回。重试沿用原检查固定目标与checkpoint，不切到latest；若订阅checkpoint revision已被后续成功检查推进，旧检查retry返回409，防止游标倒退。recover只有确认无活动执行者并取得同一锁后才可记录中断，保留旧尝试历史；不引入lease TTL、注册表、通用插件或任务框架。

## 完成条件与测试矩阵

下表是开发自检及GLM必须实际覆盖的验收条件，**当前均未在本Spec中声明通过**。测试数和结果由实际执行记录决定；未执行写`not run`，只有已验证的环境阻塞才写`blocked`。

| 验收面 | 必须实际覆盖与证据 |
|---|---|
| 参数与权限边界 | 来源缺失/未批准/无许可、资产缺失/跨来源拒绝；URL、未知字段、非法路径/版本标识、无效幂等键、分页边界拒绝；HTTP不能注入checker结果，checkpoint不出现在读模型。 |
| 订阅幂等与状态 | 同键同请求返回同订阅；同键异请求409；不同键相同资产/目标409；列表分页；暂停/恢复持久化，暂停后允许手动排队，许可撤销后仍可暂停。 |
| 检查排队与并发 | 同键复用原检查与原checkpoint；不同键单活跃限制；并发建订阅/排队的唯一约束和行锁有效；成功execute重复调用不再执行checker。 |
| 真实PG纵向链路 | 排队→执行可信确定性checker→检查、尝试、观察、固定任务与checkpoint原子提交；0新任务为unchanged；新revision或representation产生新任务，同目标保留逐次观察；上游时间不替代实际检查时间。 |
| 错误与回滚 | `connector_unavailable`、已知上游错误、未知异常固定脱敏；超量/重复版本、naive时间或非法内部模型拒绝；checker回调中撤销许可后整轮失败；失败不留下部分观察、任务或checkpoint推进。 |
| 重试与检查点 | failed/interrupted保留历史并新增queued尝试；queued重试幂等；running/succeeded拒绝；后续成功推进检查点后旧失败检查retry409。 |
| 活执行者保护 | 并发execute/recover不能抢走同订阅活执行锁；检查锁与既有加工锁namespace隔离，结束或连接断开释放。 |
| 真实进程中断恢复 | 子进程实际取得执行权并持久化running后退出，证明遗留记录；新服务/进程读取同一数据，recover→interrupted→retry→成功；保留全部尝试，原checkpoint在成功前不推进。内部测试checker不算外部来源接通。 |
| 无副作用边界 | 全过程旧原件、资产版本、发布表没有本步新增写入；生产前端无本步功能改动；默认CLI失败不能显示成功联网检查。 |
| 迁移与回归 | 独立测试库实际升级/降级/重升与ORM一致；必要后端全部回归、Ruff/format/mypy；OpenAPI快照和生成类型一致；受影响前端单元、类型及构建检查。 |

数据库测试仅使用`55433`独立测试实例中的测试库，不碰`55432`业务库。所有产物及缓存使用E盘路径。无新增生产页面，本步浏览器新增流程不适用；原型的13组点击与桌面/390px自检只证明合成示例可操作，不可填入本步真实业务通过项。

开发完成后记录实际自检结果、命令、工作区与含未跟踪文件的待测范围/哈希；另行固定候选，将[当前状态](../../../collaboration/current-state.md)设为`awaiting_glm`，**保留未提交代码并停止进入M4.2**。GLM按固定对象实际测试后，GPT核对报告和必要原始证据；通过后才能开始下一步。小阶段不重复冒称大阶段全量/双轴验收，M4最终仍执行其独立门禁；提交、推送、合并和部署分别按用户授权。
