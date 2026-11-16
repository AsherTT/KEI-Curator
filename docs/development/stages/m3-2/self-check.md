# M3.2：开发者自检

日期：2026-11-13。执行者：GPT（Codex，含同模型开发子代理）。结论：**本步开发者自检通过，交独立测试；不是 GLM/Deepseek 验收。** 范围见[Spec](spec.md)，固定对象及下一角色见[交接单](handoff.md)。代码保持未提交、未推送。

## 实现与环境

API 只入队，独立 worker 监督 Docling 子进程。固定 CPU 解析器/模型/配置，成功保存原生结构、Markdown、来源图和质量报告；模型不匹配、输入错误、部分结果、超时及输出超限不会登记成功产物。保留 M3.1 原处理器及幂等指纹，未放宽原件发布/下载门禁。

Windows；Python 3.12.10；PostgreSQL 18.6 本机 55432；仅用 `kei_curator_test`。API 环境与 `backend/document-runtime/.venv` 分开；解析包版本、模型 revision/许可/文件摘要见[运行调研](../../../research/docling-runtime-2026-11-13.md)与 E 盘模型 bundle。本机约 31.84 GiB 可用物理总内存，解析选 CPU；本轮没有 GPU、并发吞吐或生产容量验收。依赖、模型、缓存、样本、临时文件和证据均落 E 盘，业务库未迁移、未重置。

## 实际执行

证据根目录：`E:/Codex存储/KEICurator-audits/M3.2/evidence/`。各行单位不同，不相加成“总测试例数”。

| 检查 | 实际结果 | 原始证据 |
|---|---|---|
| 后端全量 | Ruff、39 文件 format、mypy strict 22 源文件通过；**pytest 171 passed，22.82 秒**，含既有 143、PDF 契约 13、真实进程监督 15 | `backend-check-after-restart.log` |
| 前端 | lint 0 警告/错误、**15 单元测试通过**、类型与生产构建通过；沿用既有 Three 场景大包警告 | `frontend-check.log` |
| 真实 Docling 样本 | **12 场景通过**；包含预期拒绝路径，详见下表 | `real-samples-final.log`、`verified-samples/results.json`及各成功产物 |
| 真实纵向链路 | **2 场景通过**：HTTP 应用入队→真实测试 PostgreSQL→独立生产 CLI→真实 Docling→CAS；成功四产物和摘要/血缘正确；1 秒超时记 `document_timeout`、无产物且旧成功完整不变 | `pipeline-check-final.log`、`pipeline/results.json`、CLI日志 |
| 业务门禁 | 上述链路原件字节不变，PDF 仍隔离且下载 409；加工前后发布事件数相同 | `pipeline/results.json` |
| 进程机制 | 真实进程验证暂停启动后加入 Job、超时结束整树及日志句柄清理、环境无数据库变量、全部路径 E；128 MiB Job 拒绝 256 MiB 分配；部分结果/异常退出/16 MiB 上限均拒绝 | `worker-supervision-final.log`；最终全量亦覆盖 15 项 |
| 模型准备 | 固定模型下载及摘要核对；禁 Python socket 后重复准备可复用；冲突文件不覆盖 | `prepare-models.log` |
| 契约一致性 | 运行应用的完整 OpenAPI 对象与快照相同，已生成前端类型；模型 bundle 摘要一致 | `entry-check.json` |

PDF 契约测试在真实数据库/HTTP 上使用可记录调用的文档 adapter 替身；进程监督测试使用真实子进程与合成脚本。它们分别验证集成与监督契约，不能冒称 Docling 内容提取实测；真实解析由另外 12 场景及生产 CLI 链路覆盖。HTTP 纵向自检使用 FastAPI TestClient，没有声称启动远程 HTTP 服务或浏览器。

## 真值与资源

