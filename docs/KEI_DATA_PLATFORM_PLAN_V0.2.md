# KEI 数据与知识中台：范围补充、开源调研与快速落地建议

> 历史调研：用户已改为质量优先。当前设计以 docs/architecture/KEI_PLATFORM_DESIGN.md 为准；本文件保留第一轮来源调查，其 RAGFlow 优先级和工期估算不再作为当前决策。

日期：2026-11-08（北京时间）  
状态：技术预选与实施规划，尚未部署或通过实际数据验收。  
依据：原始架构草案及用户本轮澄清。首批行业后定，先建设通用底座，优先复用成熟项目的数据获取方式。

## 1. 本轮修正后的目标

建设一个持续积累、更新、治理和交付多行业数据与知识资产的中台。KEI Curator 是其中的数据运营与智能决策层；向其他项目的 Agent 提供数据只是其中一种使用方式。

平台还应直接服务人工研究、资料浏览、结构化分析、知识检索，以及经授权的数据集导出。它需要能回答：有什么数据、来自哪里、覆盖什么、更新到何时、质量如何、哪个版本可用、哪些项目有权访问、失败后如何恢复。

原文的 Evidence、PIT、Agent/Engine 分工和领域隔离继续保留。建设节奏调整为先完成可持续运行的数据与知识链路，随后接业务 Agent；不以同步建成整个 Verifier 平台作为数据中台首版的前置条件。

事实与建议的界限：下文附官方链接的产品能力是本轮调研结果；组件组合、阶段、验收和行业扩展方式是设计建议。尚未实测的连接器、吞吐、解析准确率和资源消耗不作保证。

## 2. 需要补全的体系

| 体系 | 必须解决的问题 | 首版边界 |
|---|---|---|
| 来源管理与准入 | 来源机构、权威性、范围、授权、成本、访问方式、责任人 | 统一来源登记；候选与启用来源分开 |
| 持续采集 | 全量、增量、周期刷新、限流、重试、补采、断点恢复 | 批量更新优先；按来源配置策略 |
| 原始资料保存 | 原文、API 响应、原始文件、哈希及获取上下文 | 许可允许范围内保存不可变原始版本 |
| 结构化数据 | 字段、单位、期间、地域、实体及修订记录 | 保留可计算的数据表；不全部转成文本块 |
| 知识加工 | 解析、清洗、分块、索引、引用、主题组织 | 复用一个成熟知识平台，避免重写 |
| 数据质量 | 空值、重复、格式、时效、异常、冲突、模式变化 | 基础规则与异常隔离从第一版就有 |
| 资产目录与版本 | 来源、数据集、文档、知识库、版本、血缘 | 最小登记与快照清单；完整治理平台按需接入 |
| 数据服务 | 检索、结构化查询、下载/导出、Evidence、访问控制 | API 和现成界面先用；MCP 按接入需要增加 |
| 运行运营 | 失败、停更、积压、过期、成本、备份和恢复 | 更新状态、日志、基础告警和预算上限 |
| Curator | 发现来源、判断缺口、选择加工策略、调查异常 | 先做一个 Agent，稳定任务交给数据管线 |

三类资产分别管理：文档知识用于带证据的检索，结构化指标用于计算，版本化数据包用于可复现研究与后续评测/训练候选。知识库、数据仓和数据集快照相互关联，但不是同一种东西。

## 3. 开源候选的规模与维护状态

以下数字由 GitHub REST API 在本次调研中读取，均未归档。最近推送是仓库活动指标；结合正式发布和具体修复判断维护情况，不能据此保证每个接口都可用。原始快照保存在同目录 research 文件夹。

