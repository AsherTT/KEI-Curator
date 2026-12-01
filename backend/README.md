# 本地数据资产后端

当前支持登记来源与资产、导入原件、基础质量检查、固定版本、显式发布、撤回和下载。PostgreSQL保存目录与事件，文件保存在E盘独立对象目录。M2已接入[React前端](../frontend/README.md)，也保留FastAPI交互文档。

M2新增`GET /api/v1/catalog/assets`：按名称字面子串（忽略大小写）、资料类型和最新状态筛选，返回分页总数、来源、最新版本和当前可交付版本；坏新版不覆盖旧可用版。目录摘要不代替下载入口的实时许可与原件完整性校验。已有M1接口及门禁保留。

M3.1加工任务、尝试与派生产物血缘已通过独立测试及GPT报告复核。HTTP只入队/读取/请求重试，独立worker执行处理器；`input-manifest`基线输出输入清单及完整性报告，语义质量为`not_evaluated`。具体契约和验收范围见[M3.1说明](../docs/development/stages/m3-1/spec.md)。

M3多模态加工与发布、M4.1订阅基础及M4.2a官方来源已验收，原语义/浏览器证据边界保留。DS代开发的M4.2b（HF）经GPT修复默认分支及传输/错误边界，478后端和真实API/CLI链路开发自检通过，candidate-03尚待GLM独立复测；DS复测数据已获GPT技术核验，但其原开发角色不符合整步独立性，见[报告裁定](../docs/development/stages/m4-2b/codex-report-audit-03.md)。M4.2a/b仍未提交。

## 订阅、检查与固定获取

迁移`0004_subscriptions`新增订阅、检查、尝试、上游观察和固定待获取任务五表。HTTP支持`POST/GET /api/v1/subscriptions`、`GET/PATCH /subscriptions/{id}`、`POST/GET /subscriptions/{id}/checks`、`GET /subscriptions/{id}/acquisition-tasks`、`GET /subscription-checks/{id}`及`POST /subscription-checks/{id}/retry`；这些路径均带`/api/v1`前缀。创建订阅和排队检查需要`Idempotency-Key`，PATCH仅更新`enabled`。

M4.2a新增`GET /api/v1/acquisition-tasks/{id}`读取固定任务及获取尝试，`POST /api/v1/acquisition-tasks/{id}/acquire`申请获取。HTTP只排队与读取，不能提交checker结果或执行/恢复任务；实际检查与快照导入由独立CLI执行。在已配置环境中使用实际ID：

```powershell
python -m kei.acquisition.worker run CHECK_ID
python -m kei.acquisition.worker recover CHECK_ID
python -m kei.acquisition.worker fetch TASK_ID
python -m kei.acquisition.worker recover-fetch TASK_ID
```

官方 Content API 正文 JSON、XLSX 和 Hugging Face 固定提交单文件均已通过独立验收。HF 本机可通过 `KEI_HF_PROXY` 配置回环代理。查看 [HF 最终复核](../docs/development/stages/m4-2b/codex-final-audit-04.md) 和 [当前协作状态](../docs/collaboration/current-state.md)。

Roboflow 订阅使用已获准入的 image 资产，来源 URL 绑定 `https://universe.roboflow.com/<workspace>/<project>`。在服务和 worker 的启动进程中，从 E 盘受保护配置注入 `KEI_ROBOFLOW_API_KEY`。管理密钥属于运行配置，订阅请求只需 workspace、project、`format=coco|yolov5`。部署环境须为 API 与两个下载主机解析可用的公网地址。

检查阶段登记 `pending` 的固定数字版本。显式获取后，ZIP 与成员清单进入 CAS，原件进入 Catalog 隔离区。COCO 手动加工按清单填写 split；符合已验证布局的 Roboflow YOLO 可在 M3 API 指定 `format=yolo`、`yolo_yaml=data.yaml`、`roboflow_yolo_layout=true`。获取、手动加工、核对和派生发布各用现有独立入口。查看 [M4.2c Spec](../docs/development/stages/m4-2c/spec.md)。

