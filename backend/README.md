# 本地数据资产后端

当前支持登记来源与资产、导入原件、基础质量检查、固定版本、显式发布、撤回和下载。PostgreSQL保存目录与事件，文件保存在E盘独立对象目录。M2已接入[React前端](../frontend/README.md)，也保留FastAPI交互文档。

M2新增`GET /api/v1/catalog/assets`：按名称字面子串（忽略大小写）、资料类型和最新状态筛选，返回分页总数、来源、最新版本和当前可交付版本；坏新版不覆盖旧可用版。目录摘要不代替下载入口的实时许可与原件完整性校验。已有M1接口及门禁保留。

用户已确认当前仅本机使用。入口采用回环peer、受信Host及同源浏览器检查；脚本关闭Uvicorn代理头解析，本机CLI无Origin仍可调用。不提供账号身份、其它用户隔离或公网认证；未来Docker/K8s接入前须单独补齐，见[访问决策](../docs/decisions/0002-local-access-and-deployment.md)。

本机响应保护以FastAPI调试模式关闭为前提，当前factory默认`debug=False`。不要在承载数据的服务上改为`app.debug=True`：框架的调试错误响应会绕过通用500处理并输出内部traceback。诊断时将服务日志写到E盘文件或持续消费输出；启动子进程后把日志留在无人读取的PIPE会阻塞服务，不能据此判定HTTP正文丢失。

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

新导入使用质量规则 `m1-basic-4`；按 PNG 数据块边界拒绝 `acTL`/`fcTL`/`fdAT`，不信任解码器降级后的帧数信息。首个 IEND 必须完整且位于文件末尾。JPEG 按段长度及扫描标记找到首个外层 EOI，拒绝其后的任何数据，包括多图、第二 EOI 和填充；合法段内的 Exif 缩略图、普通/渐进式 JPEG 与重启标记仍允许。通过容器边界和类型门禁后，才由 Pillow 验证及完整解码。既有版本保留原规则编号和检查报告，同一幂等键重试仍返回原版本，不自动重新判定旧质量报告。

Deepseek G1测试中误发布的两份合成APNG样本已由GPT核对哈希并通过现有撤回接口停止交付，保留原件和历史质量报告。历史处理见[G1复核](../docs/development/stages/m1/codex-deepseek-audit.md)。M1独立验收基线为candidate-05；当前未提交工作区包含M2目录摘要等增量，须单独验收。已知P3限制见[最终复核](../docs/development/stages/m1/codex-retest-05-audit.md)。

candidate-04 复测中新发现的合成 MPO 误发布样本同样已核对并撤回。本轮 JPEG 修复、证据纠正和新复测对象见 [候选04报告复核](../docs/development/stages/m1/codex-retest-04-audit.md)；旧报告与旧质量 JSON 保留。

导入请求体为原始文件二进制，`Content-Type: application/octet-stream`，须提供 `Idempotency-Key` 请求头，以及 `filename` 查询参数；不是 multipart 表单。文件名只用于展示，不能填写磁盘路径。同一资产中，同键同请求重试复用原版本；同键但内容/元数据不同返回冲突。

格式检查失败的文件保留为 `quarantined`，合格文件为 `ready`。只有来源获准、许可已填、质量通过且原件完整的版本才能显式发布和下载。坏批次不替换上一可用发布版；撤回或来源取消批准后禁止下载。下载响应含 `X-Content-SHA256`，按版本固定原件，不接受客户端磁盘路径。

`GET /assets/{asset_id}/published` 返回当前允许交付的最高版本号发布版；无可交付版本或来源未获准时返回 404。固定版本详情仍可查看历史发布状态及 `download_allowed=false`，被禁止的下载请求返回 409。

## 当前边界与验收

**当前没有身份认证，只允许可信本机使用。** 不要暴露到局域网或公网。本阶段不包含用户系统、多租户、真实外部采集、周期更新、Roboflow 订阅、PDF/OCR、XLSX、ZIP、标注集、RAG 或 Agent；基础格式检查也不等于高质量行业数据已验收。

M1 范围和验收条件见 [M1 Spec](../docs/development/stages/m1/spec.md)，当前进度见 [协作状态](../docs/collaboration/current-state.md)。开发者自检与独立验收分开记录；大阶段完成后可交 GLM 或 Deepseek 全量测试和审查，再由 GPT 复核。