| 项目 | Star | 最近推送（UTC 日期） | 主要用途 | 初步判断 |
|---|---:|---|---|---|
| [RAGFlow](https://github.com/infiniflow/ragflow) | 93,746 | 11-06 | 文档解析、知识资产、检索、来源同步 | 文档知识底座优先验证 |
| [Onyx](https://github.com/onyx-dot-app/onyx) | 33,280 | 11-08 | 企业多来源知识搜索 | 内部 SaaS/协作文档较多时优先比较 |
| [Dify](https://github.com/langgenius/dify) | 160,647 | 11-08 | AI 应用及流程编排、知识消费 | 可选应用层，不作为唯一数据底座 |
| [Dagster](https://github.com/dagster-io/dagster) | 16,377 | 11-07 | 数据资产调度、依赖、回填、检查 | 统一外部任务运营优先候选 |
| [dlt](https://github.com/dlt-hub/dlt) | 6,064 | 11-06 | API/数据库采集、增量与入库 | 按需使用的轻量采集库 |
| [Airbyte](https://github.com/airbytehq/airbyte) | 22,334 | 11-07 | 连接器与同步平台 | 当现成连接器显著省事时引入 |
| [Prefect](https://github.com/PrefectHQ/prefect) | 24,133 | 11-08 | Python 工作流调度 | Dagster 的替代候选，不同时装两套 |
| [OpenMetadata](https://github.com/open-metadata/OpenMetadata) | 15,714 | 11-08 | 目录、血缘、质量及治理 | 首期若需要完整治理界面则短测 |
| [DataHub](https://github.com/datahub-project/datahub) | 12,964 | 11-08 | 元数据与上下文治理 | 治理候选，不能代替数据仓与采集 |
| [Docling](https://github.com/docling-project/docling) | 70,276 | 11-08 | 文档解析 | 默认解析器不满足样本时再增加 |
| [Crawl4AI](https://github.com/unclecode/crawl4ai) | 87,072 | 11-04 | 网页采集与提取 | 标准 API/RSS/Sitemap 不够用时补充 |

本轮正式版本检查：RAGFlow v1.0.0 于 11 月 6 日发布；Onyx v5.1.0 于 11 月 6 日发布；Dify 1.19.0 于 11 月 4 日发布；Dagster 1.13.29 于 11 月 5 日发布；dlt 1.32.0 于 10 月 29 日发布。Airbyte 仓库最近仍有实际代码提交，但其 GitHub latest release 指向 2025 年的 v2.0.0，不能只看 latest 字段就判定弃用或决定安装版本；实施前另核对平台与连接器的实际发行渠道。

## 4. 可直接复用的数据获取渠道

平台连接器通常需要用户自己的账号、密钥或授权。它们不是一份开箱即用、全行业覆盖且无需审核的免费数据库。应把渠道接成可订阅的来源目录，按任务启用，不一开始下载全部内容。

| 渠道 | 本次规模与活动 | 可以复用什么 | 关键边界 |
|---|---|---|---|
| [OpenBB](https://github.com/openbq-org/OpenBB) | 75,222 Star；11-07 推送 | 多 provider 接口和数据模型；FRED、OECD、EIA、BLS、IMF 等 | 偏金融经济，也涉及能源、劳动等跨行业指标；部分源需密钥和单独授权 |
| [AKShare](https://github.com/akfamily/akshare) | 23,257 Star；11-06 推送 | 中文财经、宏观等现成获取接口与来源说明 | 官方定位学术研究；站点变动会导致接口失效；不是所有行业的通用源 |
| [Hugging Face Datasets](https://github.com/huggingface/datasets) | 22,117 Star；11-06 推送 | 多领域现成数据集加载、流式读取、固定 revision | 逐数据集检查来源、许可、时效、用途与质量；不会自动变成实时知识 |
| [CKAN](https://github.com/ckan/ckan) 生态 | 5,152 Star；11-06 推送 | 通过通用 API 搜索公共数据门户的数据集与资源 | 初期只接远端门户 API，不必部署另一套 CKAN；门户元数据更新不等于底层文件已更新 |

OpenBB 原仓库地址 OpenBB-finance/OpenBB 当前重定向至上表地址，已同时核对官方文档。其 provider 列表列出具体来源、扩展包及所需密钥，可作为首批跨行业结构化来源的候选目录。[Provider 列表](https://github.com/openbq-org/OpenBB/blob/develop/openbb_platform/README.md)

OpenBB V5 官方许可 FAQ 明确软件改为 Apache-2.0，旧 V4 仍为 AGPL；软件许可不覆盖 provider 返回的数据。应固定实际版本并检查来源条款，而不是沿用旧教程中的许可结论。[官方许可 FAQ](https://docs.openbb.co/odp/python/faqs/license)

AKShare 官方说明接口在用户本地从来源网站取数，并会持续修复网站改版导致的问题；官方同时给出学术研究用途与商业风险提示。它适合减少连接开发，不能代替来源级质量验证。[项目说明](https://github.com/akfamily/akshare/blob/main/docs/introduction.md)

Hugging Face 支持按分支、标签或 commit 指定 revision；可由外部管线定期检查更新、审核后发布新版本。每个数据集的 card 可描述许可、内容与偏差。[加载与 revision](https://huggingface.co/docs/datasets/loading)、[Dataset Cards](https://huggingface.co/docs/hub/datasets-cards)

CKAN 的 API 支持搜索数据集、读取资源及查询近期变化；需要针对实际门户验证稳定接口、分页和下载链接。首版复用获取协议即可。[官方 API](https://docs.ckan.org/en/latest/api/)

来源质量建议分开记录机构可信度、获取稳定性、内容质量和时效状态。优先官方一手来源；聚合源用于补充和交叉验证；社区数据集先进入候选区。高 Star、Verified Connector、字段完整，都不自动等于事实正确。

## 5. 这些项目怎样持续更新

### RAGFlow：可复用的知识同步

官方 1.0 文档区分首轮导入、后续刷新和删除清理：refresh 处理新增/修改，启用删除同步后用 prune 清理；同步日志记录任务结果。采集之后仍须解析并完成索引，内容才可检索。[同步概述](https://ragflow.io/docs/v1.0.0/add_data_source/overview_and_page_management)、[同步到知识库](https://ragflow.io/docs/v1.0.0/add_data_source/add_to_knowledge_base_and_sync)

连接器行为必须逐源核实。例如 Sitemap 后续增量依赖 lastmod；缺失 lastmod 时需要全量同步。数据库转知识文档的增量需要稳定 ID 与时间字段，它不能替代可计算的结构化仓库。页面从 sitemap 消失也不充分证明源文档真实删除。[来源配置](https://ragflow.io/docs/v1.0.0/add_data_source/data_source_configuration)

RAGFlow 可承担原生解析、分块、检索及引用，不必第一天再装 Docling、向量数据库和另一套 RAG UI。实际依赖以固定版本的 Compose 为准；不能强行改成草案里原先猜想的 PostgreSQL/pgvector 组合。

### dlt + Dagster：可复用的数据生产管线

dlt 提供增量状态、游标、回看窗口，以及 append/replace/merge 等写入方式；更新策略需按目标存储确认。upsert 不会自动删除本轮未返回的记录，普通游标也无法保证发现所有历史修订。[增量加载](https://dlthub.com/docs/general-usage/incremental-loading)、[Merge](https://dlthub.com/docs/general-usage/merge-loading)

Dagster 负责计划运行、依赖、分区补采、重试和资产检查；它不提供行业数据，也不自动知道所有来源的业务更新日历。[调度](https://dagster.io/docs/guides/automate/schedules)、[回填](https://dagster.io/docs/guides/build/partitions-and-backfills/backfilling-data)、[质量检查](https://dagster.io/docs/guides/test/asset-checks)

每条来源指定一个调度责任方：原生连接器已自行可靠运行的，Dagster 只观测或负责外围流程；由 Dagster 触发的连接关闭其重复周期调度。避免两个系统同时调度同一份数据。

### Onyx、Dify 与 Airbyte 的位置

Onyx 有 refresh、prune、重新索引机制，适合内部 SaaS/协作资料搜索；源系统权限同步涉及商业版本，不能默认社区部署继承所有源权限。[连接器说明](https://docs.onyx.app/admins/connectors/overview)

Dify 有工作流、知识流水线和定时触发能力，不能说它无法更新数据；完整增量、删除和源权限传播仍需逐连接器核查。本项目更适合把它作为可选应用层或消费外部知识的入口。[定时触发](https://docs.dify.ai/en/self-host/use-dify/nodes/trigger/schedule-trigger)、[外部知识库](https://docs.dify.ai/en/self-host/use-dify/knowledge/connect-external-knowledge-base)

Airbyte 在现成连接器匹配时可省大量同步开发，但连接器支持等级、数据源授权和平台运维成本各异。官方连接器、Enterprise 和社区连接器不是同等保障。[连接器支持等级](https://docs.airbyte.com/integrations/connector-support-levels)

## 6. 我建议的快速组合

首选验证路线：RAGFlow 文档知识底座 + Dagster 外部任务运营 + 现成数据接口/来源插件 + 最小结构化数据与版本目录。

```mermaid
flowchart TD
    A[来源目录：官方 API / 公共门户 / 现成数据接口 / 文档]
    B[持续任务：同步、补采、校验、发布]
    C[原始版本与获取记录]
    D[结构化数据与修订记录]
    E[RAGFlow 文档知识与引用]
    F[资产目录、质量状态、版本清单]
    G[人工查询 / 分析 / 外部 Agent / 数据集导出]
    H[Curator：发现来源、覆盖分析、异常调查]
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F --> G
    H --> B
    F --> H
```

默认优先复用现成界面和 API，围绕它们写薄适配层。RAGFlow 自己的原生依赖保留；结构化数据和 KEI 目录的关系库在部署资源确认后选定，不擅自把所有系统迁移进同一数据库。多个系统的元数据主责要明确，避免维护三套互相不一致的来源状态。

RAGFlow 成熟度与版本风险应同时看：v1.0.0 已正式发布，但距离本次调研仅两天，发生较大架构演进。优先用固定 tag 验证，必要时比较仍受维护的前一稳定分支；不假设新版本已在我们的环境中可靠。[发布记录](https://github.com/infiniflow/ragflow/releases/tag/v1.0.0)

官方 README 给出 RAGFlow 起步建议为 4 CPU、16 GB RAM、50 GB 可用磁盘；这是单组件起点，不能当作整个中台加本地模型的容量承诺。部署位置、机器资源和模型调用方式尚未明确，所以本轮不安装、不改变系统配置。[部署说明](https://github.com/infiniflow/ragflow#-local-deployment)

替代条件：若实际来源主要是内部 SaaS 且更重视跨源搜索，就把 Onyx 作为知识底座对比；若结构化数据占绝大多数，先把管线与数据仓跑稳，知识库作为侧路；若首版就有多人治理需求，可直接短测 OpenMetadata，省去重写目录门户。

首期不同时堆入 RAGFlow、Onyx、Dify、Airbyte、DataHub、OpenMetadata，也不急于 Kubernetes、Kafka、复杂图谱或全行业统一本体。dlt 是库，只有它能减少代码时才引入；Docling/Crawl4AI 只在内置能力不满足样例时补充。

## 7. 必须由 KEI 补齐的持续更新规则

1. 每个来源约定更新频率、业务截止时间、游标/主键、回看窗口、重试、限流、成本及删除策略。更新周期跟随来源，不把所有数据都设成每日抓取。
2. 每次拉取保留原始版本、获取参数与哈希；内容未变化时避免无意义重解析和重算 embedding。
3. 新内容经过标准化和基础检查，再以新版本发布。失败进入隔离区，保留上一可用发布版本，并显式标记过期程度。
4. 分别记录来源公开/修订时间、事实有效期间、系统观察/采集时间、平台可查询时间。回填历史不冒充历史时点本系统已经知道。
5. 成功任务不能只看退出状态：还要发现空数据、字段突然消失、更新数量异常、长期无变化、索引未完成和来源停更。
6. 稳定游标在对应原始批次可靠保存后推进；下游失败可从原始层重放。发布/索引失败不能造成不知情的漏数或半成品版本。
7. 删除和撤回要传播到检索、缓存和导出权限；区分真实删除、临时失败和来源列表不完整。历史原文是否可继续保存受权限、授权与删除要求约束。
8. 模型、解析器、分块和标准化规则的版本进入快照记录。更换它们时重建受影响产物，不能用旧知识索引伪装新版本。
9. 备份元数据与原始资料，并实际验证一次恢复。仅能打开首页，不等于平台能长期运营。
10. 行业标签不等于权限隔离；消费方的项目范围由服务端校验。外部网页和文档当作数据，不执行其中的指令，也不让来源内容获得凭据或改变任务权限。RAGFlow 的团队分享权限不能直接等同于源系统逐文档权限继承。[团队权限说明](https://ragflow.io/docs/v1.0.0/guides/team/resource_sharing/resource_sharing_and_permissions)

质量依据应可解释：来源级别、完整性、格式、时效和冲突分别显示，不用单个 LLM 分数包装“高质量认证”。生成摘要、Wiki 和抽取知识是派生产物，保留证据及未核实状态。

## 8. 行业如何逐步增加

每个行业以一份来源与规则组合接入：范围/分类、来源列表、实体与指标映射、更新日历、许可、质量规则、知识组织模板和验收样例。共用同一采集、版本、质量、发布与检索能力。

首版先做三个通用接入样例：官方 API 的结构化表、RSS/Sitemap/公开文档、固定 revision 的公开数据集。它们是底座能力验证样例，不代表预先锁定金融或任何一个行业。

先收录较宽的候选来源目录，只为已订阅且完成准入的来源开启周期任务。之后按实际任务逐步增加行业覆盖，避免全网无差别抓取造成存储、embedding、清洗与维护成本失控。

## 9. Curator 的职责扩展

Curator 应能发现并推荐新来源，识别主题覆盖缺口，安排补采，选择解析策略，调查源失效/异常数据，解释冲突，提出质量与更新策略调整，并输出带证据的数据资产说明。

固定时间触发、下载、游标、去重、结构验证和发布事务由确定性管线执行。新来源先形成可核查候选，确认访问与使用边界后纳入稳定计划；避免 Agent 每天即兴重找同一来源。是否拆多个子 Agent，留到单 Agent 的真实瓶颈出现后再定。

## 10. 治理平台和许可的实际边界

DataHub/OpenMetadata 主要解决目录和治理，不是下载所有行业数据的产品。OpenMetadata 已提供原生表/列质量测试、质量流程及告警；DataHub 的 Core/Cloud 表明确区分基础目录与商业自动监控/AI 流程，选型不能把商业能力算进免费版。[OpenMetadata 质量](https://docs.open-metadata.org/v2.0.x/how-to-guides/data-quality-observability/quality)、[DataHub 版本对照](https://docs.datahub.com/docs/managed-datahub/managed-datahub-overview)

元数据版本只能恢复描述、schema、owner 等信息，不自动恢复昨天实际的 PDF、CSV、数据库记录或向量索引。实际快照需保存对象/分区清单、内容哈希、处理版本和索引映射。[OpenMetadata 版本语义](https://docs.open-metadata.org/v2.0.x/connectors/ingestion/versioning)

已核实的许可注意点：RAGFlow、Dagster、dlt 为 Apache-2.0；Onyx 非 ee 部分为 MIT、ee 部分为企业许可；Dify 为带多租户/前端品牌附加条件的修改版 Apache；Airbyte 主仓默认 ELv2，不应笼统称宽松开源。以实际所用版本与文件许可为准。[Onyx LICENSE](https://github.com/onyx-dot-app/onyx/blob/main/LICENSE)、[Dify LICENSE](https://github.com/langgenius/dify/blob/main/LICENSE)、[Airbyte LICENSE](https://github.com/airbytehq/airbyte/blob/master/LICENSE)

dlt OSS 不包含商业 dltHub 的所有托管能力，Dagster OSS 也不包含全部 Dagster+ 健康看板和通知能力。[dlt 边界](https://dlthub.com/docs/hub/getting-started/oss-and-dlthub)、[Dagster 健康状态](https://dagster.io/docs/guides/observe/asset-health-status)

lakeFS 新版在 v1.87.0 起变更为 BUSL-1.1，首期不作为必装开源底座；先用不可变原始对象和快照清单满足最低版本需要。[许可变更记录](https://github.com/treeverse/lakeFS/releases)

## 11. 快速落地的阶段与验收

以下是工程估算，不是已验证工期：在单环境、少量来源、采用批量更新、网络与模型 API 已具备的条件下，争取 3–5 个工作日形成技术样机，2–3 周形成可日常维护的首版。全行业数据覆盖、全面源权限继承、复杂 PDF 高准确率和生产级高可用不包括在该窗口。

| 阶段 | 交付 | 验收 |
|---|---|---|
| 底座验证 | 固定版本知识平台、任务系统、原始保存、三个通用来源样例 | 能查文档证据、计算结构化数据、定位版本与来源 |
| 可运营首版 | 周期增量、质量隔离、回填、修订/删除、基础目录、成本与恢复 | 改源能更新；断网能恢复；重跑不重复；坏数据不覆盖上一版本；原始数据能重建产物 |
| 行业扩充 | 复用来源目录与模板逐步扩行业；Curator 发现和调查 | 新行业通过增加来源/规则接入，无需复制中台主逻辑 |

对同一组样例实际执行新增、修改、删除、迟到数据、空响应、解析失败、重试和重建；观察到真实结果才确认组件组合。试验只选少量授权或公开样例，避免一开始批量抓取。

## 12. 当前结论与尚未解决的信息

建议优先验证组合底座，复用 RAGFlow 的文档知识能力、Dagster 的数据运营能力，以及 OpenBB/公共门户/现成数据接口的获取方式。把需要自己维护的代码压缩到来源配置、领域标准化、质量规则、版本关联、API 适配和 Curator 策略。

行业可后定；部署地点与资源、首版访问人数、数据规模/更新量和可接受成本仍待补充。它们影响具体部署方式和容量，不妨碍先完成通用设计与候选比较。本轮没有安装、拉取完整项目、下载数据集或修改原始草案。