| 真实场景 | 对照结果 | 此轮总耗时 |
|---|---|---|
| 两页数字 PDF，OCR off | 中英、关键数字/单位、3×3 单元格逐项一致；顺序、页码与位置可核对；实际 OCR 调用 0 | 14.117 秒 |
| 单页扫描，auto | 真值文字、数字、3×3 单元格一致；14 个 OCR 单元、3 次推理调用 | 20.182 秒 |
| 数字/扫描混合 | 原生页 OCR 单元 0，扫描页 14；两页关键数字保留 | 20.724 秒 |
| 90°旋转扫描 | 数字可提取；表格转置/双栏顺序仍有偏差，存在 `orientation_review` 与具体 ref，语义 `needs_review` | 24.780 秒 |
| 数字 PDF，force | 两页实际 OCR，16 个单元、2 次调用；同一真值核对通过 | 18.654 秒 |
| 空白 | 明确 `document_empty`，无成功产物 | 13.705 秒 |
| 加密 / 损坏 | 均 `document_invalid`，不尝试伪造结果 | 5.678 / 5.625 秒 |
| 扫描件 OCR off | 明确空结果失败 | 13.991 秒 |
| 两页输入预算一页 | `document_limit_exceeded`，不静默截页 | 5.678 秒 |
| 一秒预算 | `document_timeout`，临时目录正常收口 | 1.270 秒 |
| 外部 DocLayNet 单页 | 许可、附件、固定版本核对；三选定片段及对应块坐标中心一致 | 13.353 秒 |

成功场景 Windows Job 峰值提交内存约 1.29～2.07 GiB，原始字节数见 `entry-check.json`。8 GiB 是当前进程树预算，不是测得的需求、容量或保证。每次是新解析进程，模型已准备，系统磁盘缓存未控制；未做首次联网下载冷启动/常驻暖模型对比或吞吐压测。

旋转场景的“通过”指偏差已保留并明确待核对，**不表示旋转表格语义正确**。方向提示来自 OCR 方向观察或竖向长文本框的保守几何提示；原库在该样本的方向值为 0，不能称其已可靠识别出整页旋转。没有自动转置、静默修正或发布。

## 失败、修复与复测

1. 默认 docling-parse 在本机中文路径下无法访问 `additional.dat`，导致初次样本失败。保留 `samples-first-results.json`、`docling-debug-01.log`；改用 Docling 官方 PDFium 后端，数字样本和后续全部场景通过。未搬到 C 盘，也未替换另一套重解析服务。
2. 最初按返回页的中间 cells 判断 OCR，因库已释放该数据而误记 0。改为对固定版本的实际推理与 post-process 调用做只读观测；最终扫描/混合/force 均验证实际调用和单元数，off 为 0。观测依赖已锁定的内部 adapter 方法，升级须复验。
3. 首轮真实样本有 2 个失败：旋转提示不足，以及超时删除仍被占用日志时报 WinError32。失败见 `real-samples-02.log`、`real-samples-02-results.json`；生产 CLI 首轮也将清理异常记成普通失败，见 `pipeline-check-01.log`。已补方向待核对提示、暂停创建后入 Job、整树终止/等待，以及仅对 Windows 句柄释放延迟的有限清理重试。最终真实 12 场景、CLI 两场景和全量监督回归通过。
4. 监督测试首轮进程退出零等待断言过严；另一次真实进程树用例复现日志句柄问题。原日志 `worker-supervision-first-run.log`、`worker-supervision-tree-first-run.log`、定向复验及最终日志均保留，不混称全部为产品或全部为测试问题。
5. 额度中断后恢复时数据库服务已停止，首次恢复回归为 95 通过、76 个环境 setup 错误。保留 `backend-check-final.log`（凭据字段遮蔽）；启动既有数据库后全量 **171 通过**。未初始化或重置数据库集群。早期 `backend-check-01/02.log` 是格式检查失败，修正后通过，未删失败记录。

修复后的新工作目录均完成退出和清理验证。早期失败遗留的 `pdf-j0upqho9`、`pdf-tm8ycy82` 仍留在 E 盘文档工作目录；其诊断已复制到 `evidence/failure-workdirs/`。自动审批以策略阻止为由拦截本次清理动作，因此保留原目录，没有绕过拦截。

## 未覆盖与交接边界

未执行浏览器/DSH：本步无新页面。没有新增派生发布/下载或人工核对操作，语义结果一律 `needs_review`。没有对复杂跨页表格、其它旋转角度/竖排、更多字体语言、全行业文档或全 DocLayNet 给出准确率结论；没有验证真实 Docling 超 8 GiB 时的全部原生错误分类、Linux 内存硬限制、断电、恶意代码沙箱、垃圾回收或大阶段完整闭环。

环境与软件机制自检不能代替独立测试。按用户门禁将本步固定为 `awaiting_glm`，下一角色依[交接单](handoff.md)执行，GPT复核通过前不开发 M3.3。