复验只使用第二实例127.0.0.1:55433/kei_curator_test；55432数据保留，不直接执行读取原配置的backend.ps1 check。既有服务不能证明当前代码已加载，使用前核实身份。DS已实际复测candidate-03，GPT技术核验通过；符合独立性要求的GLM本步仍not run，按固定交接继续门禁，不进入Roboflow开发。

## 加工运行入口

先对固定原件版本调用`POST /api/v1/versions/{version_id}/processing-runs`，请求体可为`{}`，并传`Idempotency-Key`。取得实际运行ID后，在已配置环境中执行：

```powershell
.\scripts\backend.ps1 process -RunId <实际运行ID>
.\scripts\backend.ps1 recover -RunId <需要恢复的实际运行ID>
```

执行入口等价于`python -m kei.processing.worker run <ID>`；恢复入口对应`recover <ID>`。先显式应用迁移再使用新表；本轮迁移只在`kei_curator_test`验证，没有操作业务库。脚本读取现有E盘配置并设置E盘缓存，不提供自动后台调度。

用`GET /api/v1/processing-runs/{run_id}`查看输入快照、尝试历史及产物可用性。失败后调用`POST /api/v1/processing-runs/{run_id}/retry`新增排队尝试；若进程中断，先确认并恢复，再请求重试。活动worker持锁时恢复或并发执行返回409。成功任务重复执行/重试读取原结果；成功产物后来丢失时显示不可用，重建须用新幂等键建立新运行，避免篡改成功历史。

加工输出保存在原有内容寻址对象目录，不开放文件路径或派生下载入口。写文件后数据库提交前中断可能留下未引用对象；本步不删除这些对象，也不将其当作已完成产物。既有原件下载仍须通过Catalog实时许可及发布门禁。

## PDF/OCR独立运行环境

真实PDF转换使用`backend/document-runtime/.venv`中的独立Docling CPU环境，API依赖环境保持独立。依赖、固定模型、样本、缓存与产物均保存E盘；运行时使用已校验本地模型。首次准备及核对入口为：

```powershell
.\scripts\documents.ps1 sync
.\scripts\documents.ps1 prepare
.\scripts\documents.ps1 check
```

`sync`按独立锁文件安装解析依赖；`prepare`准备固定模型和原创样本，这两步可联网。`check`实际核对PDF/OCR样本及HTTP→测试PostgreSQL→独立CLI→四类产物的加工链路，仅使用`kei_curator_test`，须与其它占用同库的测试错开。创建PDF运行时使用`processor_name=docling-pdf`，配置及预算见[M3.2 Spec](../docs/development/stages/m3-2/spec.md)，随后沿用上述`backend.ps1 process`入口。PDF原件可保持Catalog隔离状态供内部加工，既有原件发布/下载门禁继续生效。

用户已确认当前仅本机使用。入口采用回环peer、受信Host及同源浏览器检查；脚本关闭Uvicorn代理头解析，本机CLI无Origin仍可调用。不提供账号身份、其它用户隔离或公网认证；未来Docker/K8s接入前须单独补齐，见[访问决策](../docs/decisions/0002-local-access-and-deployment.md)。

本机响应保护以FastAPI调试模式关闭为前提，当前factory默认`debug=False`。不要在承载数据的服务上改为`app.debug=True`：框架的调试错误响应会绕过通用500处理并输出内部traceback。诊断时将服务日志写到E盘文件或持续消费输出；启动子进程后把日志留在无人读取的PIPE会阻塞服务，不能据此判定HTTP正文丢失。

任务读取新增`snapshot_status=not_saved/available/invalid`；available仅表示元数据结构和固定版本一致，不保证CAS或许可。坏元数据返回invalid及空快照，原JSON保持不变；获取失败可提交，`recover-fetch`可收口，但坏快照重新申请仍409，不会自动重抓latest。具体复验见上述增量交接。

## 运行前提

