# M4 持续取数：来源、固定版本与恢复边界核查

2026-11-15，北京时间。GPT 研究子代理，执行项目 `research` 技能。只读核查官方仓库、固定源码、官方文档及当前本机结构；本文件是设计输入，不代表连接器、Dagster 部署或 M4 业务测试通过。仅写此文件，索引与 Spec 由主任务维护。

已读 [协作入口](../collaboration/README.md)、[当前状态](../collaboration/current-state.md)、[角色约定](../collaboration/roles-and-workflow.md)、[七阶段路线](../development/roadmap.md)、[平台设计](../architecture/platform-design.md)、[架构边界决策](../decisions/0001-harness-and-platform-boundaries.md)及[原型先行流程](../design/prototype-first-workflow.md)。核查时主工作区为 `E:/Codex存储/KEICurator`、`codex/m3-processing`，HEAD `9a3dd7f9f08a322c6bd2f081483fe492d214b70d`；研究不认领 M3 收口或提交决定，不接触 demo 工作树。

## 结论与需要纠正的前提

建议 M4 继续沿用已定的 **KEI 业务服务 + Dagster 周期生产 + 官方 HTTP/Hugging Face/Roboflow 适配器**。先把订阅、检查记录、发现版本和重试恢复契约做小，随后接一个官方来源和 Dagster，再逐个接 HF 与 Roboflow。不为第一步安装整个调度栈，也不自建替代 Dagster 的 cron/调度平台；M4 完成条件仍必须包含真实周期调度。这是适配建议，不改变[路线图的 M4 范围](../development/roadmap.md)。

以下推导不成立：

