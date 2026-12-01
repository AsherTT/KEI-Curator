# M4.2c Roboflow 连接器准备研究

2026-11-17。执行者：GPT（Codex）研究子代理，按本地 `research` 技能核查官方文档、公开 GitHub API 与固定源码。工作区 `codex/m3-processing`，HEAD `1fb98db`；沿用 [M4 Spec](../development/stages/m4/spec.md)、[边界决策](../decisions/0001-harness-and-platform-boundaries.md#roboflow-是一等图片与标注来源)及[原调研](m4-continuous-acquisition-2026-11-15.md)。这是准备研究，不表示 M4.2b 独立验收通过、M4.2c 获准开工或连接器已实现。

## 结论与前提核查

**建议**：后续沿用官方 Roboflow REST 协议，少量受控适配接既有订阅/获取/CAS/M3；无需为下载整套安装 SDK 或 Supervision。官方明确支持直接 REST，SDK 默认依赖包含 numpy、matplotlib、opencv-python-headless 等；是否安装应由后续 Spec 决定，不能为复用而污染已冻结 M3 环境。[REST](https://docs.roboflow.com/reference/platform/rest-api)、[固定依赖](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/requirements.txt)

必须纠正三项推断：公开不等于无需账号/key或已取得使用许可；固定版本训练导出不等于无损原图；M3 有标注 ZIP 处理器不等于通用导入已经支持 ZIP。前两项见下文官方证据，第三项来自当前实现。尚未核实本机账号、凭据可用性或具体项目权限，因此状态是 **not run / 待核实**，不能写 `blocked`。[账号与公共工作区](https://docs.roboflow.com/platform/workspaces/list-workspaces-and-projects)、[导出说明](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data)、[本地导入](../../backend/src/kei/modules/catalog.py)

## 先核查成熟开源方案

以下为本次 GitHub 插件取得的公开 REST 元数据；Star 是查询时值，`pushed_at` 不等于正式发布日。固定提交仅固定研究对象，不冻结生产依赖。原 JSON 见证据目录 `meta-0/1.json`、`commit-0/1.json`。

| 候选 | Star / pushed_at（UTC）/ 许可 | 固定研究提交及适配判断 |
|---|---|---|
| 官方 roboflow-python | **641**；`2026-11-16T17:58:51Z`；Apache-2.0；未归档 | [`9415946fca4f8a2ce7742778f5265e42051c6e1c`](https://github.com/roboflow/roboflow-python/commit/9415946fca4f8a2ce7742778f5265e42051c6e1c)，最近提交修复 CSV 上传解析。官方来源适配契合，热度不高，不能包装成高 Star 通用底座。[API](https://api.github.com/repos/roboflow/roboflow-python)、[固定许可](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/LICENSE) |
| Supervision | **51,646**；`2026-11-16T23:14:08Z`；MIT；未归档 | [`887a7ae904d67e0109b6355eac8373aa5a996bf5`](https://github.com/roboflow/supervision/commit/887a7ae904d67e0109b6355eac8373aa5a996bf5)。有 `DetectionDataset.from_coco/from_yolo`，是活跃高 Star 格式工具对照，不负责 Roboflow 账号、导出或 KEI 原件保真门禁；无需改变已定来源或 M3 选型。[API](https://api.github.com/repos/roboflow/supervision)、[固定 reader](https://github.com/roboflow/supervision/blob/887a7ae904d67e0109b6355eac8373aa5a996bf5/src/supervision/dataset/core.py)、[固定许可](https://github.com/roboflow/supervision/blob/887a7ae904d67e0109b6355eac8373aa5a996bf5/LICENSE.md) |

## 已核实：固定目标与官方 SDK 的真实行为

- 项目列表接口为 `GET /{workspace}/{project}`；版本详情为 `/{workspace}/{project}/{version}`；已有版本导出为 `/{workspace}/{project}/{version}/{format}`，基址 `https://api.roboflow.com`。版本从 1 起；公共 Universe 工作区用显式 slug 和自己的 key。后续检查应比较所有未见版本，不能只看最新版本数字。[项目与版本](https://docs.roboflow.com/platform/workspaces/list-workspaces-and-projects)、[REST](https://docs.roboflow.com/reference/platform/rest-api)
- 导出 GET 在未就绪时会**触发导出**并返回 202/progress，就绪给 `export.link`；不是纯元数据探测。本次未调用。SDK `get_version_export()` 将 202 转为 `{ready:false, progress}`，其它非200/202抛异常；`Version.export()` 每秒轮询而无该方法自己的总截止。[导出文档](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data)、[固定 rfapi 457–495](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/roboflow/adapters/rfapi.py#L457)、[固定 version 424–472](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/roboflow/core/version.py#L424)
- 官方文档称 `list_versions()` 可取轻量 dict；但本次固定源码里它只打印结果，真正返回原始版本列表的是 `get_version_information()`，`versions()` 构造 Version 对象。接入时以固定接口实际行为为准。[固定 project 96–160](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/roboflow/core/project.py#L96)
- `Version.download()` 会先等生成/必要时导出，目标目录已存在且 `overwrite=False` 即返回 Dataset；随后下载 `roboflow.zip`，自动解包并删除 ZIP，再改写某些格式 YAML。`yolov5` 被映射为 API 的 `yolov5pytorch`；YOLOv5/7 的 train/val 会拼本地目录。异常会打印完整下载 link；不能把 SDK 输出直接保存到日志。[固定 version 363–420、715–843](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/roboflow/core/version.py#L363)、[解包且删除原件](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/roboflow/util/general.py#L51)、[YAML 重写](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/roboflow/util/annotations.py#L7)
- 下载源码要求 `Content-Length` 可转整数，但未在该循环比较最终字节数、验 SHA 或限制累计字节；所用 HTTP 包装只加 User-Agent，没有默认 timeout。不能由目录存在或函数返回推导完整下载、受控重试或安全预算已满足。[固定下载](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/roboflow/core/version.py#L735)、[HTTP 包装](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/roboflow/util/http.py)

## 已核实：账号、费用、许可和内容语义

- 常规程序化公开工作区访问仍使用自己的 API key；私钥属于 workspace，可访问其数据/模型；publishable key 只用于推理与模型下载，不能代替数据管理凭据。不能从网页公开推导免账号程序下载。[工作区示例](https://docs.roboflow.com/platform/workspaces/list-workspaces-and-projects)、[密钥类型](https://docs.roboflow.com/reference/authentication/authentication/find-your-roboflow-api-key)
- 当前官方管理 REST 支持 `Authorization: Bearer`；query `api_key` 是仍可用但不建议的新代码通道。优先 Bearer，并实测所选项目枚举/导出路由；不要误套仅针对推理 SDK 的配置。[管理 REST 认证](https://docs.roboflow.com/reference/platform/rest-api)
- 官方目前有 Free Tier、Core、Enterprise 和 credits；Data 规则计量 storage/uploads/versions 等。本轮页面没有给“所有公开数据固定版本下载永远零费、无限次”的保证。只读取已有版本，避免 generate/train/upload/fork/search-export 等额外能力；导出准备本身是否涉及该账户计费/额度、频率限制仍需账户与官方条款核实，不能靠猜测报价，也不能为查明费用先发真实导出请求。[计划](https://roboflow.com/pricing)、[credits](https://roboflow.com/credits)
- 数据集许可在项目 `Cite this Project`，无许可时作者保留全部权利。保存逐项目作者、来源、许可原文/链接、取得日期与允许用途；SDK Apache-2.0/Supervision MIT 不授予数据集商用或再分发权。[官方许可规则](https://docs.roboflow.com/datasets/universe/universe/find-a-dataset-on-universe)
- 普通版本导出是训练快照，可能有预处理/增强；官方说明会压缩图片、规范化类别名。保存 version 元数据、预处理/增强、类别/split 与实际 ZIP；不得称无损原图。官方另有 source-image/search-export 能力，但其源文件语义与固定训练版本不同，不能当作本步无损替代而扩大范围。[导出行为](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data)、[Universe 版本页面说明](https://docs.roboflow.com/datasets/universe/universe/download-a-universe-dataset)

## 推论与最小接入建议：下载、归档与 M3

以下为工程建议，不是官方服务保证或本轮已运行能力。

1. 订阅继续保存 `workspace/project + format`；发现时持久固定数字 version、API 规范 format、元数据及表示标识。当前 `RoboflowTarget` 无 version 字段，只接受 `coco/yolov5`，版本来自检查结果，因此需明确 `yolov5→yolov5pytorch` 的映射并纳入固定身份；重试不重新选 latest。先登记固定任务，再启动导出；下载地址只是可更新的访问材料，不是版本身份。[本地契约](../../backend/src/kei/contracts/subscriptions.py)、[固定 SDK 格式映射](https://github.com/roboflow/roboflow-python/blob/9415946fca4f8a2ce7742778f5265e42051c6e1c/roboflow/core/version.py#L786)
2. 202 等待持久化到任务/尝试；统一轮询次数、总时间、请求/字节预算和取消；429 遵守 Retry-After，临时网络/5xx 有限重试，401/403/许可不足不无限重试。链接失效时只向同一固定 version/format 重新取得地址；没有验证 Range/表示一致性前重取有界临时文件。固定 version 不等于每次重新打包字节恒定，完成快照另以实际 ZIP SHA-256 固定。[M4约束](../development/stages/m4/spec.md)
3. 官方示例下载 link 从 `api.roboflow.com` 指向 `app.roboflow.com/ds/...?...key=...`，证明跨 host 可能发生，但不是全部生产下载 host/有效期/签名机制的保证。Requests 默认跟随多数重定向；应逐跳校验 HTTPS、精确获准 host/端口、禁止 userinfo/回环/私网/任意响应地址。API Bearer 不发给下载/CDN host；不靠客户端默认剥离策略。query key、临时签名、响应/异常、重定向和日志统一脱敏；正式证据只保留脱敏 URL 与必要身份。未知 CDN host 先隔离核实，不预先允许整个云存储域。[官方导出示例](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data)、[Requests 重定向](https://docs.python-requests.org/en/latest/user/quickstart/#redirection-and-history)
4. 流式写 E 盘独立暂存，检查响应状态、实际累计字节与可用长度声明，保留 ZIP 原始字节和 SHA-256。Content-Length/ZIP CRC 不能证明来源真实性；实际 SHA 固定本次所得内容，不冒称上游提供了可信摘要。逐成员清单保存路径、大小、SHA、角色及 split 映射；先完整检查，再 CAS/事务登记，不登记半包。不得调用 SDK 自动解包和改写来替代本地门禁。[本地 M3 实现](../../backend/annotation-runtime/convert.py)、[Python ZIP 完整性与解包警示](https://docs.python.org/3.12/library/zipfile.html)
5. M3 当前预算是 ZIP 输入10MiB、最多1000成员、总展开64MiB、单成员32MiB，最多500图/50,000标注、单图20MP/累计100MP；拒绝异常/逃逸/重复大小写路径、加密、symlink/特殊成员，受限读取而不按成员路径落盘。**图片数不等于文件数**：500张 YOLO 图片加500个标签和说明/YAML即可超过1000成员，应选充分小的真实样本，不为连接器抬高既有门禁。[M3.4 Spec](../development/stages/m3-4/spec.md)、[实际读取](../../backend/annotation-runtime/convert.py#L185)
6. COCO 只兼容矩形检测，须显式固定各原 split 的 JSON/图片目录；YOLO 只读包内 YAML目录、images→labels，额外语义保留并阻断。`valid` 目录与 YAML `val` 字段不同，不能随意重命名。根 `data.yaml` 若含 `../train/images` 会按当前安全解析逃出包根而拒绝；这只是必须检查的兼容风险，**本轮未取得真实 Roboflow 包，不断言所有导出都如此**。先验证原包；必要调整须显式派生、保留原文/映射，不能悄悄改写原件或放宽逃逸规则。[本地路径及 YOLO 读取](../../backend/annotation-runtime/convert.py#L158)、[标注配置](../../backend/src/kei/contracts/processing.py)
7. 现有 `Catalog.import_version()` 对 text/table 执行UTF-8/CSV规则，对 image 执行单图规则，没有通用ZIP判断；ZIP可存 CAS 但会隔离。`detection-package` 接受 `.zip` 并不能消除这一缺口。后续 Spec 应明确仅针对获准标注包的原件完整性/导入路径、质量与发布区别，不能伪装单张图片或让“下载成功”自动发布。[导入入口](../../backend/src/kei/modules/catalog.py#L281)、[通用规则](../../backend/src/kei/processing/quality.py#L14)、[加工入口](../../backend/src/kei/modules/processing.py#L130)

**最小契约缺口**：现有 `HttpSnapshot` 保存 `requested_url/final_url`，HTTPS校验允许query；`DiscoveredVersion` 携带该快照时又强制 `revision=sha256-<hash>`、`representation=original`。不能把带 `key`/签名的真实导出URL塞入它并持久返回，也不能用内容SHA替代上游数字version、丢掉format或把训练导出称original。后续需明确“上游version+规范format”与“实际ZIP内容SHA快照”的关联，增加或收窄仅Roboflow所需的脱敏证据/状态契约：原始访问链接只在受控运行内存使用，持久化规范无秘密的API标识、响应摘要/脱敏地址、实际SHA/大小、导出状态与必要预处理/split元数据。是否新建专用类型由Spec裁定，不提前扩建通用插件框架。[当前快照/发现契约](../../backend/src/kei/contracts/subscriptions.py#L152)、[持久化及返回](../../backend/src/kei/modules/subscriptions.py)

## 待验证与独立验收条件

均为 **not run**；不得以文档阅读、SDK静态检查或旧M3派生样本代替：

- 经准入的具体公开 `workspace/project`、逐集许可/用途、本人账号/key可访问性与导出费用/额度确认；至少两个已有真实 version，在预算内取得固定格式原 ZIP，保存脱敏响应、版本/预处理/split元数据与 ZIP/成员哈希。
- 真实 HTTP→持久任务→独立 worker→CAS→M3 COCO/YOLO→质量/人工核对/交付链路；原始类别/图片/标注/split真值、缺标签负样本、不支持语义及路径兼容逐项核对。质量失败和下载失败分开，失败不替换旧可交付版。
- 同版本重复、多个新版本、重试不漂移；202等待/失败/进程中断恢复、429/5xx、无效/撤销key、失效link及重定向跨host脱敏；可控 fixture 覆盖的故障须与真实来源证据分开。
- 缺长度/短传/长传/坏ZIP/CRC、成员数与展开预算、路径/symlink/重复冲突、暂存清理、CAS后登记前中断、并发幂等；不放宽现有10MiB等门禁。

进入开发仍受前序小阶段验收与 [角色门禁](../collaboration/roles-and-workflow.md)约束；开发自检后固定候选并交 GLM，未参与开发的独立实测与 GPT 报告复核后才能推进。账号权限或服务障碍只有实际尝试并有证据时才可记 blocked；本研究没有检查秘密值、调用带key枚举/导出、安装依赖、启动业务测试、修改产品或实验demo、提交/推送。

## 原始公开证据

本次自有材料均在 `E:/Codex存储/KEICurator/.tmp/m42c-research-20261117/`：`meta-0/1.json` 是 GitHub 原元数据；`commit-0/1.json` 是查询时默认分支最新提交响应；`sdk-0/1/3/4/5/6.txt` 依次为固定 version、project、init、LICENSE、requirements、setup；`rfapi-export-excerpt.txt`、`http.py.txt`、`extract-zip-excerpt.txt`、`amend-yaml.py.txt` 为固定源码或标明范围的摘录；`supervision-license.txt`、`supervision-readers-excerpt.txt` 为比较证据。`exporting-data.md`、`workspaces.md`、`api-key.md`、`universe-license.md`、`universe-download.md`、`rest-api.md` 是公开官方 Markdown 原响应，费用文件是公开页面的指定文本片段。`evidence-manifest.json` 记录来源、时间与附件SHA；未下载任何数据集附件。