- Windows x64、**PowerShell 7（`pwsh`）**、已有 Python 3.12 和 uv；将 Python 与 uv 放入当前会话可用路径。Windows PowerShell 5.1 不支持数据库脚本使用的部分 API 与编码选项。
- 项目位于 `E:\Codex存储` 内，以下命令均从仓库根目录执行。
- PostgreSQL 固定使用已验证的 **18.6 Windows x86-64 二进制包**，本地监听 `127.0.0.1:55432`；该端口须可用。本方案不依赖 Docker，不注册系统数据库服务。
- PostgreSQL 调用需要实际可用的 ASCII 8.3 短路径。E 盘对应目录须已有可用短名称；不能只假设中文路径自动转换成功。脚本检查不满足时停止，应先排查目录短名称或调整受控的 E 盘运行目录，不自动修改系统/卷设置。

## 准备 PostgreSQL

[PostgreSQL 官方 Windows 下载页](https://www.postgresql.org/download/windows/) 提供 EDB 二进制归档入口。在 [EDB 官方二进制下载页](https://www.enterprisedb.com/download-postgresql-binaries) 选择 **18.6 / Windows x86-64**，将下载包及解压临时文件保存在 E 盘。

本轮使用的固定包为 [postgresql-18.6-5-windows-x64-binaries.zip](https://get.enterprisedb.com/postgresql/postgresql-18.6-5-windows-x64-binaries.zip)，本机归档在 `E:\Codex存储\工具缓存\KEICurator\postgres-source\postgresql-18.6-5-windows-x64-binaries.zip`。本地计算的 SHA-256 为 `e2246ba91d22345bc3d017586c09ede52d9df180b1eeb480f050445f1cad84e2`，用于识别本轮归档；这不是官方签名或官方校验值验证。

从归档中保留服务器需要的 `pgsql/bin`、`pgsql/lib` 和 `pgsql/share`，维持相对层级，放到以下固定位置：

```text
E:\Codex存储\runtimes\pg18\pgsql\
├─ bin\          # postgres.exe、pg_ctl.exe、initdb.exe、psql.exe 等
├─ lib\
└─ share\
```

不要只复制几个可执行文件，也无需安装归档中的 pgAdmin 或 StackBuilder。`scripts/postgres.ps1` 使用上述路径；未找到 `bin/pg_ctl.exe` 时会明确失败。

## 初始化与启动顺序

首次准备运行：

```powershell
.\scripts\backend.ps1 sync
.\scripts\postgres.ps1 init
.\scripts\postgres.ps1 start
.\scripts\backend.ps1 migrate
.\scripts\backend.ps1 check
.\scripts\backend.ps1 serve
```

`init` 初始化集群、生成本机凭据，并创建应用库 `kei_curator` 与独立测试库 `kei_curator_test`；它也会启动数据库。随后显式执行 `start` 是可重复的确认步骤。`migrate` 用 Alembic 升级应用库到当前版本，**测试不会替你迁移应用库**。

后续启动已初始化的环境，依次执行 `postgres.ps1 start`、`backend.ps1 migrate`、`backend.ps1 check`、`backend.ps1 serve` 即可。所有后端操作先按 `uv.lock` 同步虚拟环境；`check` 依次执行 Ruff、格式检查、mypy 和 pytest，失败即返回失败，不自动修改代码或锁文件。

**`check` 会清理独立测试库的 M1 表数据，并执行迁移回退/升级测试。测试库只能存放可丢弃样本，不能放业务数据。** 集成测试只接受名为 `kei_curator_test` 的数据库，应用库与测试库分别配置；不要把测试连接指向需要保留的数据。

服务默认只监听 `127.0.0.1:8000`，可用 `.\scripts\backend.ps1 serve -Port 8001` 更换端口。Ctrl+C 停止 API 后，再管理数据库：

```powershell
.\scripts\postgres.ps1 status
.\scripts\postgres.ps1 stop
```

`start` 保留已有数据，`stop` 等待数据库正常关闭。不要删除数据目录来处理连接或配置问题；现有集群的配置或密码文件丢失时，先恢复对应配置，不能把重新初始化视为凭据恢复。

## 本地数据与配置

| 内容 | 位置 |
|---|---|
| 数据库集群 | `E:\Codex存储\KEICurator-data\postgres` |
| 应用与测试连接配置 | `E:\Codex存储\KEICurator-data\config\backend.env` |
| 数据库管理密码 | `E:\Codex存储\KEICurator-data\config\postgres-admin-password` |
| 内容寻址原件 | `E:\Codex存储\KEICurator-data\objects` |
| 数据库日志 | `E:\Codex存储\KEICurator-data\postgres.log` |
| Python 虚拟环境 | `backend/.venv` |
| uv 缓存与临时文件 | `E:\Codex存储\工具缓存\KEICurator` |

后端脚本读取配置中的 `KEI_DATABASE_URL`、`KEI_TEST_DATABASE_URL` 和 `KEI_STORAGE_ROOT`。凭据文件仅供本机运行，不提交到 Git，不把其内容粘贴到测试报告。初始化脚本收紧凭据目录访问权限；应用角色不授予超级用户权限。

脚本禁止自动下载 Python，不改变 HOME 或全局安装位置。已有 C 盘工具可以读取使用；项目依赖、缓存和数据全部写到 E 盘。依赖声明见 `pyproject.toml`，解析结果见 `uv.lock`。

## API 使用

- 健康接口：`http://127.0.0.1:8000/api/v1/health`
- 交互文档：`http://127.0.0.1:8000/docs`
- OpenAPI：`http://127.0.0.1:8000/openapi.json`

健康响应为 `{"status":"ok","service":"kei-curator"}`，只表示 API 进程能够响应。它不证明数据库可连接、迁移已完成或数据服务可用；数据库故障时相关资产接口会返回错误。

### Curator 本机入口

`/api/v1/curator/tasks` 供 Portal 和业务 Agent 共用，任务表由 `0009_curator_tasks` 建立。启动进程前设置 `KEI_CURATOR_ACCESS_FILE` 为 E 盘授权文件的绝对路径。JSON 包含 `project`、`portal_key` 和 `agents`。`portal_key` 使用 32 字节随机值的十六进制文本。`agents` 是宿主分配的调用方名称到令牌 SHA-256 的映射。Agent 宿主使用 32 字节随机值的无填充 Base64URL 令牌，通过 Bearer 头传入。Portal 同源建立 HttpOnly 会话。授权文件和明文令牌保存在 E 盘私有配置中。

自然语言取数另需 `KEI_CURATOR_MODEL_URL` 和 `KEI_CURATOR_MODEL_NAME`。模型地址使用回环 HTTP 或 HTTPS 的 Chat Completions 端点，按需通过 `KEI_CURATOR_MODEL_API_KEY` 提供服务凭据。业务 Agent 可用 [function tools](src/kei/agents/curator_tools.py) 由宿主绑定令牌、当前任务和步号。同步重试复用 `step_id`，新一轮使用新步号。独立样本、模型和守护测试入口见 [M6.1 交接](../docs/development/stages/m6/m6-1-handoff.md)。

### 资产与版本接口

按以下顺序在交互文档操作；接口完整字段以 OpenAPI 为准：

| 操作 | 接口（均以 `/api/v1` 开头） |
|---|---|
| 登记、列出来源 | `POST /sources`、`GET /sources` |
| 批准/取消来源使用 | `PATCH /sources/{source_id}/approval` |
| 登记、列出、查看资产 | `POST /assets`、`GET /assets`、`GET /assets/{asset_id}` |
| 导入原件、列出版本 | `POST /assets/{asset_id}/versions`、`GET /assets/{asset_id}/versions` |
| 查看固定版本与检查报告 | `GET /versions/{version_id}` |
| 显式发布 | `POST /versions/{version_id}/publish` |
| 获取最新可用发布版 | `GET /assets/{asset_id}/published` |
| 下载固定版本原件 | `GET /versions/{version_id}/download` |
| 撤回版本 | `POST /versions/{version_id}/withdraw` |

来源 `approved_for_use` 默认 false；批准时须填写许可。该批准是本地操作者声明，不代表自动完成法律审查。

资产种类为 `text`、`table` 或 `image`，单次导入最多 **10 MiB（10 × 1024 × 1024 字节）**：

- 文本：有效 UTF-8（允许 BOM），且包含非空白正文。
- 表格：单个 UTF-8 CSV，表头非空且不重复、列数一致、包含数据行；支持文件大小范围内的长字段，不自动推测类型或单位。
- 图片：单帧静态 PNG/JPEG，能够完整解码，不超过 2,000 万像素；APNG（包括声明只有一帧的 APNG）和其它多帧图片隔离，不判断内容事实或标注语义。PNG 必须以完整 IEND 块结束，不接受尾部附加数据。

新文本/CSV导入仍使用 `m1-basic-4`，新图片导入使用 `m3-image-1`（区分JPEG容器结构与实际解码失败）；按 PNG 数据块边界拒绝 `acTL`/`fcTL`/`fdAT`，不信任解码器降级后的帧数信息。首个 IEND 必须完整且位于文件末尾。JPEG 按段长度及扫描标记找到首个外层 EOI，拒绝其后的任何数据，包括多图、第二 EOI 和填充；合法段内的 Exif 缩略图、普通/渐进式 JPEG 与重启标记仍允许。通过容器边界和类型门禁后，才由 Pillow 验证及完整解码。既有版本保留原规则编号和检查报告，同一幂等键重试仍返回原版本，不自动重新判定旧质量报告。

Deepseek G1测试中误发布的两份合成APNG样本已由GPT核对哈希并通过现有撤回接口停止交付，保留原件和历史质量报告。历史处理见[G1复核](../docs/development/stages/m1/codex-deepseek-audit.md)。M1独立验收基线为candidate-05，后续M2增量也已完成验收；当前加工进度见[协作状态](../docs/collaboration/current-state.md)。已知P3限制见[最终复核](../docs/development/stages/m1/codex-retest-05-audit.md)。

candidate-04 复测中新发现的合成 MPO 误发布样本同样已核对并撤回。本轮 JPEG 修复、证据纠正和新复测对象见 [候选04报告复核](../docs/development/stages/m1/codex-retest-04-audit.md)；旧报告与旧质量 JSON 保留。

导入请求体为原始文件二进制，`Content-Type: application/octet-stream`，须提供 `Idempotency-Key` 请求头，以及 `filename` 查询参数；不是 multipart 表单。文件名只用于展示，不能填写磁盘路径。同一资产中，同键同请求重试复用原版本；同键但内容/元数据不同返回冲突。

格式检查失败的文件保留为 `quarantined`，合格文件为 `ready`。只有来源获准、许可已填、质量通过且原件完整的版本才能显式发布和下载。坏批次不替换上一可用发布版；撤回或来源取消批准后禁止下载。下载响应含 `X-Content-SHA256`，按版本固定原件，不接受客户端磁盘路径。

`GET /assets/{asset_id}/published` 返回当前允许交付的最高版本号发布版；无可交付版本或来源未获准时返回 404。固定版本详情仍可查看历史发布状态及 `download_allowed=false`，被禁止的下载请求返回 409。

## 当前边界与验收

**当前没有身份认证，只允许可信本机使用。** 不暴露到局域网或公网。M3/M4.1/M4.2a已验收；HF接入修复自检完成、待独立复测。多用户、周期调度、Roboflow、通用ZIP导入、RAG/Agent尚未实现。解析或基础完整性通过不代表语义质量已验收，发布仍需人工核对和既有门禁。

M1 范围和验收条件见 [M1 Spec](../docs/development/stages/m1/spec.md)，当前进度见 [协作状态](../docs/collaboration/current-state.md)。开发者自检与独立验收分开记录；大阶段完成后可交 GLM 或 Deepseek 全量测试和审查，再由 GPT 复核。

## XLSX加工运行环境（M3.3小阶段已通过）

API只入队，生产CLI执行固定`xlsx-semantic@3.1.5`；不重算公式、访问外链或自动发布。原始XML信息与库解释分开保留，输出`workbook.json`及`table-quality.json`，语义始终`needs_review`。细节与复验矩阵见[M3.3交接](../docs/development/stages/m3-3/handoff.md)。

独立环境、运行清单、样本与E盘缓存已准备。需要重新准备时显式依次执行`./scripts/tables.ps1 sync`和`./scripts/tables.ps1 prepare`；前者可联网安装锁定依赖。`./scripts/tables.ps1 check`核对真实样本及HTTP/测试数据库/新CLI链路，数据库检查须与后端及文档检查串行，只用`kei_curator_test`。不要直接裸跑pytest而遗漏E盘TEMP/TMP。

## 矩形标注加工（M3.4小阶段已通过）

`detection-package@1`仅接收固定ZIP和显式COCO split/YOLO YAML声明，生产CLI执行两报告检查。运行succeeded表示检查完成；validation failed仍阻断质量，semantic needs_review/release_eligible=false。不改框/类别/split，不训练/联网下载或发布。具体配置/边界/复验见[M3.4交接](../docs/development/stages/m3-4/handoff.md)。

## 人工核对与派生交付（M3.5）

实现与测试状态以[M3.5 Spec](../docs/development/stages/m3-5/spec.md)及[当前状态](../docs/collaboration/current-state.md)为准。`Releases`集中处理人工决定、固定清单、派生ZIP和撤回，API不执行解析。迁移`0003_releases`新增两表，不将旧任务回填为人工通过；开发自检仅在`kei_curator_test`验证迁移。

- `GET /api/v1/processing-runs/{id}/release-state`读取精确尝试的证据摘要、自动阻断、人工必需项与记录。
- `POST /api/v1/processing-attempts/{id}/reviews`追加本机人工决定；`publish`创建固定派生交付。两者都要求`Idempotency-Key`及当前证据摘要，发布还绑定最新批准记录。核对者文本是本机填写值，不是已认证身份。
- `GET /api/v1/processing-artifacts/{id}/review-content`仅用于内部证据核对；`GET /api/v1/derived-releases/{id}/download`获取已发布派生包。响应为attachment/nosniff，带`X-Content-SHA256`；内部读取另有`X-KEI-Content-Purpose: internal-review`。
- `GET /api/v1/assets/{id}/derived-releases`保留旧可用发布及当前阻断；`POST /api/v1/derived-releases/{id}/withdraw`永久撤回并保存首次原因。
- `GET /api/v1/versions/{id}/publication-history`读取原件发布时间、许可快照和撤回依据，完成M3-Q2；原件与派生历史分别记录。

交付策略`m3-delivery-1`只接受当前三种已评估parser/规则和完整报告，input-manifest的not_evaluated、硬失败、缺字段/未知规则/截断不能人工覆盖。人工批准绑定输入、尝试、配置、报告及全部必要产物；改结果后旧批准失效。PDF/XLSX/ZIP原件可能仍隔离，派生发布不改变原件质量/下载规则。

固定ZIP包含全部结构化结果、质量/定位文件及`manifest.json`，不包含输入原件或原始图片二进制，不是完整训练数据集。发布前与每次获取均核对当前来源许可、输入未撤回、输入/产物/ZIP完整性和固定人工依据；历史许可不授予永久获取权，已传出的字节无法追回。单次产物合计64MiB、manifest 1MiB、ZIP 66MiB，工作目录固定E盘。历史元数据和撤回原因保留可读，实际内容另执行门禁。

独立环境和样本已准备；需重建才显式依次执行`./scripts/annotations.ps1 sync`与`./scripts/annotations.ps1 prepare`（sync可联网安装锁依赖）。`./scripts/annotations.ps1 check`新增真实样本轮次并跑HTTP/测试库/CLI链路；必须与后端/文档/表格数据库检查串行，仅用kei_curator_test。