- 安装 SDK ≠ 自动持续采集；缓存命中 ≠ 已在线确认上游未变；一次 200 下载 ≠ 文件完整或质量通过。[HF 下载](https://huggingface.co/docs/huggingface_hub/guides/download)、[Dagster sensor](https://dagster.io/docs/guides/automate/sensors)
- Dagster `run_key` 对一个 sensor 去重运行，不提供 KEI 数据库、文件及发布之间的恰好一次事务。[官方去重语义](https://dagster.io/docs/guides/automate/sensors#preventing-duplicate-runs)
- 只记最大时间/最新版本会漏掉历史改值与中间版本；发现游标、内容已保存和合格版本发布是不同进度。这是依据[现行平台质量基线](../architecture/platform-design.md)提出的实现约束。
- 公开可见、拥有 API key、SDK 为 Apache-2.0，均不能推导底层数据允许商用或再分发。HF 要逐库看许可；Roboflow 明确无许可意味着作者保留全部权利。[HF 许可](https://huggingface.co/docs/hub/repositories-licenses)、[Universe 许可](https://docs.roboflow.com/datasets/universe/universe/find-a-dataset-on-universe)

## 先查成熟开源方案及固定源码

本轮先用现有 GitHub 插件核查来源。下表 Star、`pushed_at`、未归档状态来自主任务同日先行读取的 GitHub 仓库元数据；子任务通过插件取得并读取下列固定提交。`pushed_at` 是仓库推送时间，不冒称最新稳定发布或每次核心代码提交时间；提交搜索结果用作可追溯源码固定点，不宣称均为当时默认分支 HEAD。

| 方案 | 2026-11-15 仓库状态 | 本轮源码固定点与取舍 |
|---|---|---|
| [Dagster](https://github.com/dagster-io/dagster) | 16,425 Star，未归档；`pushed_at=2026-11-13T20:25:55Z` | [`b0099d257d666c1c95e8079254060d2ab2caa6f3`](https://github.com/dagster-io/dagster/commit/b0099d257d666c1c95e8079254060d2ab2caa6f3)，读取[包定义](https://github.com/dagster-io/dagster/blob/b0099d257d666c1c95e8079254060d2ab2caa6f3/python_modules/dagster/pyproject.toml)与[安装文档](https://github.com/dagster-io/dagster/blob/b0099d257d666c1c95e8079254060d2ab2caa6f3/docs/docs/getting-started/installation.md)；成熟活跃，沿用既有调度选择。 |
| [huggingface_hub](https://github.com/huggingface/huggingface_hub) | 4,054 Star，未归档；`pushed_at=2026-11-13T16:24:22Z` | [`2c61ae8c11eedb1b79e262dd9eb5e68962cac063`](https://github.com/huggingface/huggingface_hub/commit/2c61ae8c11eedb1b79e262dd9eb5e68962cac063)，读取[snapshot_download](https://github.com/huggingface/huggingface_hub/blob/2c61ae8c11eedb1b79e262dd9eb5e68962cac063/src/huggingface_hub/_snapshot_download.py)与[依赖](https://github.com/huggingface/huggingface_hub/blob/2c61ae8c11eedb1b79e262dd9eb5e68962cac063/setup.py)；复用官方固定 revision 与缓存传输。 |
| [roboflow-python](https://github.com/roboflow/roboflow-python) | 642 Star，未归档；`pushed_at=2026-11-13T21:30:15Z` | [`c137dc880ca3920be3c6d16bbb335b8dd0ba1091`](https://github.com/roboflow/roboflow-python/commit/c137dc880ca3920be3c6d16bbb335b8dd0ba1091)，读取[项目枚举](https://github.com/roboflow/roboflow-python/blob/c137dc880ca3920be3c6d16bbb335b8dd0ba1091/roboflow/core/project.py)和[下载/导出](https://github.com/roboflow/roboflow-python/blob/c137dc880ca3920be3c6d16bbb335b8dd0ba1091/roboflow/core/version.py)；热度低于前两者，选择理由是官方来源适配，不能包装成高 Star 通用底座。 |

仓库元数据一手入口：[Dagster API](https://api.github.com/repos/dagster-io/dagster)、[HF API](https://api.github.com/repos/huggingface/huggingface_hub)、[Roboflow API](https://api.github.com/repos/roboflow/roboflow-python)。三者软件许可均核到固定提交中的 Apache-2.0：[Dagster LICENSE](https://github.com/dagster-io/dagster/blob/b0099d257d666c1c95e8079254060d2ab2caa6f3/LICENSE)、[HF LICENSE](https://github.com/huggingface/huggingface_hub/blob/2c61ae8c11eedb1b79e262dd9eb5e68962cac063/LICENSE)、[Roboflow LICENSE](https://github.com/roboflow/roboflow-python/blob/c137dc880ca3920be3c6d16bbb335b8dd0ba1091/LICENSE)。固定的是调研对象，尚未冻结生产依赖，不直接安装开发分支。

本轮复用 [M3 底座核查](m3-processing-foundation-2026-11-11.md)、[XLSX 样本核查](xlsx-runtime-2026-11-13.md)及[标注样本核查](annotation-runtime-2026-11-13.md)；旧样本验证不当作 M4 持续获取已实现。本需求无需另起治理平台或更换框架，暂不重复扩展 Airflow/dlt/爬虫栈选型。

## 本机依赖与架构约束

实际读取 `backend/.venv/pyvenv.cfg` 为 CPython **3.12.10**；解释器来自现有 `C:/Program Files/Python312`，虚拟环境位于 E 盘。`backend/pyproject.toml` 要求 `>=3.12,<4.0`，当前依赖不含 Dagster、HF 或 Roboflow。这里只读取既有工具，没有在 C 盘安装或写入。已有来源、不可变原件版本、哈希及幂等唯一约束见 [database.py](../../backend/src/kei/adapters/database.py)，已有加工与发布入口见 [processing.py](../../backend/src/kei/modules/processing.py)和[releases.py](../../backend/src/kei/modules/releases.py)。

- 固定 Dagster 包声明 Python `>=3.11,<3.15`，包含 grpcio、SQLAlchemy 等依赖。当前 3.12 在声明范围内，但不能由此声称整套 Windows 调度、重启恢复及依赖交集实测通过。[固定包定义](https://github.com/dagster-io/dagster/blob/b0099d257d666c1c95e8079254060d2ab2caa6f3/python_modules/dagster/pyproject.toml)
- HF 固定源码声明 Python `>=3.10.0`，涉及 `httpx2`、Xet 等；Roboflow 声明 Python `>=3.10`，默认依赖带 numpy、matplotlib、opencv-python-headless 等，不能称为轻量零依赖下载器。[HF setup](https://github.com/huggingface/huggingface_hub/blob/2c61ae8c11eedb1b79e262dd9eb5e68962cac063/setup.py)、[Roboflow setup](https://github.com/roboflow/roboflow-python/blob/c137dc880ca3920be3c6d16bbb335b8dd0ba1091/setup.py)、[其 requirements](https://github.com/roboflow/roboflow-python/blob/c137dc880ca3920be3c6d16bbb335b8dd0ba1091/requirements.txt)
- 建议 Dagster 及来源获取依赖使用 E 盘独立运行环境，通过现有服务契约调用 KEI；不让来源 SDK 改写 M3 已冻结的解析环境，不让 Dagster 另建一套发布规则。这是基于上述依赖与[平台边界](../architecture/platform-design.md)的工程取舍。
- Dagster schedule、sensor、队列需要长驻 daemon；本机服务关闭期间不能承诺持续检查。实例存储、日志、`DAGSTER_HOME`、TEMP 与下载目录应显式指向 E 盘，重启恢复必须以持久实例实测。[daemon 运行要求](https://dagster.io/docs/deployment/execution/dagster-daemon)

## 最小订阅与增量提交契约（建议）

以下字段是实现建议，范围依据[平台设计](../architecture/platform-design.md)与[路线图 M4](../development/roadmap.md)，具体表结构和 API 由 Spec 裁定；不预造通用连接器插件框架。

| 记录 | 本阶段需要保留的最小事实 |
|---|---|
| 订阅 | 已准入 `source_id`、连接器类别、稳定上游标识、显式选择范围/导出格式、启停、周期/下次检查、时效目标、获取字节/请求/重试预算、凭据引用；凭据值不进业务记录。 |
| 检查与任务 | 检查起止、成功/无变化/发现变化/失败、错误类别、尝试及下次重试、关联任务；`last_checked_at`、最近在线成功检查、`last_changed_at` 与旧可用版陈旧状态分别表达。 |
| 上游版本 | 稳定源标识 + 上游版本/固定 revision + 导出/文件选择；发现记录与完成获取状态分开，记录许可证据及发现时元数据。 |
| 获取清单 | 请求上下文脱敏、上游版本、实际响应时间、完整文件清单/字节/hash、原始快照路径、关联 KEI 原件版本；未完成文件不能登记成完整可用批次。 |
| 检查点 | 仅在发现版本和待处理任务持久保存后前进发现游标；获取/加工/发布各有完成状态；新坏版本隔离并保留旧可用版。 |

建议使用稳定的业务去重键，例如 `subscription + upstream_identity + representation`，并将选择配置纳入表示标识；新建 attempt 不等于新建资产版本。发现记录与待处理任务应在同一 KEI 数据库事务保存，避免先推进游标再崩溃导致漏取。文件先写受限暂存区、完整校验后保存到既有内容存储，再事务登记版本；落盘后登记前崩溃应能重用同 hash 文件。这些是为实现路线图幂等恢复目标的建议，不能由 SDK 或 Dagster 宣称已经保证。

**不重复发布的判定**：相同内容且相同业务/许可语义时只追加检查证据；仅 HTTP 头、检查时间或 README 无关变化不能制造可用资料新版。反过来，split、类别映射、注释/单位、许可等有意义变化即使主文件未变，也必须留下可解释的版本或治理记录；不能只按图片/表格主体 hash 吞掉这些变化。是否发布仍调用既有质量/人工核对/许可服务，不由“取数成功”触发无条件发布。[当前质量基线](../architecture/platform-design.md)、[M3 发布实现](../../backend/src/kei/modules/releases.py)

## 官方 HTTP 来源

**已核事实**：HTTP 条件请求可用 `ETag/If-None-Match` 或 `Last-Modified/If-Modified-Since`，304 表达所选表示在条件下未修改；ETag 不一定是内容 hash，也可能是弱验证器。断点续传需验证 Range/Content-Range 及表示一致性，不能无条件把续传响应追加到旧半文件。[RFC 9110 条件请求](https://www.rfc-editor.org/rfc/rfc9110.html#name-conditional-requests)、[范围请求](https://www.rfc-editor.org/rfc/rfc9110.html#name-range-requests)

**最小实现建议**：优先已指定 HTTPS 官方 API/文件 URL，成功下载后计算平台 SHA-256；无条件请求支持的来源按预算完整下载比较。持久记录验证器，首次无本地完整副本时不能把 304 当获取成功。瞬时网络/429/5xx 才按来源策略有限重试，尊重服务给出的等待时间；401/403、无许可及 schema/质量失败需要明确处置，不能无限重试。若不支持可靠 Range，可先安全重取整个小文件；“可恢复”不强求每个连接器都有字节续传。

表格不能只按“时间大于上次最大期间”取新行：原值可能历史回修。建议首个小规模官方表格按固定文件完整快照比较，保留主键、期间、单位及历史修订关系；来源具备可靠修订游标后再用增量并配置回看/对账。文本同样留修订快照，不能用抓取时间冒充来源发布时间。[平台三类持续更新要求](../architecture/platform-design.md)

**可复用候选**：已有英国 DBT BPE 2025 发布页同时提供 HTML 统计正文与 XLSX 附件，适合复用 M3 已许可登记、有限真值的样本；本轮重新打开官方页，确认仍列两者与 OGL v3 页脚。[官方发布页](https://www.gov.uk/government/statistics/business-population-estimates-2025)、[既有 XLSX 样本事实](xlsx-runtime-2026-11-13.md)。它是年度既有发布，不能保证测试期间自然发生文本修订或历史改值，更不能把同一文件下载两次当修订测试。正式选源需另固定真实历史修订对；可控测试服务器可覆盖故障和历史改值算法，但必须标为原创 fixture，不能替代 M4 大阶段真实来源链路。

当前未定首批行业、正式订阅对象、频率与容量/费用目标；研究不代替用户选择业务范围。OGL 条款入口本轮返回 403，未重读完整条款；保留旧研究证据，不新增“已完成法律评估”的结论。逐来源适用范围、例外和再分发权限在正式准入时核实。[官方许可入口](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)

## Hugging Face：固定完整 revision 后获取

已核官方支持 `repo_type="dataset"`、`revision` 与选择文件；默认跟随 `main`，commit 必须使用完整 hash。建议检查分支解析出的 SHA，先持久登记该 SHA，再用同一个 SHA 列文件和下载，避免检查与下载之间上游移动。原始清单保留 card/LICENSE、相对路径、实际 SHA-256、文件大小、repo_id 和 revision。[官方下载接口](https://huggingface.co/docs/huggingface_hub/guides/download)

固定源码会把分支解析到 commit，再以 commit 列树/下载；对部分离线缓存包含完整性检查。但仍存在连接失败后回退本地缓存的逻辑，返回本地路径不能证明本次在线检查成功；配置不同版本行为也可能变化。KEI 应明确记录本次远端检查是否成功，对实际选定文件逐个核对清单/hash，不把 SDK 缓存目录当不可变正式资产。[固定 snapshot 源码](https://github.com/huggingface/huggingface_hub/blob/2c61ae8c11eedb1b79e262dd9eb5e68962cac063/src/huggingface_hub/_snapshot_download.py)

HF 官方支持 webhook，但当前本机无公开接收端；建议本阶段先轮询，不为它部署公网入口。若以后启用，事件只唤起同一版本检查与幂等链路。[Webhook 官方文档](https://huggingface.co/docs/hub/webhooks)

凭据采用每应用独立、尽量细粒度只读 token；gated 数据需相应用户获得授权，不能用公开 card 代替文件访问批准。分别保存访问授权与数据许可/用途证据。[Token 权限](https://huggingface.co/docs/hub/security-tokens)、[Gated datasets](https://huggingface.co/docs/hub/datasets-gated)、[Dataset cards](https://huggingface.co/docs/hub/datasets-cards)

HF 按 API/Resolver 等请求类别限流，官方说明 `huggingface_hub>=1.2.0` 针对部分 429 路径有智能等待；KEI 仍需要总任务截止、取消、请求/字节预算，避免 SDK 重试与任务重试叠乘。不要硬编码所有账号通用的配额或据此承诺免费无限下载。[官方限流](https://huggingface.co/docs/hub/en/rate-limits)、[服务定价边界](https://huggingface.co/pricing)

所有 `HF_HOME`、`HF_HUB_CACHE`、`HF_XET_CACHE`、`HF_TOKEN_PATH`、下载暂存及 TEMP 应在导入 SDK 前显式置于 E 盘；公开无需认证链路应显式禁用隐式 token，防止意外继承用户凭据。缓存与 token 位置、导入时读取行为以[官方环境变量](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables)为准。日志仅记凭据引用/是否配置，不回显值。

## Roboflow：枚举已有版本，按固定 version 和格式导出

官方项目接口可返回版本，SDK 有 `versions()`/`version(version_number)`；订阅应保留 `workspace/project`，枚举并对比所有未见版本，按固定数字 version 与格式获取。只看最新数字会漏掉停机期间的中间版本；Fork 是另一操作，不等于持续追随订阅。[官方枚举](https://docs.roboflow.com/platform/workspaces/list-workspaces-and-projects)、[固定项目源码](https://github.com/roboflow/roboflow-python/blob/c137dc880ca3920be3c6d16bbb335b8dd0ba1091/roboflow/core/project.py)、[既有边界决策](../decisions/0001-harness-and-platform-boundaries.md)

导出接口固定 `workspace/project/version/format`，可能先响应 202/progress，再给下载链接；需要持久保存等待状态和有上限的轮询。记录实际响应/清单及 ZIP hash；链接可含密钥，不进入报告或日志。此接口获取的是训练版本快照，图像会压缩、类别名会规范化，还可能有预处理/增强，不能标为原始无损采样。[官方导出行为](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data)

固定 SDK 源码有三点不宜直接当 KEI 恢复协议：目标目录存在且 `overwrite=False` 时可直接返回 Dataset，不能证明之前下载完整；`export()` 的 ready 轮询没有该方法显式总截止；`download()` 下载 ZIP 后还会解压并改写部分 `data.yaml` 路径，异常处理会输出下载链接。因此建议复用官方枚举/导出协议或受控 SDK 适配，但保存下载 ZIP 原件、脱敏并控制超时后再走 M3 既有安全解包和格式检查，不以目录存在当成功，不把改写后的文件冒称原件。[固定版本源码](https://github.com/roboflow/roboflow-python/blob/c137dc880ca3920be3c6d16bbb335b8dd0ba1091/roboflow/core/version.py)

Roboflow 私钥属于 workspace 并能访问其中数据/模型，Publishable key 不能替代数据管理凭据；读取 Universe 公共项目也不能推导无需 API key。密钥只由后端运行环境读取，导出签名链接与 API 查询参数一并脱敏。[官方密钥说明](https://docs.roboflow.com/reference/authentication/authentication/find-your-roboflow-api-key.md)、[公开 workspace 获取示例](https://docs.roboflow.com/platform/workspaces/list-workspaces-and-projects)

许可从逐项目 Cite this Project 核实并保存作者、出处、许可原文/链接及取得日期；无许可不自动准入。[Universe 许可规则](https://docs.roboflow.com/datasets/universe/universe/find-a-dataset-on-universe)。SDK Apache-2.0 与数据许可分开。费用另按实际账户与所用操作检查：官方目前有免费/付费计划与 credits，存储、生成版本、标注和训练等有用量成本；M4 不需要为订阅已有版本调用生成、训练、上传或 Fork。不能从“可导出”反推端到端无成本，也不能在未经账号验证时填保证金额。[当前计划](https://roboflow.com/pricing)、[credits 规则](https://roboflow.com/credits)

## Dagster 的最小接入方式

建议由持久订阅读到期检查请求，Dagster 只负责触发、组织与运行证据，KEI 保留业务任务真相。sensor 中只做短版本检查或发起既有检查任务，大文件下载/等待导出放 job；无变化用 SkipReason/检查记录。`minimum_interval_seconds` 是最小间隔而非精确周期，不能写成时效保证。[Sensor 官方语义](https://dagster.io/docs/guides/automate/sensors)

`run_key` 只控制运行去重；失败业务任务应复用稳定任务/发现版本标识，不能靠随机新 key 绕过幂等。重试策略要区分来源瞬时错误、不可重试许可/输入错误与进程崩溃；op retry 和 run retry 同时开启可能放大次数，应统一总预算。OSS 的 run retry 要显式配置，恢复还依赖跨运行可访问的输出，不是默认安装即可获得。[Op retries](https://dagster.io/docs/guides/build/ops/op-retries)、[Run retries](https://dagster.io/docs/deployment/execution/run-retries)

## 建议小阶段与 M4.1 完成条件

以下是建议拆分，不是已批准 Spec 或已完成工作；新模块和关键用户流程仍按原型先行取得明确批准，再正式接真实 API。[原型流程](../design/prototype-first-workflow.md)

| 步骤 | 用户价值与范围 | 完成时必须留下的证据 |
|---|---|---|
| M4.1 订阅与检查任务基础 | 把已准入来源登记为受控订阅，持久保存检查/发现版本/待获取任务，能明确区分未检查、无变化、失败和暂停。先不安装来源 SDK/常驻 Dagster，不新增通用调度器。 | 原型批准（涉及正式接口/流程时）；真实 PostgreSQL 迁移/API/并发与重启恢复；以下基础矩阵；固定文件范围/hash及独立交接。 |
| M4.2 官方来源与 Dagster 最小闭环 | 一个准入官方文本/表格来源，通过持久 Dagster 实例周期检查、固定快照获取、既有加工与质量发布。 | 正常/304或无变化/文本修订/历史改值、限流、中断和 daemon 重启；真实来源证据与原创故障 fixture 分开；运行身份/缓存均在 E 盘。 |
| M4.3 HF 固定 revision | 已准入 dataset 订阅，分支发现转为固定 SHA 获取和受控版本登记。 | 两个真实固定 revision、选择文件及许可证据；重复/中断/远端失败与旧缓存区别、token 拒绝/撤销、清单完整性。 |
| M4.4 Roboflow 固定版本 | 已准入项目按 version/format 跟进，保留上游加工快照与标签/split。 | 凭据/逐集许可与费用确认；至少两个已有真实版本、202等待/失败/恢复、ZIP/hash、M3质量/旧可用版保留。 |
| M4.5 统一操作与大阶段验收 | 按批准原型在现有入口显示订阅、手动检查、任务、失败/陈旧和最近可用版，完成 M4 路线图闭环。 | 全阶段三类内容实测、无变更不重复发布、跨进程/调度器恢复、坏批次隔离、许可/预算/暂停有效；冻结完整候选交独立全量测试与双轴审查。 |

M4.1 基础矩阵建议：

1. 未准入/缺许可来源不能激活取数；暂停不再产生新的周期检查，既有在途任务状态有明确语义；凭据只保留引用。
2. 创建/修改/手动检查使用既有授权与同源保护；重复请求返回稳定任务，冲突配置给明确结果，不生成重复发现或版本。
3. 用原创确定性测试来源覆盖首次发现、无变化、发现多个版本、乱序/重放；发现记录与待处理任务同事务落库后才前进游标。数据库重启、写入失败和并发检查不漏项、不重复登记。
4. 真实数据库核对 task/attempt 与游标持久化；在“发现前、事务内失败、发现已保存但尚未调度”三个点中断，重启后可恢复。只有测试适配器时，报告写明尚未完成生产网络下载、字节续传和 Dagster 调度。
5. 无变化不改变旧可用版本；失败检查不刷新为“上游已确认新鲜”；新发现/获取/质量/发布的时间与状态分开，沿用已有发布门禁。
6. 必要自检通过后保留未提交实现，固定范围/文件 hash、自检证据、未覆盖项，设 `awaiting_glm` 停下；GLM 实测及 GPT 报告复核通过后再进入 M4.2。[阶段规则](../collaboration/roles-and-workflow.md)

## 本轮实际执行与未覆盖

已执行：读取本地项目/依赖声明与旧研究；通过 GitHub 插件取得固定提交并静态读取源码/许可；打开上述官方文档及 GOV.UK 发布页。未安装任何包，未取用凭据，未调用付费或变更上游的接口，未下载行业数据，未做产品代码修改或提交。

以下均为 **not run**：真实官方订阅检查/修订获取、HF 数据集 revision 下载、Roboflow 带 key 的版本枚举/导出、Dagster 安装与 daemon/持久实例、Python 依赖解析与 Windows 运行、业务数据库/恢复/质量/发布测试。尚未检查凭据是否具备，因此不标 `blocked`。旧 M3 样本或上述文档阅读不计入这些测试。

来源读取限制：尝试的 ONS 开发文档 URL 未能由 web 工具读取，未据此纳入候选能力；OGL 许可原文本轮 403，只引用官方发布页与旧样本核查，不覆盖既有准入事实。未来固定包版本、来源/费用/许可与真实验收结果以对应阶段 Spec、锁及原始证据为准。
