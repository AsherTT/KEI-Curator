# M4.2c Roboflow：开工准备

## 2026-11-20 真实导出核查

交接包、主工作区和实际模型设置已核对。开发前快照含 153 个源及文档成员，清单 SHA-256 为 `2622dd65c5c9fa381b7e6706a0c38a90d53b6a4ca0bc93d10f871032613c72db`。前置 M4.2b 独立实测和复核已通过。[M4.2b 最终复核](../m4-2b/codex-final-audit-04.md)

管理 Bearer 对 Packages 项目及 v6、v2 读取返回 200。项目为 object detection，Roboflow Universe 标记 Public Domain。被请求的四个版本和格式组合先由元数据确认有缓存，导出端点均返回 200。当前公开价目表列出生成版本的费率，未单列下载已有公开 ZIP；使用现成导出即可验证下载。账户账单和剩余信用点未读取。[Packages](https://universe.roboflow.com/joseph-nelson/packages-g0ton) · [公开计费表](https://roboflow.com/credits) · [固定版本导出](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data)

| 真实原包 | 字节 | ZIP 实际成员 | 实际图数 | 版本元数据图数 |
|---|---:|---:|---|---:|
| v5 COCO | 2,652,645 | 110 | train 95、valid 4、test 3 | 250 |
| v6 COCO | 8,213,922 | 34 | train 19、valid 4、test 3 | 26 |
| v6 YOLOv5 | 8,202,098 | 64 | train 19、valid 4、test 3 | 26 |
| v2 COCO | 5,580,921 | 224 | train 220 | 234 |

四包 CRC 通过。v5、v6 用于完整链路，v2 作为真实的 split 差异证据。v6 YOLO 的 `data.yaml` 含 `../train/images`、`../valid/images`，原包还提供 test 图片和对应标签。显式适配规则与边界见 [Spec](spec.md#原件m3-与质量)。

四包下载均经 `app.roboflow.com` 302 到 `storage.googleapis.com`，桶名为 `roboflow-platform-regional-exports`。本机 DNS 对 API 返回 `198.18.0.185`，预检拒绝此地址，后续使用 E 盘证据目录内独立查得的三个公网地址集合。真实自检仅在测试子进程中替换三主机的 DNS 结果，实际请求仍通过证书和公网地址校验。原包及脱敏状态在 `E:/Codex存储/KEICurator/.tmp/m42c-development-20261120/`，包括 `upstream-download.json`、`upstream-v5.json` 与逐包清单。

## 2026-11-20 开工预检

M4.2b/candidate-04 的独立实测与 GPT 复核均为 `passed`。协作状态 revision 34 校验通过，开工基线为 `codex/m3-processing` 的 `1fb98dba2812771faf459e42c50c5f1fb55cf6c4`，含现有未提交和未跟踪文件。H5 属并行维护线。 [M4.2b 最终复核](../m4-2b/codex-final-audit-04.md) · [当前状态](../../../collaboration/current-state.md)

只读探针实际请求了 `joseph-nelson/packages-g0ton` 项目及 v6、v2 元数据。三次均为 HTTP 401，本机配置和进程环境未找到管理密钥。探针向固定 API 主机发送 GET，只保留 HTTP 状态及白名单字段形状。四项离线自检通过，覆盖摘要输出、30x/401 处理、超量及配置冲突。探针、JSON 结果与未提交基线记录在 `E:/Codex存储/KEICurator/.tmp/m42c-kickoff-20261120/`。 [REST 认证](https://docs.roboflow.com/reference/platform/rest-api/authenticate-with-the-rest-api)

探针默认读取 E 盘私有文件 `KEICurator-data/config/roboflow.env` 中的 `KEI_ROBOFLOW_API_KEY`，也接受已注入的同名环境变量或 `ROBOFLOW_API_KEY`。自选 E 盘配置可通过 `--env-file` 指定。使用支持项目数据访问的管理密钥。核对凭据后执行：

```powershell
& ./backend/.venv/Scripts/python.exe -X utf8 -B .tmp/m42c-kickoff-20261120/probe-roboflow.py
```

样本顺序为 v6 COCO、v2 COCO、v6 YOLOv5，覆盖同格式跨版本和同版本异格式。元数据确认后先核对账户导出权限和额度。真实 ZIP 的字节、成员数、下载主机及原包与 M3 的兼容性仍待实测；首版优先使用已有 10 MiB 和路径门禁。 [版本与格式](https://universe.roboflow.com/joseph-nelson/packages-g0ton/dataset/2) · [导出接口](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data)

## 2026-11-19 开工核对

M4.2b 的独立实测及 GPT 复核已通过。本轮确定了 Roboflow 样本候选并验证了 API 认证要求。[M4.2b 最终复核](../m4-2b/codex-final-audit-04.md)

- Roboflow Community 的 `joseph-nelson/packages-g0ton` 是物体检测项目，Universe 项目页标记为 Public Domain。版本列表含 v6 raw（26 图）和 v2（234 图，含增强），v2 页列有 COCO 与 YOLOv5 格式。优先核查这两版。图片数低于 500 的本地上限，两个 ZIP 的实际大小、成员数和目录结构仍待验证。[项目许可](https://universe.roboflow.com/joseph-nelson/packages-g0ton) · [版本列表](https://universe.roboflow.com/joseph-nelson/packages-g0ton/dataset/3) · [v2 格式与图数](https://universe.roboflow.com/joseph-nelson/packages-g0ton/dataset/2)
- 现有 E 盘后端配置和进程环境未发现 Roboflow 管理凭据，两条无认证的只读 REST 请求（项目和 v2 元数据）均返回 HTTP 401。已确认的阻塞是认证。取得 E 盘受保护配置后先用 Bearer 确认元数据和权限，核实账户额度及导出条件后再请求导出。官方说明导出 GET 在尚无包时会启动导出。真实 ZIP 及允许的下载主机仍待核实。[REST 认证](https://docs.roboflow.com/reference/platform/rest-api/authenticate-with-the-rest-api) · [官方导出](https://docs.roboflow.com/datasets/versions/dataset-versions/exporting-data)
- 重新检查官方 `roboflow-python` 的维护与许可，沿用草案的 REST 适配。官方 SDK 与 Supervision 作为协议和格式参照。现有标注包回归可作 M3 本地桥接的基线，真实 Roboflow 包仍需单独验证。[SDK 源码](https://github.com/roboflow/roboflow-python) · [Supervision](https://github.com/roboflow/supervision)

## 2026-11-17 准备记录

2026-11-17，GPT（Codex）。**状态not_started：完成准备研究及[Spec草案](spec.md)，未开发连接器、调用带key接口、触发导出、安装依赖或验证真实数据。** 前置M4.2b的修复技术复核通过，整步独立验收仍待完成，见[裁定](../m4-2b/codex-report-audit-03.md)。本文件是开工清单，不替代阶段验收；具体契约和矩阵以草案为准备依据，落实开工条件后确定编码基线。

## 用户价值与既有批准

下一步应让已准入的Roboflow项目可被检查新版本，固定workspace/project/version/format取得图片与标注快照，接入CAS与既有M3质量流程；重试不漂移，新坏批次不覆盖旧可交付版本。保留上游预处理、类别及split来源，不称训练导出为无损原图，不自动发布。

产品范围以[M4 Spec](../m4/spec.md)及[架构边界](../../../decisions/0001-harness-and-platform-boundaries.md#roboflow-是一等图片与标注来源)为准。M4订阅/获取流程已有原型批准，本步后端接入沿用该范围，不重选视觉；新增主要流程或UI另按[原型先行](../../../design/prototype-first-workflow.md)执行，正式订阅工作台留在M4.4。

## 已完成的方案核查

[本轮官方研究](../../../research/roboflow-connector-readiness-2026-11-17.md)先核官方roboflow-python与高Star的Supervision，记录维护、许可、固定提交及公开原始证据。建议采用官方REST协议的最小受控适配；SDK直接download会自动解包/删ZIP和改YAML，缺少本项目所需的完整性、总截止及日志边界，不能直接当生产链路。研究建议尚未转为已实现选择。

已核的协议输入：指定project枚举版本；固定version/format导出可能202等待，且GET也可能触发导出；API管理认证可使用Bearer。现有订阅契约已包含workspace/project和coco/yolov5，版本由检查发现结果固定；yolov5的上游API格式需明确映射为yolov5pytorch。具体事实及一手引用均在研究记录，不复制为永久API保证。

## 编码前必须落实的接入边界

| 项目 | 当前事实及最小处理方向 |
|---|---|
| 版本身份 | 固定数字version、规范format、来源元数据；下载临时link不是版本身份。重试只重新取得同一version/format的访问材料；实际内容另按SHA固定 |
| 任务与快照 | 现有DiscoveredVersion/HttpSnapshot为固定HTTP内容设计。先确定RF数字版本、导出等待与内容SHA如何关联，是否需要RF专用快照；只扩当前所需契约，不造通用插件框架。正式Spec明确检查与获取何时触发导出/落CAS |
| 凭据与URL | API Bearer只发给获准API host。key/签名query不得进入公开target、HttpSnapshot持久URL、异常、日志或证据；下载地址仅作运行期访问材料，持久化脱敏身份及必要摘要 |
| 网络 | 202等待、轮询次数/时间、429、5xx、401/403、失效link、取消/恢复分别定义。跨host逐跳校验，不沿用HF同host例外去允许任意CDN；不把API认证转发给下载host |
| 原包与导入 | 保存原始ZIP及成员清单/摘要，完整通过后再事务登记。现有Catalog通用规则会将ZIP隔离，不能因为M3处理器能读ZIP就宣称通用导入已支持；须实证原件隔离、加工任务可执行性、输入血缘与质量报告如何贯通，禁止放宽全局规则 |
| 包内安全与预算 | 继承M3的10MiB输入、1000成员、64MiB展开、32MiB单成员、500图等限制；预算解释见研究。不为样本加限额；拒绝逃逸、symlink、重复/大小写冲突及不完整ZIP |
| 格式与split | COCO矩形检测映射显式保存原split/JSON/图片路径；YOLO原始YAML和路径先核实。不能静默改标签、类别、split或把越界路径强行放行；必须调整时形成显式派生与映射 |
| 质量与发布 | 下载完整、图像可解码、标注结构通过、语义人工核对和发布分别记录。新包隔离不覆盖旧可交付版，不自动加工/发布 |

## 真实样本与开工检查

以下均是待核实，当前not run，不写blocked：

1. 选定具体公开workspace/project，保存逐集许可、作者、用途约束及引用。软件开源许可不等于数据可再分发。
2. 在受保护配置中核实账户/key权限、数据管理key类型及导出费用/额度条件，不把秘密值写入文档或聊天。未确认这些条件前不为验证而触发真实导出。
3. 至少两个已有真实version，规模适合现有预算；核对导出格式、预处理/增强、原图/标注/split和包内路径。不把合成fixture或旧M3包冒充Roboflow原包。
4. [Spec草案](spec.md)已收敛RF专用快照、202恢复、CAS及原件隔离后进入M3的最小路径，并列出范围和矩阵；真实字段、下载host、预算及原包兼容仍须核实，当前不提前更改已验收接口。

本轮仅按名称检查仓库根/后端`.env`、E盘现有后端配置及继承进程环境，未找到匹配的RF配置项；未检查全机或验证账户。当前Settings也未接入RF配置。草案选择“检查只发现版本，显式获取才触发导出”，RF内容首次落CAS后才固定字节；official/HF保持原语义。凭据与签名链接不进入持久快照。

## 门禁解除后的执行顺序

1. 核对M4.2b由未参与开发角色完成的独立测试与GPT复核记录，再建立M4.2c开工基线。
2. 按上表收敛正式Spec和真实样本，先用可控fixture验证固定版本、202、限流/恢复、越界下载和ZIP边界，再接真实小样本；明确模拟与真实覆盖。
3. 完成API/CLI/PG/CAS/M3链路、两版本不漂移、失败不覆盖旧版、许可撤销及无自动发布，保留实际原件和脱敏执行证据。
4. 运行受影响回归及Spec要求的工程检查，固定候选、保持未提交并设awaiting_glm，交独立验收；不能以本轮研究解除阶段门禁。

当前无产品改动、迁移、依赖变更、账号操作、提交或推送；主分支与实验demo隔离。下一角色先读[current-state](../../../collaboration/current-state.md)，不要仅凭本文件开始编码。
